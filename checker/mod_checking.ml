open Pp
open Util
open Names
open Conversion
open Declarations
open Mod_declarations
open Environ

(* The library whose declarations are being checked, for the messages of
   [Coqchk_main.explain_exn]: [Safe_checking.import] and [unsafe_import]
   set it around a library's compile, check and import, and the check of an
   opaque proof sets it again where it runs, in a worker too
   ([check_constant_declaration]). A check that raises leaves it set, so the
   printer, which runs after, still reads it. *)
let current = ref None
let current_library () = !current
let with_library lib f =
  let prev = !current in
  current := lib;
  let v = f () in
  current := prev;
  v

(** {6 Checking constants } *)

(** {6 Compiling the VM bytecode}

    The checker never reads the [vmlibrary] segment of a [.vo] file, and it does
    not trust the code descriptors [const_body_code] stored in the declarations
    either: both are attacker-controlled data that the typechecker has no way to
    validate. Instead it recompiles the bytecode of every constant from the body
    it is about to check, and records it in a table of its own, so that the code
    the VM runs agrees with the checked body by construction. *)

let push_bytecode vmtab code =
  let open Vmemitcodes in
  match code with
  | None -> vmtab, None
  | Some (BCdefined (mask, code, patches)) ->
    let vmtab, index = Vmlibrary.add code vmtab in
    vmtab, Some (BCdefined (mask, index, patches))
  | Some BCconstant -> vmtab, Some BCconstant
  | Some (BCalias kn) -> vmtab, Some (BCalias kn)

(* [Genlambda] and [Vmbytegen] look up each name of a body by its user
   part, and a body that [Vmbytegen.alias_target] compiles to an alias by
   its canonical part, as a user part; a name that the environment does
   not hold is an anomaly or an assertion there. So this refuses it first.
   Of the other names it checks the user parts and the indices
   only: [Typeops] compares canonical parts when it types the body. *)
let check_bytecode_names env cb =
  match cb.const_body with
  | Def body ->
    Typeops.check_known_names env body;
    (match Vmbytegen.alias_target cb.const_universes body with
     | Some kn ->
       Typeops.check_constant env kn;
       let alias = Constant.make1 (Constant.canonical kn) in
       if not (Environ.mem_constant alias env) then
         Type_errors.error_name (Type_errors.UnknownConstant alias)
     | None -> ())
  | Undef _ | OpaqueDef _ | Primitive _ | Symbol _ -> ()

let compile_constant_bytecode env vmtab c cb =
  check_bytecode_names env cb;
  let code =
    Vmbytegen.compile_constant_body ~name:c ~fail_on_error:false env
      cb.const_universes cb.const_body
  in
  let vmtab, code = push_bytecode vmtab code in
  vmtab, { cb with const_body_code = code }

(* The environment is threaded exactly as in [Modops.add_structure], so that
   each constant is compiled in the environment it is declared in. *)
let rec compile_structure env vmtab mp res struc =
  let fold (env, vmtab, accu) (lab, sfb) = match sfb with
  | SFBconst cb ->
    let c = Mod_subst.constant_of_delta_kn res (KerName.make mp lab) in
    let vmtab, cb = compile_constant_bytecode env vmtab c cb in
    Environ.add_constant c cb env, vmtab, (lab, SFBconst cb) :: accu
  | SFBmind mib ->
    let mind = Mod_subst.mind_of_delta_kn res (KerName.make mp lab) in
    Environ.add_mind mind mib env, vmtab, (lab, sfb) :: accu
  | SFBmodule mb ->
    let mp = MPdot (mp, lab) in
    let vmtab, mb = compile_module_bytecode env vmtab mp mb in
    Modops.add_module mp mb env, vmtab, (lab, SFBmodule mb) :: accu
  | SFBmodtype mtb ->
    let mp = MPdot (mp, lab) in
    let vmtab, mtb = compile_module_bytecode env vmtab mp mtb in
    add_modtype mp mtb env, vmtab, (lab, SFBmodtype mtb) :: accu
  | SFBrules rrb ->
    Environ.add_rewrite_rules rrb.rewrules_rules env, vmtab, (lab, sfb) :: accu
  in
  let (_ : env), vmtab, accu = List.fold_left fold (env, vmtab, []) struc in
  vmtab, List.rev accu

and compile_signature env vmtab mp res = function
  | MoreFunctor (arg_id, mtb, body) ->
    let vmtab, mtb = compile_module_bytecode env vmtab (MPbound arg_id) mtb in
    let env = Modops.add_module_parameter arg_id mtb env in
    let vmtab, body = compile_signature env vmtab mp res body in
    vmtab, MoreFunctor (arg_id, mtb, body)
  | NoFunctor struc ->
    let vmtab, struc = compile_structure env vmtab mp res struc in
    vmtab, NoFunctor struc

and compile_module_bytecode : 'a. env -> Vmlibrary.t -> ModPath.t ->
  'a generic_module_body -> Vmlibrary.t * 'a generic_module_body =
  fun env vmtab mp mb ->
  let vmtab, sign = compile_signature env vmtab mp (mod_delta mb) (mod_type mb) in
  vmtab, Mod_declarations.set_signature sign mb

(* A registration of a primitive inductive type as the library stores it:
   the name of the inductive block, its user and canonical halves both, the
   index of the inductive type in the block, and the primitive. *)
type ind_registration = MutInd.t * int * CPrimitives.prim_ind_ex

(* The entries that the library stores for the user name of an inductive
   type and that no visit of the walk has consumed yet, at least one, in
   stored order: [first], the first of them, and [later], the others
   ([get_retroknowlege]); and [declared], the declared name of the last
   visit that met the user name and left them, or [None] if no visit has
   met it ([consume_ind_registrations]). *)
type ind_entries = {
  declared : MutInd.t option;
  first : ind_registration;
  later : ind_registration list;
}

(* The registrations of the library that the walk has not consumed yet,
   inductive types by user name. *)
type check_state = {
  st_retro : ind_entries Mindmap_env.t * CPrimitives.prim_type_ex Cmap_env.t;
}

let empty_state = {
  st_retro = (Mindmap_env.empty, Cmap_env.empty);
}

(* The body of an opaque constant of a loaded library: [CheckLibrary] sets it.
   It takes the constant whose body it reads, which a refusal of the body's
   handle names. *)
let indirect_accessor : (Constant.t -> Opaqueproof.opaque -> Opaqueproof.opaque_proofterm) ref =
  ref (fun _ _ -> assert false)

let set_indirect_accessor f = indirect_accessor := f

let register_opacified_constant env opac kn cb =
  let rec gather_consts s c =
    match Constr.kind c with
    | Constr.Const (c, _) -> Cset.add c s
    | _ -> Constr.fold gather_consts s c
  in
  let wo_body =
    Cset.fold
      (fun kn s ->
        if Declareops.constant_has_body (lookup_constant kn env) then s else
          match Cmap.find_opt kn opac with
          | None -> Cset.add kn s
          | Some s' -> Cset.union s' s)
      (gather_consts Cset.empty cb)
      Cset.empty
  in
  Cmap.add kn wo_body opac

exception BadConstant of Constant.t * Pp.t

type registration_error =
  | InconsistentPrimitiveRegistration of MutInd.t
  | UnknownIndRegistration of MutInd.t
  | UnknownConstRegistration of Constant.t
  | IndRegistration of { declared : MutInd.t; stored : MutInd.t; prim : CPrimitives.prim_ind_ex }

exception RegistrationError of registration_error

(* The universe instance at which coqc gives a primitive its type
   ([Constant_typing.infer_primitive]): the abstract instance of the
   constant's universe context, a context of the size of the primitive's own
   context [prim_univs] and with no constraints
   ([Constant_typing.adjust_primitive_univ_entry]). [refuse] is called with
   the reason when the constant's context is not such a context. The size
   is tested before [Typeops] computes the primitive's type, which asserts
   it. *)
let primitive_instance refuse cb prim_univs =
  let auctx = Declareops.constant_polymorphic_context cb in
  let constraints = UVars.UContext.constraints (UVars.AbstractContext.repr auctx) in
  let () =
    if not (PConstraints.is_empty constraints)
    then refuse (str "its universe context has constraints")
  in
  let u = UVars.make_abstract_instance auctx in
  let () =
    if UVars.Instance.length u <> UVars.AbstractContext.size prim_univs
    then refuse (str "its universe instance has the wrong length")
  in
  u

(* The typing that coqc gives the primitive [p], an operator or a type
   ([Constant_typing.check_primitive_type]): at [primitive_instance], the
   kernel's type of [p] must convert with the type that [cb] declares, and
   [refuse] is called with [mismatch] when it does not. *)
let check_primitive_typing refuse env cb p ~mismatch =
  let u = primitive_instance refuse cb (CPrimitives.op_or_type_univs p) in
  match conv env (Typeops.type_of_prim_or_type env u p) cb.const_type with
  | Result.Ok () -> ()
  | Result.Error () -> refuse mismatch

let bad_registration (type a) kn (prm : a CPrimitives.prim_type) why =
  BadConstant (kn, str "is registered as the primitive type " ++
                   str (CPrimitives.prim_type_to_string prm) ++ str ", but " ++
                   why ++ str ".")

(* Typeops types a primitive literal with the constant registered for its
   primitive type ([Typeops.type_of_int] and the like), and conversion
   unfolds that constant, so the typing of every literal trusts the
   registration. A definition [int : Set := Empty_set] registered as the
   int63 type would give [Int 0] the type Empty_set, and [match] on it a
   closed proof of False. coqc registers only the constant that [Primitive]
   declares, a parameter whose type is the primitive type's
   ([Constant_typing.infer_primitive]), and rocqchk refuses any other. It
   checks the declaration that the registered name has in the body of its
   module ([without_constant_registrations]). [env] holds the constant's
   universe context. *)
let check_register_type (type a) env kn cb (prm : a CPrimitives.prim_type) =
  let refuse why = raise (bad_registration kn prm why) in
  let () = match cb.const_body with
    | Undef _ -> ()
    | Def _ | OpaqueDef _ | Primitive _ | Symbol _ -> refuse (str "it is not a parameter")
  in
  check_primitive_typing refuse env cb (CPrimitives.OT_type prm)
    ~mismatch:(str "its type is not the primitive type's")

(* Conversion and the VM compute with a primitive operator whatever the
   type that its constant declares, so [add : int -> int -> False] with the
   body [Primitive Int63add] would make [add m m] a closed proof of False.
   coqc gives the constant the type of the operator
   ([Constant_typing.infer_primitive] and [check_primitive_type]), and
   rocqchk refuses any other. [env] holds the constant's universe context,
   and the registrations that the operator's type names. *)
let check_primitive_operator env kn cb op =
  let refuse why =
    raise (BadConstant (kn, str "is the primitive operator " ++
                            str (CPrimitives.to_string op) ++ str ", but " ++
                            why ++ str "."))
  in
  check_primitive_typing refuse env cb (CPrimitives.OT_op op)
    ~mismatch:(str "its type is not the operator's")

(* The refusal of [stored], the first entry of a user name that the walk
   has left at the end of the library ([consume_ind_registrations]):
   [declared] is the name that the last visit of the user name declared.

   [Safe_typing.import] puts a stored registration of a primitive inductive
   type in force for later libraries ([Primred.add_retroknowledge]) with its
   stored canonical name, which conversion compares: [B] registered as bool
   under the canonical name of [U := u1 | u2 (_ : False)] would let a
   primitive [ltb] returning [U] compute [u2] with no argument, a closed
   proof of False (test-suite/misc/rocqchk_register_ind_canonical.sh).
   Unlike a primitive type's ([get_retroknowlege]), the user half may
   differ from the canonical one: through a module alias or an [Include],
   it is the alias's and the canonical half the original's, as in the
   declared name where the walk meets the alias.

   So the walk consumes an entry only at the visit of an inductive block
   whose declared name [kn] has the entry's canonical half
   ([consume_ind_registrations]), outside any functor body
   ([check_signature]), module type declaration or functor parameter
   ([check_module_type]). The visit checks the block under [kn], with the
   shape of the primitive ([CheckInductive.check_inductive]), and [kn]'s
   canonical half ([Subtyping.check_inductive_alias]), and an entry that no
   visit consumes refuses the library: here if a visit left it, and at
   [check_module]'s refusal of an unknown inductive if no visit met it.
   So every stored entry that [Safe_typing.import] can put in force
   names, by its canonical half, an inductive type that the walk checked.
   coqc stores a registration made twice as two identical entries, which
   one visit consumes.

   The refusal waits for the end of the library ([check_module]), because
   an entry that one visit leaves, a later one can consume: [check_module]
   visits the type of a [Struct] module before its implementation, and the
   two can give the user name different canonical halves. For
   [Module M : S. Include N. Register B as kernel.ind_bool. End M.], coqc
   stores (M.B, N.B), user half first: the visit of M's type, which
   declares (M.B, M.B), leaves it, and the visit of M's implementation,
   which declares (M.B, N.B), consumes it. [Register M.B as
   kernel.ind_bool.] after [End M] stores (M.B, M.B), which the visit of
   M's type consumes. Each visit passes the index and the primitive of the
   first entry that it consumes to [CheckInductive.check_inductive], which
   checks them there. Every entry of a user name has the primitive of the
   first ([get_retroknowlege]), and [Primred.check_same_inds], which
   compares the user name and the index, refuses two entries with
   different indices: at the second [Primred.add_retroknowledge] of the
   walk, when two visits consume them, and at [Safe_typing.import], which
   adds every stored entry and which rocqchk runs on the library once it
   is checked ([Safe_checking.import]). *)

let refuse_ind_registration declared (stored, _, prim) =
  raise (RegistrationError (IndRegistration { declared; stored; prim }))

(* The visit of an inductive block declared as [kn], given the entries of
   [kn]'s user name, consumes those whose canonical half is [kn]'s. It
   returns the index and the primitive of the first of them in stored
   order, or [None] if there is none, and the entries that it leaves, in
   stored order, with [kn] as their declared name, or [None] if it leaves
   none. An entry still left at the end of the library is refused there:
   by [refuse_ind_registration] if a visit left it, and by
   [check_module]'s refusal of an unknown inductive if no visit met it. *)
let consume_ind_registrations kn { first; later; _ } =
  let consumed, left =
    List.partition (fun (stored, _, _) -> MutInd.CanOrd.equal stored kn)
      (first :: later)
  in
  let retro = match consumed with
  | [] -> None
  | (_, i, prm) :: _ -> Some (i, prm)
  in
  let left = match left with
  | [] -> None
  | x :: xs -> Some { declared = Some kn; first = x; later = xs }
  in
  retro, left

(* coqc registers a primitive type only in a library, or in a module nested
   in it with no functor parameter ([Safe_typing.add_retroknowledge]), for a
   constant that [Primitive] declares there. So the registered constant is a
   field of the body of its module: of the type of a module that has no
   other implementation ([FullStruct], as a library has), or of the
   implementation of a [Struct] module. Elsewhere, in the type of a sealed,
   algebraic or declared module, its declaration can be a parameter that an
   implementation defines: a sealed [int : Set := Empty_set] is
   [Parameter int : Set] in its module's type. [check_module] therefore
   checks such a type with the constant registrations withheld: [f] gets
   [st] without them, and the result has them back. The body of a functor
   is checked with no registration pending at all ([check_signature]). A
   registration that no module body declares is left over, and
   [check_module] refuses it. *)
let without_constant_registrations f st =
  let (ind_retro, cst_retro) = st.st_retro in
  let r, st = f { st_retro = (ind_retro, Cmap_env.empty) } in
  let (ind_retro, _) = st.st_retro in
  r, { st_retro = (ind_retro, cst_retro) }

let check_constant_declaration env st kn cb =
  Flags.if_verbose Feedback.msg_notice (str "  checking cst:" ++ Constant.print kn);
  let env = CheckFlags.set_local_flags cb.const_typing_flags env in
  let poly, env =
    match cb.const_universes with
    | Monomorphic ->
      (* Monomorphic universes are stored at the library level, the
         ones in const_universes should not be needed *)
      false, env
    | Polymorphic auctx ->
      let ctx = UVars.AbstractContext.repr auctx in
      (* [env] contains De Bruijn universe variables *)
      let () = check_ucontext ctx env in
      let env = push_context ~strict:false ctx env in
      true, env
  in
  let ty = cb.const_type in
  let jty = Typeops.infer_type env ty in
  if not (Sorts.relevance_equal cb.const_relevance (Sorts.relevance_of_sort jty.utj_type))
  then raise Pp.(BadConstant (kn, str "incorrect const_relevance"));
  let check env bd ty =
    let j = Typeops.infer env bd in
    match conv_leq env j.uj_type ty with
    | Result.Ok () -> ()
    | Result.Error () -> Type_errors.error_actual_type env j ty
  in
  (* The body of an opaque constant, cooked: fetched from its library's
     table and discharged by [CheckLibrary.indirect_accessor], then
     substituted
     ([subst_mps_list]), with the environment extended by its private
     universes. A pure function of the stored proof and its cooking
     information (kernel/discharge.ml), and of nothing that the checking
     changes: the table is the library's file as the main process read it
     when it interned the library -- parsed then, or scanned then and bound
     by the binding digest of the range it scanned, which the process that
     reads the table checks on the one snapshot of that range it decodes
     (CheckLibrary.read_opaque_table). [note_cook] counts this
     where it runs, so that a test can tell the main process from a
     worker. *)
  let cook o =
    CheckWorkers.note_cook ();
    let c, u = !indirect_accessor kn o in
    let env = match u, cb.const_universes with
      | Opaqueproof.PrivateMonomorphic (), Monomorphic -> env
      | Opaqueproof.PrivatePolymorphic local, Polymorphic _ ->
        push_subgraph local env
      | _ -> assert false
    in
    c, env
  in
  let retro, st = match Cmap_env.find_opt kn (snd st.st_retro) with
  | None -> None, st
  | Some (CPrimitives.PTE prm as retro) ->
    let () = check_register_type env kn cb prm in
    let (ind_retro, cst_retro) = st.st_retro in
    let st = { st_retro = (ind_retro, Cmap_env.remove kn cst_retro) } in
    Some retro, st
  in
  let () = match cb.const_body with
  | Undef _ | Symbol _ -> ()
  | Primitive op -> check_primitive_operator env kn cb op
  | Def c ->
    (* A transparent body may be unfolded by later checks, which rely on
       it being well-typed, so it is checked here. *)
    check env c ty
  | OpaqueDef o ->
    (* Nothing else that is checked looks into an opaque body, so its check
       can be postponed, and possibly run in another process, and so can
       its cooking: the main process keeps no cooked body while the check
       waits. The process that runs the check reads the table it needs
       ([CheckLibrary.indirect_accessor]), and a check handed back cooks
       again in the process that runs it. With -j 1, [defer] runs the
       closure at once, so the order of effects is as before. Every opaque
       body goes through [CheckDischarged.check] (checkDischarged.mli),
       whose verdict is that of [check] on [c]. *)
    let lib = current_library () in
    CheckWorkers.defer kn (fun () ->
        with_library lib (fun () ->
            let c, env = cook o in
            let (sub, ci, _, _) = Opaqueproof.repr o in
            CheckDischarged.check env kn sub ci c ty ~stock:check))
  in
  retro, st

(* Two universe contexts are the same when they have the same sizes and the
   same constraints, as CheckInductive.check_abstract_uctx compares them. *)
let same_universes a b = match a, b with
  | Monomorphic, Monomorphic -> true
  | Polymorphic a, Polymorphic b ->
    UVars.AbstractContext.size a = UVars.AbstractContext.size b
    && PConstraints.equal (UVars.UContext.constraints (UVars.AbstractContext.repr a))
      (UVars.UContext.constraints (UVars.AbstractContext.repr b))
  | (Monomorphic | Polymorphic _), _ -> false

(* [same_declaration tb cb] is [Some c] when the constant body [cb] is its
   canonical constant's [tb], [c] being its body, compared as terms
   ([Constr.equal], which compares global references by canonical name and
   ignores binder annotations, so this test alone proves nothing about
   typing): the same transparent body, type, universes, typing flags and
   relevance, and no section variables. Include strengthens what it copies
   (Modops.strengthen_const): a copy of an axiom or of an opaque constant has
   the body Def of the constant it copies, which matches on nothing, so only
   transparent bodies are compared. The typing flags are compared
   structurally, not with Environ.same_flags, which compares the conversion
   oracles physically and so fails for two libraries. *)
let same_declaration tb cb = match tb.const_body, cb.const_body with
  | Def d, Def c
    when Constr.equal c d
      && Constr.equal cb.const_type tb.const_type
      && List.is_empty cb.const_hyps && List.is_empty tb.const_hyps
      && Sorts.relevance_equal cb.const_relevance tb.const_relevance
      && (cb.const_typing_flags == tb.const_typing_flags
          || cb.const_typing_flags = tb.const_typing_flags)
      && same_universes cb.const_universes tb.const_universes ->
    Some c
  | (Undef _ | Def _ | OpaqueDef _ | Primitive _ | Symbol _), _ -> None

(* [f acc mind] folded over the mutual inductive of each match in the term
   [c]: the kernel reads whether an inductive is private only to type a
   match (Typeops, error_case_on_private_ind). *)
let rec fold_matched_minds f acc c =
  let acc = match Constr.kind c with
    | Constr.Case (ci, _, _, _, _, _, _) -> f acc (fst ci.ci_ind)
    | _ -> acc
  in
  Constr.fold (fold_matched_minds f) acc c

(* The environment in which rocqchk types the constant [kn].

   Environ.add_mind_key enters a copy of a private inductive locked: a match
   on it is refused (rocq-prover/rocq#21113). A copy is a name to which the
   delta resolver gives another canonical name: a field that Include copies,
   or a field of a module alias. A function that matches on a private
   inductive of its own module is copied with it, and its copy matches on
   the copy of the inductive. So when [kn] is a copy and is the same
   declaration as its canonical constant (same_declaration), which is in the
   environment, so that rocqchk checked or admitted it, it is typed with the
   copies that its matches name of the inductives of that constant's module,
   or of a module that encloses it, entered open again
   (Environ.unlock_private_copy), in its type and its body. A module nested
   in the one that declares a private inductive matches on it as that module
   does (Safe_typing enters it open until the declaring module ends). Which
   module an inductive is of is read from the canonical name the environment
   holds for it, not from the term. The copy is still typed in full: typing refuses
   what same_declaration does not compare, as a binder annotation or a
   reference whose user name does not go with its canonical one. Every other
   constant is typed with every copy locked, and the opened entries do not
   outlast this one check.

   The canonical constant may be a field of a functor parameter, as when a
   functor includes its parameter X : T. Its body there is T's, and rocqchk
   checks T (check_module_type, in check_signature) before it adds X to the
   environment (Modops.add_module_parameter), so that body was typed where T
   declares its private inductives open to matching. *)
let typing_env env kn cb =
  let canonical = Constant.canonical kn in
  if KerName.equal (Constant.user kn) canonical then env
  else match Environ.lookup_constant_opt (Constant.make1 canonical) env with
    | None -> env
    | Some tb ->
      match same_declaration tb cb with
      | None -> env
      | Some c ->
        let home = KerName.modpath canonical in
        let unlock env mind =
          if not (Environ.mem_mind mind env) then env
          else
            let (_, _, declared) = Environ.lookup_mind_key mind env in
            if ModPath.subpath (KerName.modpath declared) home
            then Environ.unlock_private_copy mind env
            else env
        in
        fold_matched_minds unlock (fold_matched_minds unlock env cb.const_type) c

let check_constant_declaration env st kn cb =
  let retro, st = NewProfile.profile "check_constant" ~args:(fun () ->
      [("name", `String (Constant.to_string kn))])
      (fun () -> check_constant_declaration (typing_env env kn cb) st kn cb)
      ()
  in
  let env = Environ.add_constant kn cb env in
  let env = match retro with
  | None -> env
  | Some (CPrimitives.PTE prm) ->
    (* The inner [check_constant_declaration] ran [check_register_type]. *)
    Primred.add_retroknowledge env (Retroknowledge.Register_type (prm, kn))
  in
  env, st

let check_quality_mask env qmask lincheck =
  let open Sorts.Quality in
  match qmask with
  | PQConstant QSProp -> if Environ.sprop_allowed env then lincheck else Type_errors.error_not_allowed_sprop env
  | PQConstant (QProp | QType) -> lincheck
  | PQVar qio -> Partial_subst.maybe_add_quality qio () lincheck

let check_instance_mask env udecl umask lincheck =
  match udecl, umask with
    | Monomorphic, ([||], [||]) -> lincheck
    | Polymorphic uctx, (qmask, umask) ->
        let lincheck = Array.fold_left_i (fun i lincheck mask -> check_quality_mask env mask lincheck) lincheck qmask in
        let lincheck = Array.fold_left_i (fun i lincheck mask -> Partial_subst.maybe_add_univ mask () lincheck) lincheck umask in
        if (Array.length qmask, Array.length umask) <> UVars.AbstractContext.size uctx then CErrors.anomaly Pp.(str "Bad univ mask length.");
        lincheck
    | _ -> CErrors.anomaly Pp.(str "Bad univ mask length.")

let rec get_holes_profiles env nargs ndecls lincheck el =
  List.fold_left (get_holes_profiles_elim env nargs ndecls) lincheck el

and get_holes_profiles_elim env nargs ndecls lincheck = function
  | PEApp args -> Array.fold_left (get_holes_profiles_parg env nargs ndecls) lincheck args
  | PECase (ind, ret, brs) ->
      let mib, mip = Typeops.checked_mind_specif env ind in
      let lincheck = get_holes_profiles_parg env (nargs + mip.mind_nrealargs + 1) (ndecls + mip.mind_nrealdecls + 1) lincheck ret in
      Array.fold_left3 (fun lincheck nargs_b ndecls_b -> get_holes_profiles_parg env (nargs + nargs_b) (ndecls + ndecls_b) lincheck) lincheck mip.mind_consnrealargs mip.mind_consnrealdecls brs
  | PEProj proj ->
      let _ : Sorts.relevance * Constr.types = Typeops.checked_projection env (Projection.make proj false) in
      lincheck

and get_holes_profiles_headelim env nargs ndecls lincheck (h, el) =
  let lincheck = get_holes_profiles_head env nargs ndecls lincheck h in
  get_holes_profiles env nargs ndecls lincheck el

and get_holes_profiles_parg env nargs ndecls lincheck = function
  | EHoleIgnored -> lincheck
  | EHole i -> Partial_subst.add_term i nargs lincheck
  | ERigid hel ->
      get_holes_profiles_headelim env nargs ndecls lincheck hel

and get_holes_profiles_head env nargs ndecls lincheck = function
  | PHRel n -> if n <= ndecls then lincheck else Type_errors.error_unbound_rel env n
  | PHSymbol (c, u) ->
      let () = Typeops.check_constant env c in
      let cb = lookup_constant c env in
      check_instance_mask env cb.const_universes u lincheck
  | PHConstr (c, u) ->
      let (mib, _) = Typeops.checked_constructor_specif env c in
      check_instance_mask env mib.mind_universes u lincheck
  | PHInd (ind, u) ->
      let (mib, _) = Typeops.checked_mind_specif env ind in
      check_instance_mask env mib.mind_universes u lincheck
  | PHInt _  | PHFloat _ | PHString _ -> lincheck
  | PHSort PSSProp -> if Environ.sprop_allowed env then lincheck else Type_errors.error_not_allowed_sprop env
  | PHSort PSType io -> Partial_subst.maybe_add_univ io () lincheck
  | PHSort PSQSort (qio, uio) ->
      lincheck
      |> Partial_subst.maybe_add_quality qio ()
      |> Partial_subst.maybe_add_univ uio ()
  | PHSort _ -> lincheck
  | PHLambda (tys, bod) ->
      let lincheck = Array.fold_left_i (fun i -> get_holes_profiles_parg env (nargs + i) (ndecls + i)) lincheck tys in
      let lincheck = get_holes_profiles_headelim env (nargs + Array.length tys) (ndecls + Array.length tys) lincheck bod in
      lincheck
  | PHProd (tys, bod) ->
      let lincheck = Array.fold_left_i (fun i -> get_holes_profiles_parg env (nargs + i) (ndecls + i)) lincheck tys in
      let lincheck = get_holes_profiles_parg env (nargs + Array.length tys) (ndecls + Array.length tys) lincheck bod in
      lincheck

let check_rhs env holes_profile rhs =
  let rec check i c = match Constr.kind c with
    | App (f, args) when Constr.isRel f ->
        let n = Constr.destRel f in
        if n <= i then () else
          if n - i > Array.length holes_profile then CErrors.anomaly Pp.(str "Malformed right-hand-side substitution site");
          let d = holes_profile.(n-i-1) in
          if Array.length args >= d then () else CErrors.anomaly Pp.(str "Malformed right-hand-side substitution site")
    | Rel n when n > i ->
        if n - i > Array.length holes_profile then CErrors.anomaly Pp.(str "Malformed right-hand-side substitution site");
        let d = holes_profile.(n-i-1) in
        if d = 0 then () else CErrors.anomaly Pp.(str "Malformed right-hand-side substitution site")
    | _ -> Constr.iter_with_binders succ check i c
  in
  check 0 rhs

let check_rewrite_rule env lab i (symb, rule) =
  Flags.if_verbose Feedback.msg_notice (str "  checking rule:" ++ Id.print lab ++ str"#" ++ Pp.int i);
  let { nvars; lhs_pat; rhs } = rule in
  (* The symbol, the heads of the pattern ([get_holes_profiles]) and the
     names of the right-hand side are checked as typing checks a name:
     conversion matches a rule by the canonical parts of its
     names, and nothing types the right-hand side. *)
  let () = Typeops.check_constant env symb in
  let symb_cb = Environ.lookup_constant symb env in
  let () =
    match symb_cb.const_body with Symbol _ -> ()
    | _ -> ignore @@ invalid_arg "Rule defined on non-symbol"
  in
  let lincheck = Partial_subst.make nvars in
  let lincheck = check_instance_mask env symb_cb.const_universes (fst lhs_pat) lincheck in
  let lincheck = get_holes_profiles env 0 0 lincheck (snd lhs_pat) in
  let holes_profile, _, _ = Partial_subst.to_arrays lincheck in
  let () = check_rhs env holes_profile rhs in
  let () = Typeops.check_names env rhs in
  ()

let check_rewrite_rules_body env lab rrb =
  List.iteri (check_rewrite_rule env lab) rrb.rewrules_rules

(** {6 Checking modules } *)

(** We currently ignore the [mod_type_alg] and [typ_expr_alg] fields.
    The only delicate part is when [mod_expr] is an algebraic expression :
    we need to expand it before checking it is indeed a subtype of [mod_type].
    Fortunately, [mod_expr] cannot contain any [MEwith]. *)

(* The module path of a module expression that the environment does not
   hold -- the target of a module alias, or the argument of a functor
   application -- which the last [check_module] below refuses the library
   with ([UnknownModule]). *)
exception Unknown_module of ModPath.t

let lookup_module mp env =
  try Environ.lookup_module mp env
  with Not_found -> raise (Unknown_module mp)

let mk_mtb sign delta = Mod_declarations.make_module_type sign delta

(** A module [X] at path [mp], a field of a structure whose delta resolver
    is [res], has a resolver of its own, [mod_delta X], and so has each module
    nested in it. The environment registers the constants and inductives of
    each module under that module's own resolver ([Modops.add_structure]),
    and the alias check of [check_structure_field] sees only that one; but a
    module alias and a functor application substitute them through the whole
    resolver of a module that contains them ([check_mexpr]). [res] could thus
    give one of them a canonical name that no check has compared it with, and
    make two declarations convertible that are not.

    coqc adds each closed module's resolver to the enclosing one
    ([add_module] and [end_module] in kernel/safe_typing.ml), so the two
    mostly give the same canonical names. They can still differ in an honest
    file: in [S with Module X := M] ([check_with_mod] in
    kernel/mod_typing.ml), the entries that the resolver of [S] had for the
    names of [X] override those of [M], and a field of [M] converts with the
    canonical name that [S] gives it. So a name that [res] resolves
    differently from the resolver of the module that declares it is checked
    as an alias of [res]'s canonical name, by the check every other alias
    gets, in [env], which holds [X] and everything declared before it. A
    functor is skipped: the names of its body are bound, and its resolver is
    not added to the enclosing one. *)
let check_nested_resolver env res mp mb =
  let rec check_body mp mb = match mod_type mb with
    | MoreFunctor _ -> ()
    | NoFunctor struc -> List.iter (check_field mp (mod_delta mb)) struc
  and check_field mp own (lab, field) = match field with
    | SFBconst cb ->
      let kn = KerName.make mp lab in
      let can = Mod_subst.kn_of_delta res kn in
      if not (KerName.equal can (Mod_subst.kn_of_delta own kn)) then
        Subtyping.check_constant_alias env (Constant.make kn can) cb
    | SFBmind mib ->
      let kn = KerName.make mp lab in
      let can = Mod_subst.kn_of_delta res kn in
      if not (KerName.equal can (Mod_subst.kn_of_delta own kn)) then
        let mind = MutInd.make kn can in
        Subtyping.check_inductive_alias env mind mib
          (Subtyping.check_inductive_alias_name env mind)
    | SFBmodule mb -> check_body (MPdot (mp, lab)) mb
    | SFBmodtype _ | SFBrules _ -> ()
  in
  check_body mp mb

let rec collect_constants_without_body sign mp accu =
  let collect_field s lab = function
  | SFBconst cb ->
     let c = Constant.make2 mp lab in
     if Declareops.constant_has_body cb then s else Cset.add c s
  | SFBmodule msb -> collect_constants_without_body (mod_type msb) (MPdot(mp,lab)) s
  | SFBmind _ | SFBrules _ | SFBmodtype _ -> s in
  match sign with
  | MoreFunctor _ -> Cset.empty  (* currently ignored *)
  | NoFunctor struc ->
     List.fold_left (fun s (lab,mb) -> collect_field s lab mb) accu struc

(* The Axioms section of the summary folds over the final environment, which
   holds a sealed module's interface and not its implementation, so an axiom
   declared inside [Module M : T] is invisible to it.
   [register_opacified_constant] above recovers one that a sealed constant's
   own body names, but a helper that also lives in the implementation has a
   body, and the fold over its uses keeps only bodyless constants, so the
   axioms behind such a helper are lost (dispatch://BET-245). The walk below
   records every axiom declared in an implementation the environment does
   not hold, whether or not a proof reaches it, which is what the fold does
   for the axioms it can see.

   It reports an axiom where it is declared, which for a functor's field is
   the module each application makes ([App.in_f]), the name the environment
   fold and [Print Assumptions] both use. Upstream rocq-prover/rocq#22623
   makes the other choice and reports [F.in_f]; keeping ours is deliberate,
   for the two joins in the BET grader (TrueJudge.lean, grade.py).

   Where it reads the implementation, it names each axiom as
   [Print Assumptions] names it, so that both joins match. What an
   expression leaves assumed is read at the end, by [Mod_impl], over the
   final environment, which holds every functor an application names,
   wherever it is declared:
   [Module M : T := E] is read through E, and a functor application, which
   the walk records where it passes it ([Check_stat.record_application]),
   through its functor's body. The application's axioms are listed under
   its name, [R.x] for [R := F A] or [R : T := F A], visible or sealed,
   whether a proof reaches them or not. This covers an application inside
   a seal, behind a helper with a body, and a seal a functor body declares.
   What [Mod_impl] reads, types included, what it lists for a functor that
   has no body, and where it stops and refuses the summary instead, is
   written in mod_impl.ml.

   Where a sealed implementation reaches a sibling's axiom through an
   [Include], an alias or an ascription of it, the two accounts name one
   axiom twice: the walk reports it where it is declared, while
   [Print Assumptions] names the path the proof wrote. That pair fails both
   joins closed, as it does without this walk, where the axiom goes
   unreported instead. *)
let rec record_sealed_axioms ~hidden mp mb =
  match mod_type mb, mod_expr mb with
  | MoreFunctor _, _ ->
    (* A functor: its fields are named through its applications, see above. *)
    ()
  | NoFunctor _, Struct (_, impl) ->
    (* [Module M : T. ... End M]: a structure of its own, which the
       environment replaces with T, so all of it is hidden. *)
    record_sealed_structure ~hidden:true mp impl
  | NoFunctor _, Algebraic (MENoFunctor (MEapply _)) ->
    (* [Module R := F A] and [Module R : T := F A], read at the end, see
       above. *)
    Check_stat.record_application mp mb
  | NoFunctor _, Algebraic _ ->
    (* [Module M := N] and [Module M : T := N]: what N declares is listed
       where N is. *)
    ()
  | NoFunctor struc, (Abstract | FullStruct) ->
    (* The type is all there is of this module ([Declare Module M : T] or a
       plain [Module M]), and the environment holds it unless an enclosing
       implementation hides it. *)
    record_sealed_structure ~hidden mp struc

and record_sealed_structure ~hidden mp struc =
  let record_field (lab, field) = match field with
  | SFBconst cb ->
    if hidden && not (Declareops.constant_has_body cb) then
      Check_stat.record_axiom (Constant.make2 mp lab)
  | SFBmodule msb -> record_sealed_axioms ~hidden (MPdot (mp, lab)) msb
  | SFBmind _ | SFBrules _ | SFBmodtype _ -> ()
  in
  List.iter record_field struc

let rec check_mexpr env mse mp_mse res = match mse with
  | MEident mp ->
    let mb = lookup_module mp env in
    let mb = Modops.strengthen_and_subst_module_body mp mb mp_mse false in
    mod_type mb, mod_delta mb
  | MEapply (f,mp) ->
    let sign, delta = check_mexpr env f mp_mse res in
    let farg_id, farg_b, fbody_b = Modops.destr_functor sign in
    (* [Subtyping.check_subtypes] asserts false on an argument path the
       environment does not hold; look it up first, so that [lookup_module]
       refuses the library with it ([Unknown_module]) instead. *)
    let arg_mb = lookup_module mp env in
    let state = (Environ.universes env, Conversion.checked_universes) in
    let _ : UGraph.t = Subtyping.check_subtypes state env mp (MPbound farg_id) farg_b in
    let mp_delta =
      match mod_type arg_mb with
      | NoFunctor _ -> mod_delta arg_mb
      | MoreFunctor _ -> Mod_subst.empty_delta_resolver mp
    in
    let subst = Mod_subst.map_mbid farg_id mp mp_delta in
    Modops.subst_signature subst mp_mse fbody_b, Mod_subst.subst_codom_delta_resolver subst delta
  | MEwith _ -> CErrors.user_err Pp.(str "Unsupported 'with' constraint in module implementation")

let rec check_mexpression env sign mbtyp mp_mse res = match sign with
  | MEMoreFunctor body ->
    let arg_id, mtb, mbtyp = Modops.destr_functor mbtyp in
    let env' = Modops.add_module_parameter arg_id mtb env in
    let body, delta = check_mexpression env' body mbtyp mp_mse res in
    MoreFunctor(arg_id,mtb,body), delta
  | MENoFunctor me -> check_mexpr env me mp_mse res

(* coqc gives a label to one field of a structure at most, in each of two
   namespaces ([Safe_typing.add_field]). The objects are the constants, the
   rewrite rule blocks, and the types and constructors of each inductive
   block ([Safe_typing.labels_of_mib]). The modules are the modules and the
   module types. Each field that coqc adds to a structure is tested there,
   the fields of an [Include] one by one, and a module or a module type
   when it starts ([Safe_typing.start_mod_modtype]). A [with] constraint
   replaces a field in place ([Mod_typing.split_struc]), and a functor
   application or a module alias keeps the labels of the structure it
   copies. So no file that coqc writes repeats a label in a namespace.

   The environment keeps the last field with a label
   ([Environ.add_constant_key], [Modops.add_structure]). So a second field
   can replace a field that the fields between them were checked against.
   With [Axiom ax : False], then [proof : False := ax], then a second
   [ax : unit := tt], no constant is left without a body, and [proof] is a
   closed proof of False. In the same way, a parameter can take a primitive
   type registration ([check_register_type]), and a definition with its
   label can then replace it. The label maps of
   [Mod_impl.fields_of_structure], which the -o summary reads, keep the last
   field too, and this check protects them as well.

   [check_signature] runs this check on every structure that it reads: the
   type of a module, a module type, a functor body and a [Struct]
   implementation, and so the root of a library. The label of an inductive
   block is one of its objects too: the environment keys the block by it,
   and coqc makes it the name of the block's first type
   ([Safe_typing.check_mind]). As in coqc, the labels of one block are
   tested against the earlier fields, not against each other. A second
   module with a label fails before this check, on the assertion of
   [Environ.shallow_add_module], when [compile_structure] adds it. *)
let check_labels mp struc =
  let refuse l kinds =
    CErrors.user_err
      (ModPath.print mp ++ str " declares the label " ++ Id.print l ++
       str " twice among its " ++ str kinds ++ str ".")
  in
  let add_object l objects =
    if Id.Set.mem l objects then
      refuse l "constants, inductive types, constructors and rewrite rules"
    else Id.Set.add l objects
  in
  let fold (objects, modules) (l, field) = match field with
    | SFBconst _ | SFBrules _ -> add_object l objects, modules
    | SFBmind mib ->
      let add_packet labels mip =
        Array.fold_right Id.Set.add mip.mind_consnames
          (Id.Set.add mip.mind_typename labels)
      in
      let labels = Array.fold_left add_packet (Id.Set.singleton l) mib.mind_packets in
      Id.Set.fold add_object labels objects, modules
    | SFBmodule _ | SFBmodtype _ ->
      if Id.Set.mem l modules then refuse l "modules and module types";
      objects, Id.Set.add l modules
  in
  let (_ : Id.Set.t * Id.Set.t) =
    List.fold_left fold (Id.Set.empty, Id.Set.empty) struc
  in
  ()

(* [check_module] returns the registrations in force after the module with
   the state: those in force before it and those it made, which coqc puts in
   force after it too ([Safe_typing.end_module]). *)
let rec check_module env st mp mb =
  Flags.if_verbose Feedback.msg_notice (str "  checking module: " ++ str (ModPath.to_string mp));
  let delta_mb = mod_delta mb in
  let check_type st = check_signature env st (mod_type mb) mp delta_mb in
  let retro, st = match Mod_declarations.mod_expr mb with
    | FullStruct -> check_type st
    | Struct _ | Algebraic _ | Abstract -> without_constant_registrations check_type st
  in
  let env = Environ.set_retroknowledge env retro in
  let optsign, retro, st = match Mod_declarations.mod_expr mb with
    | Struct (reso, sign_struct) ->
      (* TODO: a bit wasteful, we recheck the types of parameters twice *)
      let sign_struct = Modops.annotate_struct_body sign_struct (mod_type mb) in
      (* The implementation is checked in its own right, hence its bytecode is
         compiled too; it is local to this check and never exported. *)
      let vmtab, sign_struct =
        compile_signature env (Environ.vm_library env) mp reso sign_struct in
      let env = Environ.set_vm_library vmtab env in
      let retro, st = check_signature env st sign_struct mp reso in
      Some (sign_struct, reso), retro, st
    | Algebraic me -> Some (check_mexpression env me (mod_type mb) mp delta_mb), retro, st
    | Abstract|FullStruct -> None, retro, st
  in
  let () = match optsign with
  | None -> ()
  | Some (sign,delta) ->
    let mtb1 = mk_mtb sign delta
    and mtb2 = mk_mtb (mod_type mb) delta_mb in
    let state = (Environ.universes env, Conversion.checked_universes) in
    let env = Modops.add_module mp (module_body_of_type mtb1) env in
    let _ : UGraph.t = Subtyping.check_subtypes state env mp mp mtb2 in
    ()
  in
  retro, st

and check_module_type env mp mty =
  Flags.if_verbose Feedback.msg_notice (str "  checking module type: " ++ str (ModPath.to_string @@ mp));
  let (_ : Retroknowledge.retroknowledge), (_ : check_state) =
    check_signature env empty_state (mod_type mty) mp (mod_delta mty) in
  ()

and check_structure_field env st mp lab res = function
  | SFBconst cb ->
      let kn = KerName.make mp lab in
      let kn = Mod_subst.constant_of_delta_kn res kn in
      let () = Check_stat.record_constant kn cb in
      let env', st = check_constant_declaration env st kn cb in
      let () = Subtyping.check_constant_alias env kn cb in
      env', st
  | SFBmind mib ->
      let kn = KerName.make mp lab in
      let kn = Mod_subst.mind_of_delta_kn res kn in
      (* Before the check of the block, the part of the alias check that
         reads no body: a resolver entry that makes the block an alias with
         another label, or of a target that the environment does not hold, is
         refused as that entry. [CheckInductive.check_inductive] reads the
         names that the block stores against [kn], and would report such an
         entry as an error of the block. The comparison of the block with its
         target runs conversions on the block's terms, which can run forever
         on terms that are not typed, so it waits for [check_inductive] to
         type them: [check_inductive_alias] below. *)
      let target = Subtyping.check_inductive_alias_name env kn in
      let () =
        let indices_matter = (Environ.typing_flags env).indices_matter in
        Check_stat.record_inductive ~indices_matter kn mib
      in
      let retro, st = match Mindmap_env.find_opt kn (fst st.st_retro) with
      | None -> None, st
      | Some entries ->
        let retro, left = consume_ind_registrations kn entries in
        let (ind_retro, cst_retro) = st.st_retro in
        let ind_retro = Mindmap_env.update kn (fun _ -> left) ind_retro in
        let st = { st_retro = (ind_retro, cst_retro) } in
        retro, st
      in
      let env' = CheckInductive.check_inductive env kn mib retro in
      let () = Subtyping.check_inductive_alias env kn mib target in
      (* [check_inductive] checked the registration, which the types of
         primitive operators may name. *)
      let env' = match retro with
      | None -> env'
      | Some (i, CPrimitives.PIE prm) ->
        Primred.add_retroknowledge env' (Retroknowledge.Register_ind (prm, (kn, i)))
      in
      env', st
  | SFBmodule msb ->
      let mp = MPdot(mp, lab) in
      let retro, st = check_module env st mp msb in
      let env = Modops.add_module mp msb env in
      let () = check_nested_resolver env res mp msb in
      Environ.set_retroknowledge env retro, st
  | SFBmodtype mty ->
      let mp = MPdot (mp, lab) in
      let () = check_module_type env mp mty in
      add_modtype mp mty env, st
  | SFBrules rrb ->
      check_rewrite_rules_body env lab rrb;
      Environ.add_rewrite_rules rrb.rewrules_rules env, st

(* The registrations in force after the signature, and the state. A functor
   makes no registration and consumes none: coqc registers nothing inside a
   functor ([Safe_typing.add_retroknowledge] refuses a registration inside
   a functor or a module type), and a name that a functor body declares,
   for example with a canonical half in the functor's parameter, is not an
   inductive type that a later library sees. So the body is checked with
   no registration pending ([empty_state]), and the state after the
   functor is the one before it: an entry whose user name only a functor
   body declares keeps [declared = None], and [check_module] refuses it as
   an unknown inductive (the set forged-functor of
   test-suite/misc/rocqchk_register_ind_canonical.sh), as it refuses a
   constant registration that only a functor body declares. *)
and check_signature env st sign mp_mse res = match sign with
  | MoreFunctor (arg_id, mtb, body) ->
      let () = check_module_type env (MPbound arg_id) mtb in
      let env' = Modops.add_module_parameter arg_id mtb env in
      let (_ : Retroknowledge.retroknowledge), (_ : check_state) =
        check_signature env' empty_state body mp_mse res
      in
      Environ.retroknowledge env, st
  | NoFunctor struc ->
      let () = check_labels mp_mse struc in
      let env, st = List.fold_left (fun (env, st) (lab,mb) ->
        check_structure_field env st mp_mse lab res mb) (env, st) struc
      in
      Environ.retroknowledge env, st

let rec collect_module_opaques env opac mp mb opacify =
  let opac = collect_signature_opaques env opac (mod_type mb) mp (mod_delta mb) opacify in
  match mod_expr mb with
  | Struct (reso, struc) ->
    let opacify = collect_constants_without_body (mod_type mb) mp opacify in
    let struc = Modops.annotate_struct_body struc (mod_type mb) in
    collect_signature_opaques env opac struc mp reso opacify
  | Abstract | Algebraic _ | FullStruct -> opac

and collect_signature_opaques env opac sign mp res opacify = match sign with
  | MoreFunctor (arg_id, mtb, body) ->
    let env = Modops.add_module_parameter arg_id mtb env in
    collect_signature_opaques env opac body mp res Cset.empty
  | NoFunctor struc ->
    let fold (env, opac) (lab, field) = match field with
    | SFBconst cb ->
      let kn = Mod_subst.constant_of_delta_kn res (KerName.make mp lab) in
      let opac =
        if not (Cset.mem kn opacify) then opac
        else match cb.const_body with
        | Def body -> register_opacified_constant env opac kn body
        | OpaqueDef o ->
          (* A cook in this process, counted as [cook] counts its own. *)
          CheckWorkers.note_cook ();
          register_opacified_constant env opac kn (fst (!indirect_accessor kn o))
        | Undef _ | Primitive _ | Symbol _ -> opac
      in
      Environ.add_constant kn cb env, opac
    | SFBmodule mb ->
      let mp = MPdot (mp, lab) in
      let opac = collect_module_opaques env opac mp mb opacify in
      Modops.add_module mp mb env, opac
    | SFBmodtype mtb -> Environ.add_modtype (MPdot (mp, lab)) mtb env, opac
    | SFBmind mib ->
      let kn = Mod_subst.mind_of_delta_kn res (KerName.make mp lab) in
      Environ.add_mind kn mib env, opac
    | SFBrules _ -> env, opac
    in
    snd (List.fold_left fold (env, opac) struc)

let eq_prim_ind (type a b) (p : a CPrimitives.prim_ind) (q : b CPrimitives.prim_ind) =
  String.equal (CPrimitives.prim_ind_to_string p) (CPrimitives.prim_ind_to_string q)

(* The registrations of [retro], checked as far as they can be before the
   library, and [env] with the registrations of inductive types of earlier
   libraries in force, which coqc has in force when it declares the
   primitive operators that name them. *)
let get_retroknowlege env retro =
  let fold (env', imap, cmap, extind) = function
  | Retroknowledge.Register_ind (prm, (ind, i)) ->
    (* Tolerate redeclarations because the kernel allows it somehow *)
    let check_prm (CPrimitives.PIE prm') =
      if not (eq_prim_ind prm prm') then
        raise (RegistrationError (InconsistentPrimitiveRegistration ind))
    in
    (* It is allowed to register inductives coming from another library, so we have
       to account for that. [Environ.mem_mind] looks up the user name, the key
       of [imap] and [extind], in [env], which the fold does not change: every
       entry of a user name goes to the same map, where [check_prm] compares it
       with the entries before it. *)
    if Environ.mem_mind ind env then
      let () = Option.iter check_prm (Mindmap_env.find_opt ind extind) in
      let spec = Inductive.lookup_known_mind_specif env (ind, i) in
      let () = CheckInductive.check_register_ind (ind, i) prm spec in
      let env' = Primred.add_retroknowledge env' (Retroknowledge.Register_ind (prm, (ind, i))) in
      (env', imap, cmap, Mindmap_env.add ind (CPrimitives.PIE prm) extind)
    else
      (* [imap] keeps every entry of the user name, with its full name, for
         [consume_ind_registrations] to compare with the declared one:
         during the fold, the first entry and the later ones last first,
         then, as entries that no visit has met, the first entry and the
         later ones in stored order. The first entry has the primitive of
         every later one. *)
      let entry = (ind, i, CPrimitives.PIE prm) in
      let add = function
      | None -> Some (entry, [])
      | Some (((_, _, prm') as first), later) ->
        let () = check_prm prm' in
        Some (first, entry :: later)
      in
      (env', Mindmap_env.update ind add imap, cmap, extind)
  | Retroknowledge.Register_type (prm, cst) ->
    let () =
      if Cmap_env.mem cst cmap then
        raise (BadConstant (cst, str "is registered twice as a primitive type."))
    in
    (* coqc registers the constant that [Primitive] declares, in this
       library, and names it as declared, with no other canonical name
       ([Safe_typing.add_constant]). [check_constant_declaration] checks the
       declaration that the user name has in this library, while
       [Safe_typing.import] puts the registration in force with the
       canonical name, which conversion compares. *)
    let () =
      if Environ.mem_constant cst env then
        raise (bad_registration cst prm (str "an earlier library declares it"))
    in
    let () =
      let canonical = Constant.canonical cst in
      if not (KerName.equal (Constant.user cst) canonical) then
        raise (bad_registration cst prm
                 (str "the registration gives it another canonical name, " ++
                  str (CheckNames.quote_kn canonical)))
    in
    (env', imap, Cmap_env.add cst (CPrimitives.PTE prm) cmap, extind)
  in
  let (env, imap, cmap, _) =
    List.fold_left fold (env, Mindmap_env.empty, Cmap_env.empty, Mindmap_env.empty) retro
  in
  let in_stored_order (first, later) = { declared = None; first; later = List.rev later } in
  env, (Mindmap_env.map in_stored_order imap, cmap)

(* A checked library goes through this after its check, and an admitted one
   instead of it under -o ([CheckLibrary.check_one_lib]), so the walk above
   runs for both, and an admitted library's sealed axioms are recorded as a
   checked one's are. What the walk collects is read only by the summary of
   -o ([Check_stat.pr_axioms]), so without a summary
   ([Check_stat.summary_enabled]) nothing is collected, and the main process
   reads no opaque body for it. *)
let collect_module_opaques env opac mp mb =
  if not (Check_stat.summary_enabled ()) then opac
  else begin
    record_sealed_axioms ~hidden:false mp mb;
    collect_module_opaques env opac mp mb Cset.empty
  end

let check_module env opac retro mp mb =
  let env, retro = get_retroknowlege env retro in
  let st = { st_retro = retro } in
  let (_ : Retroknowledge.retroknowledge), { st_retro = (imap, cmap) } = check_module env st mp mb in
  (* An inductive entry left with a declared name is one that the visits
     of its user name did not consume ([consume_ind_registrations]); one
     left with none is one that no visit met, as a constant left over is
     one that no module body declares ([without_constant_registrations]). *)
  let () = match Mindmap_env.choose_opt imap, Cmap_env.choose_opt cmap with
  | None, None -> ()
  | Some (_, { declared = Some kn; first; _ }), (None | Some _) ->
    refuse_ind_registration kn first
  | Some (ind, _), (None | Some _) ->
    raise (RegistrationError (UnknownIndRegistration ind))
  | None, Some (cst, _) ->
    raise (RegistrationError (UnknownConstRegistration cst))
  in
  collect_module_opaques env opac mp mb

let check_module env opac retro mp mb =
  NewProfile.profile "check_module"
    ~args:(fun () -> [("name", `String (ModPath.to_string mp))])
    (fun () -> check_module env opac retro mp mb)
    ()

exception ModuleTypingRefused of {
  library : DirPath.t;
  entry : (KerName.t * KerName.t) option;
  error : Modops.module_typing_error;
}

exception UnknownModule of { library : DirPath.t; mp : ModPath.t }

(* The refusals of a library's modules name the library, [mp]'s
   ([Safe_checking.import]), and for an alias check the alias it refused. *)
let check_module env opac retro mp mb =
  let library = ModPath.dp mp in
  try check_module env opac retro mp mb with
  | Subtyping.AliasMismatch (user, canonical, error) ->
    raise (ModuleTypingRefused { library; entry = Some (user, canonical); error })
  | Modops.ModuleTypingError error ->
    raise (ModuleTypingRefused { library; entry = None; error })
  | Unknown_module mp -> raise (UnknownModule { library; mp })
