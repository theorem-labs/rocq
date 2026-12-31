(************************************************************************)
(*         *      The Rocq Prover / The Rocq Development Team           *)
(*  v      *         Copyright INRIA, CNRS and contributors             *)
(* <O___,, * (see version control and CREDITS file for authors & dates) *)
(*   \VV/  **************************************************************)
(*    //   *    This file is distributed under the terms of the         *)
(*         *     GNU Lesser General Public License Version 2.1          *)
(*         *     (see LICENSE file for the text of the license)         *)
(************************************************************************)

let coqc_init ((_,color_mode),_) injections ~opts =
  Flags.quiet := true;
  System.trust_file_cache := true;
  Colors.init_color color_mode;
  DebugHook.Intf.(set
    { read_cmd = Coqtop.ltac_debug_parse
    ; submit_answer = Coqtop.ltac_debug_answer
    ; isTerminal = true
    });
  injections

let coqc_specific_usage = Boot.Usage.{
  executable_name = "rocq compile";
  extra_args = "file...";
  extra_options = "\n\
rocq compile specific options:\
\n  -o f.vo                use f.vo as the output file name\
\n  -verbose               compile and output the input file\
\n  -noglob                do not dump globalizations\
\n  -dump-glob f           dump globalizations in file f (to be used by coqdoc)\
\n  -vos                   process statements but ignore opaque proofs, and produce a .vos file\
\n  -vok                   process the file by loading .vos instead of .vo files for\
\n                         dependencies, and produce an empty .vok file on success\
\n  -record-timeouts       write f.timeouts.json beside the output file, saying how\
\n                         many timeouts this compilation armed and how many\
\n                         fired, tactic workers included, and the sha256 of the\
\n                         output file; refuses -async-proofs and -vos\
\n  -write-interface       write f.vos beside f.vo: the library with its opaque\
\n                         proofs left out; neither file stores a source position;\
\n                         refuses -async-proofs, -vos and -vok, and an object\
\n                         whose source positions it cannot remove\
\n"
}

let coqc_main ((copts,_),stm_opts) injections ~opts =
  Topfmt.(in_phase ~phase:CompilationPhase)
    Ccompile.compile_file opts stm_opts copts injections;

  flush_all();

  if copts.Coqcargs.output_context then begin
    let sigma, env = let e = Global.env () in Evd.from_env e, e in
    let access = Library.indirect_accessor[@@warning "-3"] in
    Feedback.msg_notice Pp.(
        Prettyp.print_full_pure_context access env sigma ++ fnl ())
  end;
  ()

let coqc_run copts ~opts injections =
  let _feeder = Feedback.add_feeder Coqloop.coqloop_feed in
  try
    coqc_main ~opts copts injections;
    exit 0
  with exn ->
    flush_all();
    Topfmt.print_err_exn exn;
    flush_all();
    let exit_code = CErrors.exit_code exn in
    exit exit_code

let incompatible option what why =
  CErrors.user_err
    Pp.(str option ++ str " is incompatible with " ++ str what ++ str ": " ++ str why ++ str ".")

(* -record-timeouts reports the timeouts of this process, and the tactic
   workers of the par: selector send theirs back with each answer
   (Partac.TacTask). A delegated proof does not, so the two ways of asking
   for one are refused rather than silently uncounted: -async-proofs, and
   -vos, which turns asynchronous proofs on below. The compilation is
   otherwise the one without the option. *)
let check_countable_timeouts opts stm_opts =
  let open Stm.AsyncOpts in
  let refuse what =
    incompatible "-record-timeouts" what "a timeout armed in a delegated proof is not counted" in
  if stm_opts.async_proofs_mode <> APoff then refuse "-async-proofs";
  if opts.Coqcargs.compilation_mode = Coqcargs.BuildVos then refuse "-vos"

(* -write-interface derives the interface from the .vo that the compilation
   writes, and -vos and -vok write none. Both files must be a function of the
   sources: a worker names the universe levels it makes after itself, and which
   worker takes a proof or a goal of par: depends on the load of the machine.
   So -async-proofs is refused, and par: runs in this process. *)
let fix_interface_opts opts stm_opts =
  let open Stm.AsyncOpts in
  let refuse = incompatible "-write-interface" in
  let () = match opts.Coqcargs.compilation_mode with
    | Coqcargs.BuildVo -> ()
    | Coqcargs.BuildVos | Coqcargs.BuildVok ->
      refuse "-vos and -vok"
        "the interface is written beside the .vo, which they do not write"
  in
  let () = if stm_opts.async_proofs_mode <> APoff then
      refuse "-async-proofs"
        "the universe levels of a delegated proof are named after the worker that ran it"
  in
  let () = if Sys.int_size < 63 then
      refuse "a 32-bit machine" "the numbers of the universe levels need 63 bits"
  in
  { stm_opts with async_proofs_n_tacworkers = 0 }

let fix_stm_opts opts stm_opts =
  let () = if opts.Coqcargs.record_timeouts then check_countable_timeouts opts stm_opts in
  let stm_opts =
    if opts.Coqcargs.write_interface then fix_interface_opts opts stm_opts else stm_opts in
  match opts.Coqcargs.compilation_mode with
  | BuildVos ->
    (* We need to disable error resiliency, otherwise some errors
       will be ignored in batch mode. c.f. #6707

       This is not necessary in the vo case as it fully checks the
       document anyways. *)
    let open Stm.AsyncOpts in
    { stm_opts with
      async_proofs_mode = APon;
      async_proofs_n_workers = 0;
      async_proofs_cmd_error_resilience = false;
      async_proofs_tac_error_resilience = FNone;
    }
  | BuildVo | BuildVok -> stm_opts

let custom_coqc : ((Coqcargs.t * Colors.color) * Stm.AsyncOpts.stm_opt, 'b) Coqtop.custom_toplevel
 = Coqtop.{
  parse_extra = (fun opts extras ->
    let color_mode, extras = Colors.parse_extra_colors ~emacs:opts.config.print_emacs extras in
    let stm_opts, extras = Stmargs.parse_args opts extras in
    let coqc_opts = Coqcargs.parse extras in
    let stm_opts = fix_stm_opts coqc_opts stm_opts in
    ((coqc_opts, color_mode), stm_opts), []);
  usage = coqc_specific_usage;
  init_extra = coqc_init;
  run = coqc_run;
  initial_args = Coqargs.default;
}

let main args =
  let () = Memtrace_init.init () in
  (* A compiled file must not depend on when the GC runs: see
     [Hashset.retain_entries]. Here, before the arguments are read and any
     library is loaded. *)
  let () = Hashset.retain_entries () in
  Coqtop.start_coq custom_coqc args
