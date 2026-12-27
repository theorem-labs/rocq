(************************************************************************)
(*         *      The Rocq Prover / The Rocq Development Team           *)
(*  v      *         Copyright INRIA, CNRS and contributors             *)
(* <O___,, * (see version control and CREDITS file for authors & dates) *)
(*   \VV/  **************************************************************)
(*    //   *    This file is distributed under the terms of the         *)
(*         *     GNU Lesser General Public License Version 2.1          *)
(*         *     (see LICENSE file for the text of the license)         *)
(************************************************************************)

open Pp
open CErrors
open Util
open System
open Names
open Environ

let () = at_exit flush_all

let print_fatal_error info =
  flush_all (); Format.eprintf "@[Fatal Error: @[%a@]@]@\n%!" Pp.pp_with info; flush_all ()

let fatal_error info code =
  print_fatal_error info;
  exit code

let rocq_root = Id.of_string "Corelib"
let parse_dir s =
  let len = String.length s in
  let rec decoupe_dirs dirs n =
    if n>=len then dirs else
    let pos =
      try
        String.index_from s n '.'
      with Not_found -> len
    in
    let dir = String.sub s n (pos-n) in
      decoupe_dirs (dir::dirs) (pos+1)
  in
    decoupe_dirs [] 0
let dirpath_of_string s =
  match parse_dir s with
  | [] -> CheckLibrary.default_root_prefix
  | dir -> DirPath.make (List.map Id.of_string dir)
let path_of_string s =
  if Filename.check_suffix s ".vo" then CheckLibrary.PhysicalFile s
  else match parse_dir s with
    | [] -> invalid_arg "path_of_string"
    | l::dir -> CheckLibrary.LogicalFile {dirpath=dir; basename=l}

let get_version env () =
  match env with
  | Boot.Env.Boot -> Coq_config.version
  | Env env ->
  try
    let revision = Boot.Env.(Path.to_string (revision env)) in
    let ch = open_in revision in
    let ver = input_line ch in
    let rev = input_line ch in
    let () = close_in ch in
    Printf.sprintf "%s (%s)" ver rev
  with Sys_error _ | End_of_file -> Coq_config.version

let print_header env () =
  Printf.printf "Welcome to Chicken %s\n%!" (get_version env ())

(* Adding files to Rocq loadpath *)

let add_path ~unix_path:dir ~rocq_root:rocq_dirpath =
  if exists_dir dir then
    begin
      CheckLibrary.add_load_path (dir,rocq_dirpath)
    end
  else
    Feedback.msg_warning (str "Cannot open " ++ str dir)

let convert_string d =
  try Id.of_string d
  with CErrors.UserError _ ->
    Flags.if_verbose Feedback.msg_warning
      (str "Directory " ++ str d ++ str " cannot be used as a Rocq identifier (skipped)");
    raise_notrace Exit

let add_rec_path ~unix_path ~rocq_root =
  if exists_dir unix_path then
    let dirs = all_subdirs ~unix_path in
    let prefix = DirPath.repr rocq_root in
    let convert_dirs (lp, cp) =
      try
        let path = List.rev_map convert_string cp @ prefix in
        Some (lp, Names.DirPath.make path)
      with Exit -> None
    in
    let dirs = List.map_filter convert_dirs dirs in
    List.iter CheckLibrary.add_load_path dirs;
    CheckLibrary.add_load_path (unix_path, rocq_root)
  else
    Feedback.msg_warning (str "Cannot open " ++ str unix_path)

(* By the option -R/-Q of the command line *)
let includes = ref []
(* The same list, kept past [init_with_argv]: the challenge load of
   [-compare] binds the challenge directory, on the load path, in front of
   each of these physical directories whose root the challenge stands in
   for, under the same logical root; the answer's directories stay behind
   it. *)
let user_includes = ref []
let push_include (s, alias) = includes := (s,alias) :: !includes

let set_include d p =
  let p = if String.equal p "Coq" then "Corelib" else p in
  let p = dirpath_of_string p in
  push_include (d,p)


(* The top-level names the load path can serve WITHOUT a -Q: the corelib
   root, and the subdirectories of every directory bound RECURSIVELY under
   the empty root -- user-contrib, the XDG directories and ROCQPATH. The
   working directory is bound non-recursively, so its subdirectories serve
   no library and are not names here; its own top-level .vo files are
   served under one-word names this check cannot see, which is why a
   graded run starts in a working directory that holds no .vo. A -compare
   run refuses a -Q that binds one of these names, or the empty root,
   which would let the answer's directory shadow a library the challenge
   reads from the image. Filled by [init_load_path]; empty under -boot,
   which a graded run never uses. *)
let image_roots = ref []

let note_image_roots ~unix_path ~rocq_root =
  match List.rev (DirPath.repr rocq_root) with
  | id :: _ -> image_roots := Id.to_string id :: !image_roots
  | [] ->
    if exists_dir unix_path then
      (* a directory we cannot list, or one removed since the test
         above, gives no root rather than raising, as [all_subdirs]
         does through [System]'s own guarded readdir; a root we cannot
         see shadows nothing *)
      let entries = try Sys.readdir unix_path with Sys_error _ -> [||] in
      Array.iter (fun e ->
          if exists_dir (Filename.concat unix_path e) then
            image_roots := e :: !image_roots)
        entries

(* The checker's own library roots, Corelib's [theories/] and [user-contrib],
   as real paths. Filled by [init_load_path]; empty under -boot. *)
let own_roots = ref []

(* The libraries that the statement report reads as libraries the answer
   cannot write: those the checker read from one of its own library roots.
   Both the directory the loader found the file in and the file's own real
   path must lie under one, so that a link there to a file elsewhere is the
   answer's; a path that cannot be resolved is the answer's too. Each loaded
   library is tested once, from the file the loader recorded. *)
let own_libraries () =
  let under p = List.exists (fun dir -> Check_compare.path_under ~dir p) !own_roots in
  List.filter_map (fun (dp, file) ->
      match Check_compare.realpath (Filename.dirname file), Check_compare.realpath file with
      | Some d, Some f when under d && under f -> Some dp
      | _ -> None)
    (CheckLibrary.interned_files ())

(* [rocqpath] is the list of directories of ROCQPATH and COQPATH, computed
   once by the caller: [Envars.coqpath] warns on each call while COQPATH is
   set to other than ROCQPATH. *)
let init_load_path rocqenv ~rocqpath =
  (* the to_string casting won't be necessary once Boot handles
     include paths *)
  let plugins = Boot.Env.plugins rocqenv |> Boot.Path.to_string in
  let theories = Boot.Env.corelib rocqenv |> Boot.Path.to_string in
  let user_contrib = Boot.Env.user_contrib rocqenv |> Boot.Path.to_string in
  own_roots := List.filter_map Check_compare.realpath [theories; user_contrib];
  let xdg_dirs = Envars.xdg_dirs in
  let add_rec_path ~unix_path ~rocq_root =
    note_image_roots ~unix_path ~rocq_root;
    add_rec_path ~unix_path ~rocq_root
  in
  (* NOTE: These directories are searched from last to first *)
  (* first standard library *)
  add_rec_path ~unix_path:theories ~rocq_root:(Names.DirPath.make[rocq_root]);
  (* then plugins *)
  add_rec_path ~unix_path:plugins ~rocq_root:(Names.DirPath.make [rocq_root]);
  (* then user-contrib *)
  if Sys.file_exists user_contrib then
    add_rec_path ~unix_path:user_contrib ~rocq_root:CheckLibrary.default_root_prefix;
  (* then directories in XDG_DATA_DIRS and XDG_DATA_HOME *)
  List.iter (fun s -> add_rec_path ~unix_path:s ~rocq_root:CheckLibrary.default_root_prefix)
    (xdg_dirs ~warn:(fun x -> Feedback.msg_warning (str x)));
  (* then directories in ROCQPATH *)
  List.iter (fun s -> add_rec_path ~unix_path:s ~rocq_root:CheckLibrary.default_root_prefix) rocqpath;
  (* then current directory: bound non-recursively, so it adds no image
     root (see [image_roots]) *)
  add_path ~unix_path:"." ~rocq_root:CheckLibrary.default_root_prefix

let init_load_path env ~rocqpath : unit =
  NewProfile.profile "init_load_path"
    (fun () -> init_load_path env ~rocqpath)
    ()

(* The directories a -compare run trusts for the image's own libraries
   ([Check_compare.prepare]'s [trusted]): the corelib directory, user-contrib
   and [rocqpath], the directories of ROCQPATH and COQPATH that
   [init_load_path] binds. The plugins directory and the XDG directories are
   left out, so a shared library found only there is refused; an XDG
   directory is one the answer's side can write. Set right after
   [init_load_path]; it stays empty under -boot, which binds none of them. *)
let compare_trusted = ref []

let trusted_dirs rocqenv ~rocqpath =
  Boot.Path.to_string (Boot.Env.corelib rocqenv)
  :: Boot.Path.to_string (Boot.Env.user_contrib rocqenv)
  :: rocqpath

let impredicative_set = ref false
let set_impredicative_set () = impredicative_set := true

let boot = ref false
let set_boot () = boot := true

let coqlib = ref None
let set_coqlib v = coqlib := Some v

let indices_matter = ref false

let enable_vm = ref false

let statement_report = ref None

(* [rocqchk -compare CONFIG -challenge DIR -compare-out FILE] *)
let compare_config = ref None
let compare_challenge = ref None
let compare_out = ref None
let sha256_files = ref []

let jobs = ref 1
let set_jobs s =
  match int_of_string_opt s with
  | Some n when n >= 1 -> jobs := n
  | _ -> fatal_error (str "Option -j expects a positive integer, got " ++ qstring s ++ str ".") 1

let set_worker_budget s =
  match float_of_string_opt s with
  | Some t when t >= 0. -> CheckWorkers.set_budget t
  | _ ->
    fatal_error (str "Option -worker-budget expects a number of seconds, got " ++ qstring s ++ str ".") 1

(* "<library> <seconds>" per line; a later line for a library replaces an
   earlier one. Costs only order the workers' checks, so nothing about the
   file can stop the check: a malformed line is skipped, and anything but a
   regular file of at most [max_cost_hints_bytes] that can be read to its
   end is ignored whole, with a warning. The bound is on the bytes read,
   not on the size the file reports. *)
let max_cost_hints_bytes = 16 * 1024 * 1024

let set_cost_hints f =
  let ignored why =
    Feedback.msg_warning (str "Ignoring the cost hints " ++ qstring f ++ str " (" ++
                          str why ++ str "); the checks are dealt without them.")
  in
  let parse line =
    let fields = List.filter (fun s -> s <> "")
        (String.split_on_char ' ' (String.map (fun c -> if c = '\t' then ' ' else c) line)) in
    match fields with
    | [lib; s] ->
      (match float_of_string_opt s with
       | Some c when c >= 0. && Float.is_finite c -> Some (lib, c)
       | _ -> None)
    | _ -> None
  in
  (* At most [max_cost_hints_bytes + 1] bytes, so that a source reporting
     a wrong size, or growing, cannot make the read unbounded. *)
  let read_bounded ch =
    let buf = Buffer.create 65536 in
    let chunk = Bytes.create 65536 in
    let rec go () =
      let want = min (Bytes.length chunk) (max_cost_hints_bytes + 1 - Buffer.length buf) in
      if want <= 0 then Error "too large"
      else match input ch chunk 0 want with
        | 0 -> Ok (Buffer.contents buf)
        | n -> Buffer.add_subbytes buf chunk 0 n; go ()
    in
    go ()
  in
  (* Opened without blocking, and its kind read from the open descriptor:
     whatever the path names when it is opened, a FIFO cannot block the
     check and only a regular file is read. *)
  match Unix.openfile f [Unix.O_RDONLY; Unix.O_NONBLOCK; Unix.O_CLOEXEC] 0 with
  | exception Unix.Unix_error (e, _, _) -> ignored (Unix.error_message e)
  | fd ->
    let contents =
      match (Unix.fstat fd).Unix.st_kind with
      | exception Unix.Unix_error (e, _, _) -> Unix.close fd; Error (Unix.error_message e)
      | Unix.S_REG ->
        Unix.clear_nonblock fd;
        let ch = Unix.in_channel_of_descr fd in
        set_binary_mode_in ch true;
        Fun.protect ~finally:(fun () -> close_in_noerr ch) (fun () ->
            try read_bounded ch with Sys_error e -> Error e)
      | _ -> Unix.close fd; Error "not a regular file"
    in
    match contents with
    | Error why -> ignored why
    | Ok s -> CheckWorkers.set_cost_hints (List.filter_map parse (String.split_on_char '\n' s))

let make_senv () =
  let senv = Safe_typing.empty_environment in
  let senv = Safe_typing.set_impredicative_set !impredicative_set senv in
  let senv = Safe_typing.set_indices_matter !indices_matter senv in
  let senv = Safe_typing.set_VM !enable_vm senv in
  let senv = Safe_typing.set_allow_sprop true senv in (* be smarter later *)
  Safe_typing.set_native_compiler false senv

let admit_list = ref ([] : CheckLibrary.object_file list)
let add_admit s =
  admit_list := path_of_string s :: !admit_list

let norec_list = ref ([] : CheckLibrary.object_file list)
let add_norec s =
  norec_list := path_of_string s :: !norec_list

let compile_list = ref ([] : CheckLibrary.object_file list)
let add_compile s =
  compile_list := path_of_string s :: !compile_list

(*s Parsing of the command line.
    We no longer use [Arg.parse], in order to use share [Usage.print_usage]
    between coqtop and coqc. *)

(* Under -compare, the pin of each pre-checked library is checked before any
   library is read ([Check_compare.check_prechecked_files]), and the
   pre-checked libraries then join the admit list, after the libraries given
   with -admit: [admit_list] itself holds only the latter ([run_compare]). *)
let compile_files senv =
  let prechecked = match !compare_config with
    | None -> []
    | Some cfg ->
      Check_compare.check_prechecked_files cfg;
      List.map (fun dp -> CheckLibrary.LogicalFile (CheckLibrary.path_of_dirpath dp))
        (Check_compare.prechecked_libraries cfg)
  in
  CheckLibrary.recheck_library ~output_context:!Check_stat.output_context senv
    ~norec:(List.rev !norec_list)
    ~admit:(List.rev_append !admit_list prechecked)
    ~check:(List.rev !compile_list)

let version () =
  Printf.printf "The Rocq Proof Checker, version %s\n" Coq_config.version;
  exit 0

(* print the usage of coqtop (or coqc) on channel co *)

let print_usage_channel co command =
  output_string co command;
  output_string co "coqchk options are:\n";
  output_string co
"\
\n  -Q dir coqdir               map physical dir to logical coqdir\
\n  -R dir coqdir               synonymous for -Q\
\n  -coqlib dir                 set coqchk's standard library location\
\n  -boot                       don't initialize the library paths automatically\
\n\
\n  -admit module               load module and dependencies without checking\
\n                              (with -compare, the verdict lists the -admit modules)\
\n  -norec module               check module but admit dependencies without checking\
\n                              (with -compare, a module under a root the challenge\
\n                              stands in for that loads without checking, as a\
\n                              dependency of an -admit or -norec module, must be\
\n                              pre-checked by the config, pinned by its sha256 as a\
\n                              challenge file, or given with -admit itself)\
\n\
\n  -d (d1,..,dn)               enable specified debug messages\
\n  -debug                      enable all debug messages\
\n  -profile file               output profiling info to file\
\n  -where                      print coqchk's standard library location and exit\
\n  -v, --version               print coqchk version and exit\
\n  -o, --output-context        print the list of assumptions\
\n  -m, --memory                print the maximum heap size\
\n  -silent                     disable trace of constants being checked\
\n  -j n                        check opaque proofs in parallel, using up to n\
\n                              processes (default is 1, no parallelism)\
\n  -worker-budget s            with -j, a worker process stops after s seconds\
\n                              (default is 20) and its remaining checks are given\
\n                              to another one; this bounds the memory it uses\
\n  -cost-hints f               with -j, deal first the checks of the libraries that f\
\n                              says cost most (\"<library> <seconds>\" per line)\
\n  -statement-report f         print, for each statement named in f, whether its model\
\n                              constant has its trusted constant's type and the axioms its\
\n                              closure uses\
\n  -compare config             grade the checked answer against a challenge: compare every\
\n                              challenge declaration with the answer's declaration of the\
\n                              same kernel name and judge each named theorem's axioms\
\n                              (needs -challenge and -compare-out)\
\n  -challenge dir              the directory holding the challenge's .vo files\
\n  -compare-out f              write the comparator's JSON verdict to f\
\n  -sha256 f                   print the SHA-256 of f and exit\
\n\
\n  -impredicative-set          set sort Set impredicative\
\n  -indices-matter             levels of indices (and nonuniform parameters)\
\n                              contribute to the level of inductives\
\n  -bytecode-compiler (yes|no) enable the vm_compute reduction machine (default is no)\
\n\
\n  -h, --help                  print this list of options\
\n"

(* print the usage on standard error *)

let print_usage = print_usage_channel stderr

let print_usage_rocqtop () =
  print_usage "Usage: coqchk <options> modules\n\n"

let usage exitcode =
  print_usage_rocqtop ();
  flush stderr;
  exit exitcode

open Type_errors

let anomaly_string () = str "Anomaly: "
let report () = strbrk (". Please report at " ^ Coq_config.wwwbugtracker ^ ".")

let guill s = str "\"" ++ str s ++ str "\""

let rec explain_exn = function
  | Sys_error msg ->
      hov 0 (anomaly_string () ++ str "uncaught exception Sys_error " ++ guill msg ++ report() )
  | UserError pps ->
      hov 1 (str "User error: " ++ pps)
  | MarshalScan.Load_refused r ->
      (* One [Pp.str], with no break hint: the whole refusal stays on the
         line of the fatal prefix, where graders read it. *)
      str ("User error: " ^ MarshalScan.refusal_text r)
  | Out_of_memory ->
      hov 0 (str "Out of memory")
  | Stack_overflow ->
      hov 0 (str "Stack overflow")
  | Match_failure(filename,pos1,pos2) ->
      hov 1 (anomaly_string () ++ str "Match failure in file " ++
             guill filename ++ str " at line " ++ int pos1 ++
             str " character " ++ int pos2 ++ report ())
  | Not_found ->
      hov 0 (anomaly_string () ++ str "uncaught exception Not_found" ++ report ())
  | Failure s ->
      hov 0 (str "Failure: " ++ str s ++ report ())
  | Invalid_argument s ->
      hov 0 (anomaly_string () ++ str "uncaught exception Invalid_argument " ++ guill s ++ report ())
  | Sys.Break ->
    hov 0 (fnl () ++ str "User interrupt.")
  | UGraph.UniverseInconsistency i ->
    let msg =
      if CDebug.(get_flag misc) then
        str "." ++ spc() ++
          UGraph.explain_universe_inconsistency Sorts.QVar.raw_pr Univ.Level.raw_pr i
      else
        mt() in
    hov 0 (str "Error: Universe inconsistency" ++ msg ++ str ".")
  | QGraph.EliminationError e ->
    let msg =
      if CDebug.(get_flag misc) then
        str "." ++ spc() ++
          QGraph.explain_elimination_error Sorts.QVar.raw_pr e
      else
        mt() in
    hov 0 (str "Error: Elimination error" ++ msg ++ str ".")
  | NameError e -> NameRefusal.explain_name_error e
  | CheckInductive.RecargLabel { block; label_user; label_can; env_can } ->
    NameRefusal.explain_recarg_label block label_user label_can env_can
  | CheckInductive.RegistrationRefused { ind = (m, i); prim; reason } ->
    NameRefusal.explain_registration_refused m i prim reason
  | Mod_checking.RegistrationError e ->
    NameRefusal.explain_registration_error e
  | Primred.IncompatibleDeclarations (kind, c1, c2) ->
    NameRefusal.explain_incompatible_declarations kind c1 c2
  | TypeError(ctx,te) ->
      hov 0 (str "Type error: " ++
      (match te with
      | UnboundRel i -> str"UnboundRel " ++ int i
      | UnboundVar v -> str"UnboundVar" ++ str(Names.Id.to_string v)
      | NotAType _ -> str"NotAType"
      | BadAssumption _ -> str"BadAssumption"
      | ReferenceVariables _ -> str"ReferenceVariables"
      | ElimArity _ -> str"ElimArity"
      | CaseNotInductive _ -> str"CaseNotInductive"
      | CaseOnPrivateInd _ -> str"CaseOnPrivateInd"
      | WrongCaseInfo _ -> str"WrongCaseInfo"
      | NumberBranches _ -> str"NumberBranches"
      | IllFormedBranch _ -> str"IllFormedBranch"
      | IllFormedCaseParams -> str "IllFormedCaseParams"
      | BadProjType _ -> str "BadProjType"
      | Generalization _ -> str"Generalization"
      | ActualType _ -> str"ActualType"
      | IncorrectPrimitive _ -> str"IncorrectPrimitive"
      | CantApplyBadType ((n,a,b),{uj_val = hd; uj_type = hdty},args) ->
        let pp_arg i judge =
          hv 1 (str"arg " ++ int (i+1) ++ str"= " ++
                Constr.debug_print judge.uj_val ++
                str ",type= " ++ Constr.debug_print judge.uj_type) ++ fnl ()
        in
        Feedback.msg_notice (str"====== ill-typed term ====" ++ fnl () ++
                       hov 2 (str"application head= " ++ Constr.debug_print hd) ++ fnl () ++
                       hov 2 (str"head type= " ++ Constr.debug_print hdty) ++ fnl () ++
                       str"arguments:" ++ fnl () ++ hv 1 (prvecti pp_arg args));
        Feedback.msg_notice (str"====== type error ====@" ++ fnl () ++
                             Constr.debug_print b ++ fnl () ++
                             str"is not convertible with" ++ fnl () ++
                             Constr.debug_print a ++ fnl ());
        Feedback.msg_notice (str"====== universes ====" ++ fnl () ++
                             (UGraph.pr_universes Univ.Level.raw_pr
                                (UGraph.repr (Environ.universes ctx))));
        str "CantApplyBadType at argument " ++ int n
      | CantApplyNonFunctional _ -> str"CantApplyNonFunctional"
      | IllFormedRecBody _ -> str"IllFormedRecBody"
      | IllTypedRecBody _ -> str"IllTypedRecBody"
      | UnsatisfiedUnivConstraints _ -> str"UnsatisfiedUnivConstraints"
      | UnsatisfiedPConstraints _ -> str"UnsatisfiedPConstraints"
      | NotAllowedSProp -> str"NotAllowedSProp"
      | BadBinderRelevance _ -> str"BadBinderRelevance"
      | BadCaseRelevance _ -> str"BadCaseRelevance"
      | BadInvert -> str"BadInvert"
      | UndeclaredQualities _ -> str"UndeclaredQualities"
      | UndeclaredUniverses _ -> str"UndeclaredUniverse"
      | BadVariance _ -> str "BadVariance"
      | BadQVariance _ -> str "BadQVariance"
      | UndeclaredUsedVariables _ -> str "UndeclaredUsedVariables"
      | IllFormedConstant (cst, can) ->
        NameRefusal.explain_ill_formed "Constant" (Constant.user cst) (Constant.canonical cst) can
      | IllFormedInductive (mind, can) ->
        NameRefusal.explain_ill_formed "Inductive" (MutInd.user mind) (MutInd.canonical mind) can
      | ArrayTooLong _ -> str "ArrayTooLong"
      ))

  | InductiveError (_env, e) ->
    NameRefusal.explain_inductive_error e

  | CheckInductive.InductiveMismatch (mind, field) ->
    NameRefusal.explain_inductive_mismatch mind field

  | Mod_checking.BadConstant (cst, why) ->
    NameRefusal.explain_bad_constant cst why

  | CheckWorkers.CheckError (job, e) ->
    (* A refusal's block holds the constant's name as the refusal holds a
       piece of a file: through [CheckNames.text], and on one line, with no
       break hint before it. *)
    let doing = match job with
      | CheckWorkers.Proof c when MarshalScan.is_load_refusal e ->
        str ("while checking the opaque proof of " ^ CheckNames.text (Constant.to_string c) ^ ".")
      | CheckWorkers.Proof _ | CheckWorkers.Table _ ->
        hov 0 (str "while " ++ CheckWorkers.pr_doing job ++ str ".")
    in
    explain_exn e ++ fnl () ++ doing

  | CheckWorkers.WorkerFailed (pid, status, batch) ->
    let status = match status with
      | Unix.WEXITED n -> str "exited with code " ++ int n
      | Unix.WSIGNALED s -> str "was killed by " ++ str (CheckWorkers.signal_name s)
      | Unix.WSTOPPED s -> str "was stopped by " ++ str (CheckWorkers.signal_name s)
    in
    hov 0 (str "Worker process " ++ int pid ++ spc () ++ status ++ spc () ++
           str "while checking " ++ CheckWorkers.pr_batch batch ++ str ".")

  | Mod_checking.ModuleTypingRefused { library; entry; error } ->
    ModuleRefusal.typing_refused library entry error
  (* The check of a library's modules raises
     [Mod_checking.ModuleTypingRefused] (the arm above), not this one, and no
     other path of rocqchk is known to raise [ModuleTypingError]. This arm is
     a defensive printer: such an error prints as a refusal, not as an
     anomaly. *)
  | Modops.ModuleTypingError e -> ModuleRefusal.typing e
  | Mod_checking.UnknownModule { library; mp } -> ModuleRefusal.unknown_module library mp
  | CheckResolvers.UnjustifiedEntry { library; owner; why } ->
    ModuleRefusal.unjustified library owner why

  | Assert_failure (s,b,e) ->
      hov 0 (anomaly_string () ++ str "assert failure" ++ spc () ++
               (if s = "" then mt ()
                else
                  (str "(file \"" ++ str s ++ str "\", line " ++ int b ++
                   str ", characters " ++ int e ++ str "-" ++
                   int (e+6) ++ str ")")) ++
               report ())
  | e -> CErrors.print e (* for anomalies and other uncaught exceptions *)

let profile = ref None

(* The verdict file of a -compare run goes first, before the command line is
   parsed or anything is checked, so that a run that stops early -- a usage
   error, a malformed config, a challenge file's sha256, an answer that fails
   its check -- leaves no earlier run's verdict where a reader would take it
   for this run's (dispatch://BET-895, P2-1). The file is the argument after
   any "-compare-out" token. One that cannot be removed is emptied, which no
   reader takes for a verdict. *)
let remove_stale_verdicts args =
  let rec scan = function
    | "-compare-out" :: f :: rem ->
      (try Sys.remove f with Sys_error _ ->
         try close_out (open_out_gen [Open_wronly; Open_trunc] 0 f) with Sys_error _ -> ());
      scan rem
    | _ :: rem -> scan rem
    | [] -> ()
  in
  scan args

let parse_args argv =
  let rec parse = function
    | [] -> ()
    | "-impredicative-set" :: rem ->
      set_impredicative_set (); parse rem

    | "-indices-matter" :: rem ->
      indices_matter:=true; parse rem

    | "-bytecode-compiler" :: "yes" :: rem ->
      enable_vm := true; parse rem
    | "-bytecode-compiler" :: "no" :: rem ->
      enable_vm := false; parse rem

    | "-coqlib" :: s :: rem ->
      if not (exists_dir s) then
        fatal_error (str "Directory '" ++ str s ++ str "' does not exist") 1;
      set_coqlib s;
      parse rem

    | "-boot" :: rem ->
      set_boot ();
      parse rem

    | ("-Q"|"-R") :: d :: p :: rem -> set_include d p;parse rem
    | ("-Q"|"-R") :: ([] | [_]) -> usage 1

    | "-d" :: s :: rem ->
      CDebug.set_flags s;
      parse rem
    | "-debug" :: rem -> CDebug.set_debug_all true; parse rem

    | "-profile" :: s :: rem ->
      profile := Some s;
      parse rem

    | "-profile" :: [] -> usage 1

    | "-where" :: _ ->
      let env = Boot.Env.init_with ~coqlib:!coqlib in
      let rocqlib = Boot.Env.coqlib env |> Boot.Path.to_string in
      print_endline rocqlib;
      exit 0

    | ("-?"|"-h"|"-H"|"-help"|"--help") :: _ -> usage 0

    | ("-v"|"--version") :: _ -> version ()
    | ("-m" | "--memory") :: rem -> Check_stat.memory_stat := true; parse rem
    | ("-o" | "--output-context") :: rem ->
        Check_stat.output_context := true; parse rem

    | "-admit" :: s :: rem -> add_admit s; parse rem
    | "-admit" :: [] -> usage 1

    | "-norec" :: s :: rem -> add_norec s; parse rem
    | "-norec" :: [] -> usage 1

    | "-silent" :: rem ->
        Flags.quiet := true; parse rem

    | "-j" :: n :: rem -> set_jobs n; parse rem
    | "-j" :: [] -> usage 1

    | "-worker-budget" :: s :: rem -> set_worker_budget s; parse rem
    | "-worker-budget" :: [] -> usage 1

    | "-cost-hints" :: f :: rem -> set_cost_hints f; parse rem
    | "-cost-hints" :: [] -> usage 1

    | "-statement-report" :: f :: rem ->
        (* Read now, so that a malformed file stops the run before any
           library is loaded. *)
        statement_report := Some (Check_closure.read_requests f); parse rem
    | "-statement-report" :: [] -> usage 1

    | "-compare" :: f :: rem ->
        (* Read now, so that a malformed config stops the run before any
           library is loaded. A pre-checked library loads without a check,
           through the admit list ([compile_files]). *)
        compare_config := Some (Check_compare.read_config f); parse rem
    | "-compare" :: [] -> usage 1

    | "-challenge" :: d :: rem ->
        if not (exists_dir d) then
          fatal_error (str "Directory '" ++ str d ++ str "' does not exist") 1;
        compare_challenge := Some d; parse rem
    | "-challenge" :: [] -> usage 1

    | "-compare-out" :: f :: rem -> compare_out := Some f; parse rem
    | "-compare-out" :: [] -> usage 1

    | "-sha256" :: f :: rem ->
        print_endline (Check_compare.sha256_of_file f);
        sha256_files := f :: !sha256_files; parse rem
    | "-sha256" :: [] -> usage 1

    | s :: _ when s<>"" && s.[0]='-' ->
        fatal_error (str "Unknown option " ++ str s) 1
    | s :: rem ->  add_compile s; parse rem
  in
  let args = List.tl (Array.to_list argv) in
  remove_stale_verdicts args;
  parse args;
  (* [-sha256] is a probe of the comparator's own digest, nothing else. *)
  if not (CList.is_empty !sha256_files) then exit 0;
  match !compare_config, !compare_challenge, !compare_out with
  | None, None, None | Some _, Some _, Some _ -> ()
  | _ ->
    fatal_error
      (str "Options -compare, -challenge and -compare-out go together.") 1

let init_profile ~file =
  let ch = open_out file in
  let fname = Filename.basename file in
  NewProfile.init { output = Format.formatter_of_out_channel ch; fname; };
  at_exit (fun () ->
      NewProfile.finish ();
      close_out ch)

(* XXX: At some point we need to either port the checker to use the
   feedback system or to remove its use completely. *)
let init_with_argv argv =
  let _fhandle = Feedback.(add_feeder (console_feedback_listener Format.err_formatter)) in
  try
    parse_args argv;
    Option.iter (fun file -> init_profile ~file) !profile;
    CheckWorkers.set_jobs ~profiling:(Option.has_some !profile) !jobs;
    if CDebug.(get_flag misc) then Printexc.record_backtrace true;
    let coqenv = Boot.Env.maybe_init ~boot:!boot ~coqlib:!coqlib
        ~warn_ignored_coqlib:CWarnings.warn_ignored_coqlib
    in
    Flags.if_verbose (fun () -> print_header coqenv ()) ();
    let () = match coqenv with
      | Boot -> ()
      | Env coqenv ->
        let rocqpath = Envars.coqpath () in
        init_load_path coqenv ~rocqpath;
        compare_trusted := trusted_dirs coqenv ~rocqpath
    in
    (* additional loadpath, given with -R/-Q options *)
    NewProfile.profile "add_load_paths" (fun () ->
        List.iter
          (fun (unix_path, rocq_root) -> add_rec_path ~unix_path ~rocq_root)
          (List.rev !includes))
      ();
    user_includes := List.rev !includes;
    includes := [];
    make_senv ()
  with e ->
    fatal_error (str "Error during initialization :" ++ (explain_exn e)) (CErrors.exit_code e)

let init() = init_with_argv Sys.argv

let exit_code = function
  | CheckWorkers.CheckError (_, e) -> CErrors.exit_code e
  | CheckWorkers.WorkerFailed (_, Unix.WEXITED n, _) when n <> 0 -> n
  | CheckWorkers.WorkerFailed _ -> 1
  | e -> CErrors.exit_code e

(* The error [e] ends the run: its backtrace with -d misc, its text, then its
   exit code. *)
let fatal_exn e =
  if CDebug.(get_flag misc) then Printexc.print_backtrace stderr;
  fatal_error (explain_exn e) (exit_code e)

(* Prints a worker's error as [fatal_exn] does but does not exit; the
   worker's handler returns the exit code. *)
let () = CheckWorkers.set_error_printer (fun e ->
    if CDebug.(get_flag misc) then Printexc.print_backtrace stderr;
    print_fatal_error (explain_exn e))

let run senv =
  try
    let senv = compile_files senv in
    flush_all(); senv
  with e -> fatal_exn e

(* The report is evidence beside the verdict, never the verdict: a report
   that cannot be completed is left without its end marker, which a reader
   takes as no report, and the exit status is unchanged. It comes before the
   context summary. The run goes on to exit 0, so the warning escapes the text
   of the exception, which can quote a name read from a library (checkNames.mli).
   The text is the one [explain_exn] returns: it prints the terms of a
   [CantApplyBadType] type error itself, but nothing in the report raises one.
   A loader refusal ([MarshalScan.Load_refused], from a table of opaque proofs
   the report reads after the libraries were interned, such as one whose
   bytes changed since) is not a report that cannot be completed: it ends the
   run as [fatal_exn] does, exit 1, as the same refusal does when the library
   is interned. *)
let print_statement_report env requests =
  try
    let own = own_libraries () in
    let library dp = List.exists (DirPath.equal dp) own in
    Check_closure.print ~library env CheckLibrary.indirect_accessor requests
  with
  | e when MarshalScan.is_load_refusal e -> fatal_exn e
  | e when (match e with Sys.Break | Out_of_memory -> false | _ -> true) ->
    Feedback.msg_warning
      (str "Statement report stopped: " ++
       str (String.escaped (Pp.string_of_ppcmds (explain_exn e))))

(* The comparator's verdict is the point of the run, not evidence beside it:
   a run that could not complete -- a challenge file whose sha256 differs, a
   pre-checked library the two sides disagree on, a theorem the challenge
   does not hold -- exits non-zero and writes no verdict file. A verdict,
   whatever it says, leaves the exit status at 0, except with -o: the context
   summary is printed after the verdict file is written, and a summary the
   walk of mod_impl.ml could not complete makes the run exit 1. *)
let run_compare env =
  match !compare_config with
  | None -> ()
  | Some cfg ->
    let dir = Option.get !compare_challenge and out = Option.get !compare_out in
    let answer_deps = CheckLibrary.interned_deps () in
    (* The challenge directory stands in for the answer's directory under
       each root that an answer library named on the command line lives
       under, by the one rule of "under a root" below: a checked name equal
       to a root does not select it. A root that only a pre-checked library
       or another shared tree uses is left alone: the challenge directory
       does not hold it.

       Both selection forms that name a library to CHECK count: the
       positional names ([compile_list], checked with their dependencies)
       and -norec ([norec_list], checked alone), which is the form the
       grading side sends. -admit names a library to load WITHOUT
       checking it and never selects an answer library, so [admit_list]
       is left out. It holds only the libraries given with -admit: the
       config's pre-checked libraries join the admit list in
       [compile_files], not there. *)
    let name_of = function
      | CheckLibrary.LogicalFile p ->
        String.concat "." (List.rev p.CheckLibrary.dirpath @ [p.CheckLibrary.basename])
      | CheckLibrary.PhysicalFile f -> Filename.remove_extension (Filename.basename f)
    in
    let checked_names =
      List.map name_of !compile_list @ List.map name_of !norec_list
    in
    let substitutes root =
      let r = DirPath.to_string root in
      List.exists (fun n -> CString.is_prefix (r ^ ".") n) checked_names
    in
    (* [challenge_roots] are the roots the challenge stands in for, one per
       -Q or -R that binds such a root, in command-line order, and
       [prefixes] each of them with the dot after it, which starts every
       library name under it. A library is under a root when its name is
       the root's followed by at least one more component; a library whose
       name is a root's own is not under that root, since that root's
       directory cannot hold it (with -Q d1 A -Q d2 A.B, the library A.B is
       under A and not under A.B). [substitutes] applies that one rule to
       the checked names, and [path_below_root] to every library, which the
       comparator counts as under such a root exactly when it gives a path,
       and [open_roots] are the bound roots not in the list.

       A library under one of those roots, unless pre-checked, is the
       answer's own: the challenge directory holds its counterpart, at the
       path [path_below_root] gives. Every other library the answer loaded,
       unless pre-checked, is a shared one -- one of the image's own, which
       a -compare run takes only from the directories it trusts for them
       ([compare_trusted]) -- and the challenge environment loads the same
       ones, so that a constraint one of them carries is not read as a
       constraint the answer invented.

       The premise, from R5 of dispatch://BET-894, is that the command line
       names for a check a library under each root that holds an answer
       library: a library of the answer's own then lives under a root the
       challenge stands in for, and what is left over is the image's. A
       library under such a root is not always checked itself. One given
       with -admit is loaded without a check and accepted so, and the
       verdict lists it ([admitted]). Any other one the run loads without a
       check -- a dependency of a library given with -norec or -admit -- is
       refused by [Check_compare.run] ([check_unchecked]) unless the config
       pre-checks it or pins its sha256 as a challenge file. *)
    let challenge_roots =
      CList.map_filter (fun (_, rocq_root) ->
          if substitutes rocq_root then Some rocq_root else None)
        !user_includes
    in
    let prefixes = List.map (fun root -> DirPath.to_string root ^ ".") challenge_roots in
    (* The path of a library's .vo file below the directory of the root the
       challenge stands in for that holds it, one directory per name
       component ("X/Y.vo" for <root>.X.Y): the challenge directory holds the
       challenge's file of that library there. When several such roots hold
       it, the path is the one below the longest root. *)
    let path_below_root lib =
      let l = DirPath.to_string lib in
      let below = CList.map_filter (fun p ->
          if CString.is_prefix p l then
            let n = String.length p in
            Some (String.sub l n (String.length l - n))
          else None)
          prefixes
      in
      match List.sort (fun a b -> Int.compare (String.length a) (String.length b)) below with
      | [] -> None
      | rel :: _ -> Some (String.concat Filename.dir_sep (String.split_on_char '.' rel) ^ ".vo")
    in
    (* The bound roots the challenge does NOT stand in for. The answer's
       build can write under one of them, so the comparator refuses a run
       that loaded a library from one unless the config pre-checks it. *)
    let open_roots =
      CList.map_filter (fun (unix_path, rocq_root) ->
          if List.exists (DirPath.equal rocq_root) challenge_roots then None
          else Some (rocq_root, unix_path))
        !user_includes
    in
    (* A -Q that binds one of the image's own top-level names, or the empty
       root, puts the answer's directory where a library the challenge reads
       from the image is looked up: the two sides would then read different
       files under one name, and the one the answer wrote would decide. The
       empty root binds EVERY name. Refused outright, because no config can
       make it safe, and nothing a graded run does needs it: the route binds
       one root, the project's own. *)
    List.iter (fun (unix_path, rocq_root) ->
        let head = match List.rev (DirPath.repr rocq_root) with
          | [] -> None
          | id :: _ -> Some (Id.to_string id)
        in
        match head with
        | None ->
          fatal_error
            (str ("The directory " ^ unix_path ^ " is bound to the empty root, which binds \
                   every library name the image serves. A -compare run refuses it."))
            1
        | Some h when List.exists (String.equal h) !image_roots ->
          fatal_error
            (str ("The directory " ^ unix_path ^ " is bound to " ^ DirPath.to_string rocq_root ^
                  ", a name the image's own load path serves. A -compare run refuses it: the \
                   two sides would read different files under one library name."))
            1
        | Some _ -> ())
      !user_includes;
    try
      let t =
        Check_compare.prepare cfg ~dir ~out ~path_below_root ~open_roots
          ~bound_dirs:(List.map fst !user_includes) ~trusted:!compare_trusted
          ~add_challenge_load_path:(fun () ->
              List.iter (fun rocq_root -> add_rec_path ~unix_path:dir ~rocq_root)
                challenge_roots)
      in
      (* The libraries given with -admit, each by its full logical name, once,
         in command-line order. *)
      let admitted =
        List.rev
          (List.fold_left (fun acc lib ->
               CList.add_set DirPath.equal (CheckLibrary.library_name lib) acc)
              [] (List.rev !admit_list))
      in
      Check_compare.run t env CheckLibrary.indirect_accessor (make_senv ()) ~answer_deps
        ~admitted
    with e -> fatal_exn e


let main () =
  let senv = init() in
  Check_stat.start_summary !Check_stat.output_context;
  let senv, opac = run senv in
  let env = Safe_typing.env_of_safe_env senv in
  Option.iter (print_statement_report env) !statement_report;
  run_compare env;
  (* A summary the walk of mod_impl.ml could not complete is refused with a
     user error, reported as a check's error is. *)
  (try Check_stat.stats env opac with e -> fatal_exn e);
  exit 0
