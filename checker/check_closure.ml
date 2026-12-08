(************************************************************************)
(*         *      The Rocq Prover / The Rocq Development Team           *)
(*  v      *         Copyright INRIA, CNRS and contributors             *)
(* <O___,, * (see version control and CREDITS file for authors & dates) *)
(*   \VV/  **************************************************************)
(*    //   *    This file is distributed under the terms of the         *)
(*         *     GNU Lesser General Public License Version 2.1          *)
(*         *     (see LICENSE file for the text of the license)         *)
(************************************************************************)

(** The statement report of [rocqchk -statement-report FILE]: for each
    request, whether a constant has the type of another one, and the axioms
    and relaxed typing flags the first one rests on.

    The closure follows what [Print Assumptions] walks (vernac/assumptions.ml,
    which the checker cannot link): the body and the type of a constant, the
    parameters, arities and constructor types of an inductive block, and, for
    a constant that a module signature leaves without a body, the body that the
    module's implementation gives it. The implementation is read from the
    environment, which keeps the implementation of every module it holds, so
    an object that only the implementation declares is found too, whether its
    library was checked, loaded with -norec, or admitted. For each inductive
    whose user name lies outside the libraries the answer cannot write, the
    closure also walks its arity as the user wrote it ([mind_user_arity]),
    which the kernel types and converts; [Print Assumptions] walks only its
    reduced form ([mind_arity_ctxt]). Beyond what [Print Assumptions] walks,
    the closure also walks the implementations of the sealed modules that the
    objects it reaches lie in, or that a head on their paths is or lies in
    (Sealed implementations, below); and, for each object it reaches outside
    the libraries the answer cannot write, the object's declaration in the
    type of each module its user name lies in, with that declaration's typing
    flags, but in a module written [Module X. ... End X.] or
    [Declare Module X : T.], whose type is all there is of it
    ([type_structures]). Outside those libraries, the closure also walks the
    object's implementation declarations, in the implementation view, with
    their typing flags ([other_declarations]): the one on its user name,
    where a constant with a body or an inductive is selected from the
    environment, and, where its canonical name differs (as for a copy made by
    [Include]), the one on its canonical name, whichever declaration is
    selected. Outside those libraries, the closure also walks the object's
    declaration at each module that the reading of its implementation passes
    through (each alias step and each application step, with the step's
    parameters bound to its arguments), in the implementation view, with typing
    flags ([step_layers]): in the type of the step's implementation, in the type
    of a parameter that the step is reached through, in the type that each
    module on the step's path gives it, but a module written
    [Module X. ... End X.] or [Declare Module X : T.], and at the steps of each
    parent's reading; it seals nothing and adds no reading. Outside those
    libraries, it also follows the object to each canonical name that an
    implementation's resolver gives its user or canonical name where the
    environment does not: an [Include] inside the body of a functor applied
    through a functor parameter leaves the applied module's own name in the
    environment, and the application's implementation resolver names the
    included object ([delta_targets]). At a seal, and at the check of a
    functor's argument against its parameter's type, the kernel checked the
    implementation's declaration of each object against the type's, so a
    conversion there can rest on what only one of the two names. The sealed
    modules of a library the answer cannot write are not walked whole: in them
    the closure follows only the terms it reaches, as [Print Assumptions] does,
    unless the answer writes an alias, an Include or a functor application of
    one of them or of a module that lies in one ([seals]). *)

open Util
open Names
open Declarations
open Mod_declarations

(** {6 Requests} *)

type request = {
  req_name : string;
  req_model : string;
  req_trusted : string option;
}

let usage_error file lineno =
  CErrors.user_err
    Pp.(str "-statement-report: line " ++ int lineno ++ str " of " ++ str file ++
        str " is not `<name> <model-constant> [<trusted-constant>|-]`.")

(* Tokens are separated by single spaces: two spaces in a row make an empty
   token, which is refused, so no token can contain a space. *)
let parse_line file lineno line =
  let tokens = String.split_on_char ' ' line in
  if List.exists (fun t -> String.equal t "") tokens then usage_error file lineno;
  match tokens with
  | [name; model] | [name; model; "-"] ->
    { req_name = name; req_model = model; req_trusted = None }
  | [name; model; trusted] ->
    { req_name = name; req_model = model; req_trusted = Some trusted }
  | _ -> usage_error file lineno

let read_requests file =
  let ch =
    try open_in file
    with Sys_error msg ->
      CErrors.user_err Pp.(str "-statement-report: cannot read " ++ str file ++ str ": " ++ str msg)
  in
  let rec loop lineno acc =
    match input_line ch with
    | exception End_of_file -> List.rev acc
    | line ->
      if String.exists (fun c -> c = '\t' || c = '\r') line then usage_error file lineno;
      if String.equal line "" || line.[0] = '#' then loop (lineno + 1) acc
      else loop (lineno + 1) (parse_line file lineno line :: acc)
  in
  Fun.protect ~finally:(fun () -> close_in_noerr ch) (fun () -> loop 1 [])

(** {6 Implementations hidden by module signatures}

    The report resolves a term in the declaration view that typed it. A public
    declaration uses its environment view; a bodyless public declaration falls
    back to its implementation and then follows that implementation's fields.
    This prevents an independent signature proof from replacing a proof
    witness that depends on a relaxed kernel check. A term is not the only
    way in: every declaration of the implementation of a sealed module that
    the walk reaches is walked too ([seal_of_path], [closure]). *)

type view = Public | Implementation

let same_view v1 v2 = match v1, v2 with
  | Public, Public | Implementation, Implementation -> true
  | Public, Implementation | Implementation, Public -> false

type vref = view * GlobRef.t

type field_index = {
  structure : structure_body;
  (* every field, in the order of the implementation *)
  delta : Mod_subst.delta_resolver;
  (* the canonical names of the fields: a field of an alias [Module N := P]
     or one that [Include P] adds has the canonical name of [P]'s field *)
  constants : constant_body Id.Map.t;
  minds : mutual_inductive_body Id.Map.t;
  modules : module_body Id.Map.t;
}

let index_fields delta fields =
  let add_mind label mib index =
    let minds = Id.Map.add label mib index.minds in
    let minds = Array.fold_left (fun minds mip ->
        Id.Map.add mip.mind_typename mib minds) minds mib.mind_packets in
    { index with minds }
  in
  List.fold_left (fun index (label, field) -> match field with
      | SFBconst cb -> { index with constants = Id.Map.add label cb index.constants }
      | SFBmind mib -> add_mind label mib index
      | SFBmodule mb -> { index with modules = Id.Map.add label mb index.modules }
      | SFBmodtype _ | SFBrules _ -> index)
    { structure = fields; delta; constants = Id.Map.empty; minds = Id.Map.empty;
      modules = Id.Map.empty }
    fields

(* The most readings that one reading of a module's implementation, or of a
   head, nests: aliases and applications read one inside another. A library
   written by other means than the kernel can hold a cycle, or a reading that
   grows at each step, and the bound ends both; a chain that the kernel writes
   deeper than the bound is unread too, and fails closed. [step_layers] takes
   the layers of a module from those of its parents and of its steps' parents,
   nested at most this deep. *)
let max_reading_depth = 1024

(* The most modules that the walk of one sealed implementation
   ([implementation_members]), or the check of what a module's type hides
   ([hides]), reads, nested or side by side ([walk_one]). A library written by
   other means than the kernel can make each module it reads hold more modules
   to read, and the bound ends that; past it, the walk or the check fails
   closed. It also bounds the layers that [step_layers] gives one module. *)
let max_walked_modules = 1 lsl 16

(* A reading or a walk that cannot end. Each place that raises it:
   [fields_of_mp], for a module it is reading, or one whose reading failed
   before; [guarded], past [max_reading_depth] nested readings; [annotate], for
   an expression with more parameters than its type; [seal_of_path], for a seal
   that needs itself; [head_seals], for a head whose seal is unread;
   [step_layers], past [max_walked_modules] layers for one module or
   [max_reading_depth] nested modules, or for a module whose layers failed
   before; and [implementation_members], past [max_walked_modules] modules or
   [max_reading_depth] nested ones ([walk_one]). It fails the whole reading or
   walk it is part of, with no fallback to a signature on the way, so that
   nothing read below it is kept. The outermost module whose reading failed
   stays unread for the run ([fields_of_mp]); a module whose head reading failed
   is taken as sealed and unread, also when its own implementation can be read
   ([seal_of_path]); an object whose seals walk a sealed implementation whose
   walk failed is an axiom ([closure]); and so is an object whose step layers
   cannot be computed ([other_declarations]). *)
exception Unreadable

let find_module fields label = Id.Map.find_opt label fields.modules
let find_constant fields label = Id.Map.find_opt label fields.constants
let find_mind fields label = Id.Map.find_opt label fields.minds

(* A module path as its modules' parents' implementations hold them
   ([seal_of_path]): [sealed], whether a module on it is sealed; [walks],
   the sealed modules whose implementations the closure walks for it; and
   [unread], whether a module on it, from the outermost sealed one inward,
   has an implementation that [fields_of_mp] cannot read. The walks are
   sets, so a chain of modules whose seals each hold the one before shares
   them. *)
type seal = { sealed : bool; walks : ModPath.Set.t; unread : bool }

(* A module that the reading of an implementation passes through after the
   module itself ([fields_of_expr]): an alias step, or an application step with
   its arguments as read where the application is written; and, for a step
   reached through a functor parameter, that parameter's declared type descended
   to the step, with the substitution in force there, which binds the parameter
   to its argument. *)
type step =
  ModPath.t * ModPath.t list
  * (module_signature * Mod_subst.substitution) option

(* How the implementation of a module path was read ([fields_of_mp]): its fields
   and the steps of its reading, in order; [Failed], a reading that cannot end
   ([Unreadable]), after which the module stays unread for the run, so that
   every node and seal under it agrees; or [Absent], a reading that finds no
   implementation to read ([Not_found]), after which the environment holds what
   there is of the module. A reading that ends, with fields or with nothing, is
   kept for the run wherever it happens; of a reading that fails, only the
   outermost module is kept as [Failed], and a module inside it keeps no entry
   and is read again by a later reading. *)
type reading = Read of field_index * step list | Failed | Absent

(* Key node caches, reference sets and seen sets on both the user name and
   the canonical name: [seals], [other_declarations] and [delta_targets] read
   both, so two references with the same user name and different canonical
   names (as when a sealed module that [Include]s another is reached first
   through its public signature and then through its implementation) must not
   collide. Reported [axioms] stay keyed by [GlobRef.Set_env] (user name). *)
module RefOrd = struct
  type t = GlobRef.t
  let compare x y =
    let c = GlobRef.UserOrd.compare x y in
    if Int.equal c 0 then GlobRef.CanOrd.compare x y else c
end
module RefMap = Stdlib.Map.Make (RefOrd)
module RefSet = Stdlib.Set.Make (RefOrd)

(* A structure that gives declarations of a module, indexed, with the
   substitutions, in order, that move those declarations to that module. *)
type layer = {
  struc : structure_body;
  index : field_index Lazy.t;
  substs : Mod_subst.substitution list;
}

type state = {
  env : Environ.env;
  access : Constant.t -> Opaqueproof.opaque -> Opaqueproof.opaque_proofterm;
  (* the body of an opaque constant, given the constant and its handle *)
  library : DirPath.t -> bool;
  (* whether a library is one the answer cannot write, by where its file came
     from: its sealed modules are never walked whole *)
  mutable fields : reading ModPath.Map.t;
  (* how the implementation of each module looked up so far was read *)
  mutable public_nodes : node RefMap.t;
  mutable implementation_nodes : node RefMap.t;
  (* each object reached so far, keyed by its constant or by the first
     inductive of its block, in the declaration view that typed its use *)
  mutable seals : seal ModPath.Map.t;
  (* the seal of each module path looked up so far *)
  mutable sealing : ModPath.Set.t;
  (* the module paths whose seals are being computed *)
  mutable reading : ModPath.Set.t;
  (* the module paths whose implementations are being read ([fields_of_mp]) *)
  reader_depth : int ref;
  head_depth : int ref;
  (* how many readings nest now, of implementations and of heads
     ([guarded]) *)
  mutable sealed_members : vref list option ModPath.Map.t;
  (* the declarations of the implementation of each sealed module walked so
     far, or [None] for one whose walk cannot end *)
  mutable type_structures : field_index list ModPath.Map.t;
  (* the structures of each module path looked up so far in the types of the
     modules it lies in ([type_structures]) *)
  mutable step_layers : layer list option ModPath.Map.t;
  (* the layers that the steps of each module path's reading, and of its
     parents' readings, give it ([step_layers]), or [None] for one whose
     layers cannot be computed *)
  mutable gen : int;
  keys : Constr.t array;
  gens : int array;
  (* the cache of [seen] *)
}

and node = {
  refs : vref list;
  (* the objects that the node's declarations mention, each with the view it
     was walked in: the selected one and the others ([other_declarations],
     including the declarations at the steps of its reading),
     plus any canonical targets of [delta_targets] *)
  axiom : bool;
  (* reported as an axiom: a constant without a body, an opaque constant whose
     body cannot be read, an object whose step layers cannot be computed
     ([step_layers]), or an object neither the environment nor an
     implementation resolves *)
  flags : (string * GlobRef.t) list;
  (* the relaxed typing conditions the selected object relies on,
     (kind, object); an inductive block's object is its first inductive *)
}


(* A functor's parameter [mbid] bound to the argument [mpa] in its position,
   replacing any binding of it in [subs]: a functor entered again in the body
   of one of its own entries binds the same parameters, and the newest
   entry's binding is the one the kernel uses. [Mod_subst.join] would compose
   instead, and once a composition passes [max_composition_leaves]
   (kernel/mod_subst.ml) its flattening keeps the older binding of a
   parameter bound twice. The binding carries the argument's resolver, as
   kernel/mod_typing.ml's [translate_apply] does through [discr_resolver]
   (its inlining aside), so that a field of the argument keeps its
   canonical name, an [Include]'s source for one. *)
let bind_parameter st mbid mpa subs =
  let reso = match Environ.lookup_module mpa st.env with
    | mb -> mod_global_delta mb
    | exception Not_found -> None
  in
  Mod_subst.add_mbid mbid mpa (Option.default (Mod_subst.empty_delta_resolver mpa) reso) subs

(* The fields of a functor applied to [args], each argument already read at
   its application site ([fields_of_expr]), so that it names no parameter,
   and bound to the parameter in its position ([bind_parameter]), whose
   declared type [params] records. *)
let rec fields_of_functor st f subs params mp0 args = function
  | NoFunctor a -> f subs params mp0 args a
  | MoreFunctor (mbid, mtb, e) ->
    match args with
    | [] -> raise Not_found (* an unapplied functor has no fields *)
    | mpa :: args ->
      let subs = bind_parameter st mbid mpa subs in
      let params = MBId.Map.add mbid (mod_type mtb) params in
      fields_of_functor st f subs params mp0 args e

(* Like [Modops.annotate_module_expression], which asserts that a module's
   expression has no more parameters than its type, but [Unreadable] where
   a library written by other means than the kernel breaks that. *)
let rec annotate me mty = match me, mty with
  | MENoFunctor me, (NoFunctor _ | MoreFunctor _) -> NoFunctor me
  | MEMoreFunctor me, MoreFunctor (mbid, arg, mty) -> MoreFunctor (mbid, arg, annotate me mty)
  | MEMoreFunctor _, NoFunctor _ -> raise Unreadable

(* A reading, [f ()], one deeper in [depth], within [max_reading_depth]. *)
let guarded depth f =
  if !depth >= max_reading_depth then raise Unreadable;
  incr depth;
  Fun.protect f ~finally:(fun () -> decr depth)

(* One more module of a walk, [depth] deep, taken from [budget]: [false]
   past [max_walked_modules] modules or [max_reading_depth] deep. *)
let walk_one budget depth =
  depth < max_reading_depth && !budget > 0 && (decr budget; true)

let rec library_of = function
  | MPfile dp -> Some dp
  | MPdot (mp, _) -> library_of mp
  | MPbound _ -> None

(* Whether [mp] lies in a library the answer cannot write. *)
let in_library st mp = Option.cata st.library false (library_of mp)

(* The type that [sign] gives the module at [labels] below it, if it gives
   one: none lies under a functor. [descend_in struc m labels] descends from
   the module [m] that the structure [struc] declares. *)
let rec descend sign = function
  | [] -> Some sign
  | m :: rest ->
    match sign with
    | MoreFunctor _ -> None
    | NoFunctor struc -> descend_in struc m rest

and descend_in struc m labels =
  List.find_map (fun (l, field) -> match field with
      | SFBmodule mb when Id.equal l m -> descend (mod_type mb) labels
      | SFBmodule _ | SFBconst _ | SFBmind _ | SFBmodtype _
      | SFBrules _ -> None)
    struc

(* The declared type, in [params], of the functor parameter that [mp] is or
   lies in, descended to [mp] ([fields_of_functor]). *)
let param_sign params mp =
  let rec go labels = function
    | MPbound mbid ->
      (match MBId.Map.find_opt mbid params with
       | Some sign -> descend sign labels
       | None -> None)
    | MPdot (mp, l) -> go (l :: labels) mp
    | MPfile _ -> None
  in
  go [] mp

(* As in vernac/assumptions.ml (#22533): a module whose parent's
   implementation cannot be read is taken from the environment, which holds
   its signature. *)
let rec lookup_module_in_impl st mp = match mp with
  | MPfile _ | MPbound _ -> Environ.lookup_module mp st.env
  | MPdot (mp', lab) ->
    match fields_of_mp st mp' with
    | fields ->
      (match find_module fields lab with
       | Some mb -> mb
       | None -> Environ.lookup_module mp st.env)
    | exception Not_found -> Environ.lookup_module mp st.env

and fields_of_mp st mp =
  let read () = match ModPath.Map.find_opt mp st.fields with
    | Some (Read (fields, _)) -> fields
    | Some Failed -> raise Unreadable
    | Some Absent -> raise Not_found
    | None when ModPath.Set.mem mp st.reading -> raise Unreadable
    | None ->
      st.reading <- ModPath.Set.add mp st.reading;
      let done_reading () = st.reading <- ModPath.Set.remove mp st.reading in
      match Fun.protect ~finally:done_reading (fun () -> read_fields st mp) with
      | fields, steps ->
        st.fields <- ModPath.Map.add mp (Read (fields, steps)) st.fields;
        fields
      | exception Not_found ->
        st.fields <- ModPath.Map.add mp Absent st.fields;
        raise Not_found
  in
  match read () with
  | fields -> fields
  | exception Unreadable when ModPath.Set.is_empty st.reading ->
    st.fields <- ModPath.Map.add mp Failed st.fields;
    raise Not_found

and read_fields st mp =
  let mb = lookup_module_in_impl st mp in
  let struc, inner_mp, subs, reso, steps =
    fields_of_mb st Mod_subst.empty_subst MBId.Map.empty mp mb []
  in
  (* A structure of [mp]'s own is read as it is. An expression that leads to
     another module reads that module's signature, strengthened to [mp]. One
     that applies a functor whose body is a structure reads that structure,
     with its resolver and each submodule's moved from the functor's path to
     [mp] and its parameters bound to their arguments, as kernel/modops.ml's
     [include_applied_structure] moves an applied structure, which it does not
     strengthen either. A module of a library the answer cannot write that
     applies a functor whose body is a structure is not read: a term that
     names one of its fields reaches the field as the environment declares
     it, or as an axiom where the environment holds none. *)
  let delta, fields =
    if ModPath.equal inner_mp mp then reso, struc
    else
      let source = lookup_module_in_impl st inner_mp in
      match mod_type source with
      | NoFunctor _ ->
        let alias = Modops.strengthen_and_subst_module_body inner_mp source mp false in
        (match mod_type alias with
         | NoFunctor struc -> mod_delta alias, struc
         | MoreFunctor _ -> raise Not_found)
      | MoreFunctor _ when in_library st mp -> raise Not_found
      | MoreFunctor _ ->
        let delta =
          Mod_subst.subst_dom_codom_delta_resolver
            (Mod_subst.add_mp inner_mp mp (Mod_subst.empty_delta_resolver mp) subs) reso
        in
        let subs = Mod_subst.add_mp inner_mp mp delta subs in
        delta, Mod_declarations.subst_structure Mod_declarations.subst_dom_codom subs inner_mp struc
  in
  index_fields delta fields, steps

(* The structure that the implementation of [mp] applied to [args] leads to,
   the module path it lies at, the substitution of the parameters bound on the
   way, the structure's own resolver, and the steps passed through on the way,
   with [params] the declared types of the parameters bound so far: a [Struct]
   keeps its implementation's resolver apart, since its [mod_delta] is its
   signature's; [FullStruct] and [Abstract] have one resolver. *)
and fields_of_mb st subs params mp mb args = match mod_expr mb with
  | Algebraic me ->
    fields_of_functor st (fields_of_expr st) subs params mp args
      (annotate me (mod_type mb))
  | Struct (reso, struc) ->
    fields_of_signature st reso subs params mp args
      (Modops.annotate_struct_body struc (mod_type mb))
  | Abstract | FullStruct ->
    fields_of_signature st (mod_delta mb) subs params mp args (mod_type mb)

and fields_of_signature st reso subs params mp args sign =
  fields_of_functor st (fun subs _ mp0 args struc ->
      if not (List.is_empty args) then raise Not_found;
      (struc, mp0, subs, reso, []))
    subs params mp args sign

and fields_of_expr st subs params mp0 args = function
  | MEident mp ->
    (* A step reached through a parameter keeps the parameter's declared type:
       the kernel checked the argument against it, except when a sealed type of
       the functor gives the parameter another type, or when the argument
       reached the parameter through an outer functor's parameter (the kernel
       then checked that outer parameter against this type, and the argument
       against the outer parameter's type). *)
    let param = Option.map (fun sign -> sign, subs) (param_sign params mp) in
    let mp = Mod_subst.subst_mp subs mp in
    let struc, inner_mp, subs, reso, steps =
      guarded st.reader_depth (fun () ->
          fields_of_mb st subs params mp (lookup_module_in_impl st mp) args)
    in
    (struc, inner_mp, subs, reso, (mp, args, param) :: steps)
  | MEapply (me, mp) ->
    (* The argument names a module where the application is written: read it
       through the parameters bound there, before the functor binds its own. *)
    fields_of_expr st subs params mp0 (Mod_subst.subst_mp subs mp :: args) me
  | MEwith _ -> raise Not_found (* no 'with' in an implementation *)

let in_impl st get kn =
  let mp, lab = KerName.repr kn in
  match fields_of_mp st mp with
  | fields -> get fields lab
  | exception Not_found -> None

(* A public term uses its final-environment declaration. When that declaration
   has no body, its proof witness is the implementation. A term already
   reached from an implementation keeps that implementation view. The user
   name, not its canonical target, selects a transparent Include alias. *)
let lookup_constant st view kn =
  let impl () = in_impl st find_constant (Constant.user kn) in
  match view with
  | Public ->
    if Environ.mem_constant kn st.env then
      let cb = Environ.lookup_constant kn st.env in
      if Declareops.constant_has_body cb then Some (Public, cb)
      else match impl () with
        | Some cb -> Some (Implementation, cb)
        | None -> Some (Public, cb)
    else Option.map (fun cb -> (Implementation, cb)) (impl ())
  | Implementation ->
    match impl () with
    | Some cb -> Some (Implementation, cb)
    | None ->
      if Environ.mem_constant kn st.env then Some (Public, Environ.lookup_constant kn st.env)
      else None

let lookup_mind st view mind =
  let impl () = in_impl st find_mind (MutInd.user mind) in
  match view with
  | Public ->
    if Environ.mem_mind mind st.env then Some (Public, Environ.lookup_mind mind st.env)
    else Option.map (fun mib -> (Implementation, mib)) (impl ())
  | Implementation ->
    match impl () with
    | Some mib -> Some (Implementation, mib)
    | None ->
      if Environ.mem_mind mind st.env then Some (Public, Environ.lookup_mind mind st.env)
      else None

(** {6 The objects a declaration mentions} *)

(* A term is a graph with shared nodes: [seen] skips a node already walked in
   the same declaration, as vernac/assumptions.ml does, with a cache of the
   same size. The cache is lossy and direct-mapped: a miss only walks the node
   again. *)
let cache_size = 1 lsl 18

let fresh_gen st = st.gen <- st.gen + 1; st.gen

let seen st gen c =
  let i = Constr.hash_bounded c land (cache_size - 1) in
  if Int.equal st.gens.(i) gen && st.keys.(i) == c then true
  else begin
    st.gens.(i) <- gen;
    st.keys.(i) <- c;
    false
  end

let empty_refs = RefSet.empty, RefSet.empty

let add_ref view obj (public, implementation) = match view with
  | Public -> RefSet.add obj public, implementation
  | Implementation -> public, RefSet.add obj implementation

let add_mind view mind refs = add_ref view (GlobRef.IndRef (mind, 0)) refs

(* The primitive type a literal has, which the kernel looks up to type it. *)
let add_prim view prim refs = match prim with
  | Some c -> add_ref view (GlobRef.ConstRef c) refs
  | None -> refs

let refs_to_list (public, implementation) =
  List.map (fun obj -> Public, obj) (RefSet.elements public)
  @ List.map (fun obj -> Implementation, obj) (RefSet.elements implementation)

(* The walk keeps its own list of terms to visit, so its depth does not depend
   on the depth of the terms. A term retains the declaration view that typed
   it. The inductive of a [match] and of a projection, and the primitive type
   of a literal or an array, are objects the term relies on even though no
   subterm names them. *)
let rec walk st gen refs = function
  | [] -> refs
  | (view, c) :: todo ->
    let open Constr in
    let retro = Environ.retroknowledge st.env in
    match kind c with
    | Rel _ | Var _ | Sort _ | Meta _ | Evar _ -> walk st gen refs todo
    | Int _ -> walk st gen (add_prim view retro.Retroknowledge.retro_int63 refs) todo
    | Float _ -> walk st gen (add_prim view retro.Retroknowledge.retro_float64 refs) todo
    | String _ -> walk st gen (add_prim view retro.Retroknowledge.retro_string refs) todo
    | Const (kn, _) -> walk st gen (add_ref view (GlobRef.ConstRef kn) refs) todo
    | Ind ((mind, _), _) | Construct (((mind, _), _), _) ->
      walk st gen (add_mind view mind refs) todo
    | Cast _ | Prod _ | Lambda _ | LetIn _ | App _ | Proj _ | Case _ | Fix _ | CoFix _ | Array _ ->
      if seen st gen c then walk st gen refs todo
      else
        let refs = match kind c with
          | Case (ci, _, _, _, _, _, _) -> add_mind view (fst ci.ci_ind) refs
          | Proj (p, _, _) -> add_mind view (Projection.mind p) refs
          | Array _ -> add_prim view retro.Retroknowledge.retro_array refs
          | _ -> refs
        in
        walk st gen refs (fold (fun todo c -> (view, c) :: todo) todo c)

let push_context view ctx todo =
  List.fold_left (fun todo d ->
      Context.Rel.Declaration.fold_constr (fun c todo -> (view, c) :: todo) d todo)
    todo ctx

let typing_flags obj (tf : typing_flags) acc =
  let add ok kind acc = if ok then acc else (kind, obj) :: acc in
  acc
  |> add tf.check_universes "type-in-type"
  |> add tf.check_guarded "unsafe-fixpoint"
  |> add tf.check_eliminations "unchecked-eliminations"

(* The same test as vernac/assumptions.ml's [uses_uip]. *)
let uses_uip mib =
  Array.exists (fun mip ->
      Option.is_empty mip.mind_squashed
      && (match mip.mind_relevance with Sorts.Irrelevant -> true | _ -> false)
      && Int.equal (Array.length mip.mind_nf_lc) 1
      && Int.equal (List.length (fst mip.mind_nf_lc.(0))) (List.length mib.mind_params_ctxt))
    mib.mind_packets

(* The flags an inductive block's declaration gives it, added to [acc]. *)
let mind_flags obj mib acc =
  let tf = mib.mind_typing_flags in
  let add cond kind flags = if cond then (kind, obj) :: flags else flags in
  typing_flags obj tf acc
  |> add (not tf.check_positive) "assumed-positive"
  |> add (uses_uip mib) "uip"
  |> add (not tf.indices_matter
          && Array.exists (fun mip -> mip.mind_relies_on_indices_not_mattering)
            mib.mind_packets)
    "indices-not-mattering"

let unresolved = { refs = []; axiom = true; flags = [] }

(* Test-only seam, beside [test_fault] below: a test sets this to make the
   opaque accessor fail for one constant, so the unreadable-body warning has a
   test without a damaged .vo. The real failure it stands for — a proof stored
   nowhere — is not reachable from this test suite's own objects. A loader
   refusal ([MarshalScan.Load_refused]) is not one it stands for: that ends
   the run (see [constant_node]). *)
let test_unreadable_opaque kn =
  match Sys.getenv_opt "COQ_TEST_SUITE_STATEMENT_REPORT_UNREADABLE" with
  | Some c when String.equal c (Constant.to_string kn) ->
    CErrors.user_err Pp.(str "test unreadable opaque body")
  | None | Some _ -> ()

(* The index of the structure that [sign] gives [mp]; none for a functor: no
   object lies under one. *)
let index_of_sign mp = function
  | NoFunctor struc ->
    Some (index_fields (Mod_subst.empty_delta_resolver mp) struc)
  | MoreFunctor _ -> None

(* The type of the module [mb] where its implementation is apart from it
   ([Struct] or [Algebraic]); [Module X. ... End X.] ([FullStruct]) and
   [Declare Module X : T.] ([Abstract]) have only their type. *)
let type_apart mb = match mod_expr mb with
  | Struct _ | Algebraic _ -> Some (mod_type mb)
  | Abstract | FullStruct -> None

(* For each module [p] on the path [mp], [mp] included, the type that
   [sign_of p] gives the module at [labels] below [mp], added to [acc] from
   [mp] outward, so that the outermost module's comes first. *)
let rec climb sign_of labels acc = function
  | MPfile _ | MPbound _ -> acc
  | MPdot (parent, m) as p ->
    let acc = match sign_of p with
      | Some sign ->
        (match descend sign labels with
         | Some sign -> sign :: acc
         | None -> acc)
      | None -> acc
    in
    climb sign_of (m :: labels) acc parent

(* The structures that the types of the modules [mp] lies in, and [mp]'s own,
   give [mp], outside the libraries the answer cannot write: for each module on
   the path, as its parent's implementation holds it ([lookup_module_in_impl]),
   whose implementation is apart from its type ([type_apart]), the structure of
   [mp] inside that type ([climb]), the outermost module's first. At a seal, and
   at an application whose type is a functor parameter's, the kernel checked the
   implementation's declarations against these. At an alias, the module's type
   is the aliased module's type, strengthened so each defined constant ([Def])
   stays as it is and each other constant gets a body naming the aliased
   module's constant; when the alias chain ends at an application, the type
   holds that application's type declarations, while [other_declarations] walks
   the implementation's, and when the alias's reading fails, walking that type
   reaches the alias's source. A functor's type holds no declaration of an
   object here ([index_of_sign]): no object lies under a functor; [step_layers]
   reads a functor step's type with its parameters bound. Each module path's
   structures are kept for the run. *)
let type_structures st mp =
  match ModPath.Map.find_opt mp st.type_structures with
  | Some indexes -> indexes
  | None ->
    let impl_type p = match lookup_module_in_impl st p with
      | mb -> type_apart mb
      | exception Not_found -> None
    in
    let indexes =
      if in_library st mp then []
      else List.filter_map (index_of_sign mp) (climb impl_type [] [] mp)
    in
    st.type_structures <- ModPath.Map.add mp indexes st.type_structures;
    indexes

(* The layer of [q] that the structure [struc] gives, after [substs]. *)
let make_layer q struc substs =
  let index = lazy (index_fields (Mod_subst.empty_delta_resolver q) struc) in
  { struc; index; substs }

let lookup_env_module st mp =
  match Environ.lookup_module mp st.env with
  | mb -> Some mb
  | exception Not_found -> None

(* Memoized implementation lookup, starting no new reading. *)
let lookup_read st mp = match mp with
  | MPfile _ | MPbound _ -> lookup_env_module st mp
  | MPdot (p, l) ->
    match ModPath.Map.find_opt p st.fields with
    | Some (Read (f, _)) ->
      (match find_module f l with
       | Some _ as mb -> mb
       | None -> lookup_env_module st mp)
    | Some (Failed | Absent) | None -> lookup_env_module st mp

(* The steps of [mp]'s reading in the memo, starting no new reading. *)
let read_steps st mp = match ModPath.Map.find_opt mp st.fields with
  | Some (Read (_, steps)) -> steps
  | Some (Failed | Absent) | None -> []

let bind st sign args =
  let rec go subs sign args = match sign, args with
    | NoFunctor struc, [] -> Some (struc, subs)
    | MoreFunctor (mbid, _, body), a :: rest ->
      go (bind_parameter st mbid a subs) body rest
    | NoFunctor _, _ :: _ | MoreFunctor _, [] -> None
  in
  go Mod_subst.empty_subst sign args

(* [acc] with [layer], one more of a module's layers, which [count] counts:
   past [max_walked_modules], the module's layers cannot be computed. *)
let add_layer count acc layer =
  incr count;
  if !count > max_walked_modules then raise Unreadable;
  layer :: acc

(* [acc] with the layer that the signature [sign] of the step [x] gives [q]:
   [sign] after [substs], bound to [args] and moved from [x] to [q], counted
   in [count]; none where [args] do not fill [sign]'s parameters. *)
let add_bound st count q x args substs acc sign =
  match bind st sign args with
  | None -> acc
  | Some (struc, subs) ->
    let subs = Mod_subst.add_mp x q (Mod_subst.empty_delta_resolver q) subs in
    add_layer count acc (make_layer q struc (substs @ [subs]))

(* The signatures of the step [x], as the memo holds them ([lookup_read]), each
   with the substitutions to apply before its binding: the type of [x]'s
   implementation, then, for each strict prefix of [x] whose implementation is
   apart from its type ([type_apart]), the outermost first, that prefix's type
   descended to [x] ([climb]), each with none; then, for a step reached through
   a functor parameter ([param]), the parameter's declared type, with the
   substitution in force there, which moves the parameter's own names to [x]. A
   signature physically equal to an earlier one is left out. *)
let step_signs st x param =
  let prefixes = match x with
    | MPdot (parent, m) ->
      climb (fun p -> Option.bind (lookup_read st p) type_apart) [m] [] parent
    | MPfile _ | MPbound _ -> []
  in
  let own = match lookup_read st x with
    | Some mb -> mod_type mb :: prefixes
    | None -> prefixes
  in
  let param = match param with
    | Some (sign, subs) -> [sign, [subs]]
    | None -> []
  in
  List.rev (List.fold_left (fun taken ((sign, _) as pair) ->
      if List.exists (fun (s, _) -> s == sign) taken then taken
      else pair :: taken)
    [] (List.map (fun sign -> sign, []) own @ param))

(* The layers of [q], outside the libraries the answer cannot write: the
   structures that give declarations of [q] at the modules that the reading of
   [q]'s implementation, or of a parent's, passes through. Each step [x] of
   [q]'s reading gives, with its arguments: its signatures ([step_signs]), among
   them, for a step reached through a functor parameter, the parameter's
   declared type after the substitution in force there; and the layers of [x]'s
   parent descended to [x] ([parent_signs]). Each is bound to [x]'s arguments
   and moved from [x] to [q] ([add_bound]). The layers of [q]'s parent
   descended to [q] are [q]'s too. [x]'s environment type needs no layer of its
   own: it is the type that the outermost prefix of [x] whose implementation is
   apart from its type gives [x], or [x]'s own where no prefix is, and
   [step_signs] takes both. [q]'s steps are taken after [fields_of_mp] reads
   [q], so that they do not depend on whether an earlier lookup read it. The
   steps of the modules that [go] follows from there, the parents of [q] and of
   its steps, and theirs, are taken from the memo alone ([read_steps]), since a
   module's reading reads its parent first, and a reading reads each step's
   parent as it passes through the step. So each of them finished its reading
   before the module that [go] follows it from, and the recursion ends; past
   [max_reading_depth] nested modules, or past [max_walked_modules] layers for
   one module, the layers cannot be computed ([Unreadable]). Each module's
   layers are kept for the run; of a computation that fails, only [q] keeps the
   failure, and a later call for [q] fails at once. It seals nothing and starts
   no reading but [q]'s. *)
let step_layers st q =
  let rec go depth r =
    if depth >= max_reading_depth then raise Unreadable;
    if in_library st r then []
    else match ModPath.Map.find_opt r st.step_layers with
      | Some (Some layers) -> layers
      | Some None -> raise Unreadable
      | None ->
        let count = ref 0 in
        let parent_signs = function
          | MPdot (MPdot _ as p, m) ->
            List.filter_map (fun layer ->
                match descend_in layer.struc m [] with
                | Some sign -> Some (sign, layer.substs)
                | None -> None)
              (go (depth + 1) p)
          | MPdot ((MPfile _ | MPbound _), _) | MPfile _ | MPbound _ -> []
        in
        let acc =
          List.fold_left (fun acc (x, args, param) ->
              List.fold_left (fun acc (sign, substs) ->
                  add_bound st count r x args substs acc sign)
                acc (step_signs st x param @ parent_signs x))
            [] (read_steps st r)
        in
        let acc =
          List.fold_left (fun acc (sign, substs) -> match sign with
              | NoFunctor struc ->
                add_layer count acc (make_layer r struc substs)
              | MoreFunctor _ -> acc)
            acc (parent_signs r)
        in
        let layers = List.rev acc in
        st.step_layers <- ModPath.Map.add r (Some layers) st.step_layers;
        layers
  in
  (match fields_of_mp st q with
   | _ -> ()
   | exception Not_found -> ());
  match go 0 q with
  | layers -> layers
  | exception Unreadable ->
    st.step_layers <- ModPath.Map.add q None st.step_layers;
    raise Unreadable

let step_declarations st find subst kn =
  let lab = KerName.label kn in
  List.filter_map (fun layer ->
      match find (Lazy.force layer.index) lab with
      | None -> None
      | Some d ->
        Some (List.fold_left (fun d sub -> subst sub d) d layer.substs))
    (step_layers st (KerName.modpath kn))

(* The declarations of the object [user] that the closure walks beside [decl],
   the one selected for it in [declaration_view], each with the view it is
   walked in. First, its declarations that [find] gives in the structures of
   [type_structures], in [view], the view in which the term that reached the
   object was typed, without [decl] where the two views are the same. Then,
   where [user] lies outside the libraries the answer cannot write, its
   implementation declarations, in the implementation view: the one on
   [user], where [decl] is the public declaration; and, where [canonical]
   differs from [user], as for a copy made by [Include], the one on
   [canonical], whichever view [decl] was selected in, also where [decl]
   comes from a sealed module's [Struct] implementation, which holds the
   included module's public copy rather than its implementation. The two are
   looked up in that order, [user] first, and compared by physical equality:
   one that is [decl] is left out, and one that both give is walked once. Then,
   under the same library guard and in the implementation view, the object's
   declarations at each module that the reading of [user]'s implementation
   passes through, and of [canonical]'s where it differs ([step_declarations]),
   returning [true] in the second component when computing those step layers
   cannot end ([Unreadable]). At a seal, or at the check of a functor's argument
   against its parameter's type, the kernel checked such a declaration against
   the type's, so a conversion there can rest on what only it names. A public
   constant without a body is selected only where [user] has no implementation
   declaration. Each is walked apart, in a generation of its own, with its
   flags, since [seen] keys a term alone and two declarations share subterms. *)
let other_declarations st find subst view declaration_view decl user canonical =
  let lab = KerName.label user in
  let types =
    List.filter_map (fun index ->
        match find index lab with
        | Some decl' when decl' == decl && same_view view declaration_view ->
          None
        | Some decl' -> Some (view, decl')
        | None -> None)
      (type_structures st (KerName.modpath user))
  in
  if in_library st (KerName.modpath user) then types, false
  else
    let implementation =
      let impl_of kn = match in_impl st find kn with
        | Some impl when impl != decl -> Some impl
        | Some _ | None -> None
      in
      let u =
        if same_view declaration_view Public then impl_of user else None
      in
      let c =
        if KerName.equal user canonical then None else impl_of canonical
      in
      match u, c with
      | Some u, Some c when u != c -> [Implementation, u; Implementation, c]
      | Some d, _ | None, Some d -> [Implementation, d]
      | None, None -> []
    in
    let collect kn =
      match step_declarations st find subst kn with
      | ds -> List.map (fun d -> Implementation, d) ds, false
      | exception Unreadable -> [], true
    in
    let us, u_bad = collect user in
    let cs, c_bad =
      if KerName.equal user canonical then [], false else collect canonical
    in
    types @ implementation @ us @ cs, u_bad || c_bad

(* Canonical targets that an implementation's resolver ([fields.delta]) binds
   for [user] or [canonical], for a [user] outside the libraries the answer
   cannot write: an [Include] inside the body of a functor applied through a
   functor parameter records the included object's canonical name in the
   functor body's resolver while leaving the applied module's environment
   name with [user = canonical]. Each node takes at most one resolver step
   (at most two targets, one from [user] and one from [canonical]); enqueuing
   [(view, (user, target))] lets [seals], [other_declarations] and further
   [delta_targets] follow the chain through [closure]'s own seen set, which
   bounds any cycle or repeat, while keeping [user]'s library boundary. *)
let delta_targets st user canonical =
  if in_library st (KerName.modpath user) then []
  else
    let target_of kn =
      match fields_of_mp st (KerName.modpath kn) with
      | fields ->
        let target = Mod_subst.kn_of_delta fields.delta kn in
        if KerName.equal target kn || KerName.equal target canonical then None
        else Some target
      | exception Not_found -> None
    in
    let u = target_of user in
    let c =
      if KerName.equal user canonical then None else target_of canonical
    in
    match u, c with
    | Some u, Some c when not (KerName.equal u c) -> [u; c]
    | Some t, _ | None, Some t -> [t]
    | None, None -> []

let reported_as_axiom e = CErrors.noncritical e && not (MarshalScan.is_load_refusal e)

let constant_node st view kn =
  match lookup_constant st view kn with
  | None -> unresolved
  | Some (declaration_view, cb) ->
    (* An opaque body that cannot be read is reported as an axiom, as
       vernac/assumptions.ml's [get_constant_body] does: a constant whose body
       this process cannot see rests on something it cannot check. The read can
       fail because the proof was not stored, which is what upstream means, or
       because the table could not be read, and the verdict alone does not tell
       them apart. So the failure is named here, and the exit status is
       deliberately unchanged: a stored-nowhere body is an ordinary answer, and
       failing the whole check on it would turn every delayed proof into a
       failed grade. A reader who needs certainty reads the warning, which
       names the constant.
       A loader refusal ([MarshalScan.Load_refused]: the table's bytes changed
       since the library was interned, or its scan refused them) is fatal
       instead: it goes on to the caller, which ends the run with it, exit 1, as
       the same refusal does when the library is interned. *)
    let body, axiom = match cb.const_body with
      | Def c -> [declaration_view, c], false
      | OpaqueDef o ->
        (match (test_unreadable_opaque kn; st.access kn o) with
         | c, _ -> [declaration_view, c], false
         | exception e when reported_as_axiom e ->
           Feedback.msg_warning
             Pp.(str "Statement report: the opaque body of " ++ str (Constant.to_string kn)
                 ++ str " could not be read, so it is reported as an axiom: " ++ CErrors.print e);
           [], true)
      | Undef _ | Primitive _ | Symbol _ -> [], true
    in
    let obj = GlobRef.ConstRef kn in
    let others, step_unreadable =
      other_declarations st find_constant Declareops.subst_const_body
        view declaration_view cb (Constant.user kn) (Constant.canonical kn)
    in
    let axiom = axiom || step_unreadable in
    let refs =
      walk st (fresh_gen st) empty_refs ((declaration_view, cb.const_type) :: body)
    in
    let refs, flags =
      List.fold_left (fun (refs, flags) (v, cb') ->
          let terms = match cb'.const_body with
            | Def c -> [v, cb'.const_type; v, c]
            | OpaqueDef _ | Undef _ | Primitive _ | Symbol _ ->
              [v, cb'.const_type]
          in
          walk st (fresh_gen st) refs terms,
          typing_flags obj cb'.const_typing_flags flags)
        (refs, typing_flags obj cb.const_typing_flags []) others
    in
    let user = Constant.user kn in
    let refs =
      List.fold_left (fun refs t ->
          add_ref view (GlobRef.ConstRef (Constant.make user t)) refs)
        refs (delta_targets st user (Constant.canonical kn))
    in
    { refs = refs_to_list refs; axiom; flags }

let mind_node st view mind =
  match lookup_mind st view mind with
  | None -> unresolved
  | Some (declaration_view, mib) ->
    (* Walk the arity context [mind_arity_ctxt], which the kernel reduces from
       the user arity, and, where the inductive's user name lies outside the
       libraries the answer cannot write, the user arity [mind_user_arity]
       itself, which the kernel types and converts and which can name what the
       reduced context does not. An inductive of such a library is walked as
       vernac/assumptions.ml walks it, through the context alone. *)
    let user_arity =
      not (in_library st (KerName.modpath (MutInd.user mind)))
    in
    let push_mind v mib =
      Array.fold_left (fun todo mip ->
          let todo =
            push_context v mip.mind_arity_ctxt
              (Array.fold_left (fun todo c -> (v, c) :: todo) todo
                 mip.mind_user_lc)
          in
          if user_arity then (v, mip.mind_user_arity) :: todo else todo)
        (push_context v mib.mind_params_ctxt []) mib.mind_packets
    in
    let obj = GlobRef.IndRef (mind, 0) in
    let others, step_unreadable =
      other_declarations st find_mind Declareops.subst_mind_body
        view declaration_view mib (MutInd.user mind) (MutInd.canonical mind)
    in
    let refs, flags =
      List.fold_left (fun (refs, flags) (v, mib') ->
          walk st (fresh_gen st) refs (push_mind v mib'),
          mind_flags obj mib' flags)
        (walk st (fresh_gen st) empty_refs (push_mind declaration_view mib),
         mind_flags obj mib [])
        others
    in
    let user = MutInd.user mind in
    let refs =
      List.fold_left (fun refs t -> add_mind view (MutInd.make user t) refs)
        refs (delta_targets st user (MutInd.canonical mind))
    in
    Array.iter (fun mip ->
        if not (CheckNames.valid_id mip.mind_typename) then
          CErrors.user_err
            Pp.(str ("The statement report reached the inductive type name " ^
                     CheckNames.quote (Id.to_string mip.mind_typename) ^
                     ", which is not an identifier.")))
      mib.mind_packets;
    { refs = refs_to_list refs; axiom = step_unreadable; flags }

let node st view obj =
  let nodes = match view with
    | Public -> st.public_nodes
    | Implementation -> st.implementation_nodes
  in
  match RefMap.find_opt obj nodes with
  | Some n -> n
  | None ->
    let n = match obj with
      | GlobRef.ConstRef kn -> constant_node st view kn
      | GlobRef.IndRef (mind, _) | GlobRef.ConstructRef ((mind, _), _) -> mind_node st view mind
      | GlobRef.VarRef _ -> { refs = []; axiom = false; flags = [] }
    in
    begin match view with
    | Public -> st.public_nodes <- RefMap.add obj n st.public_nodes
    | Implementation ->
      st.implementation_nodes <- RefMap.add obj n st.implementation_nodes
    end;
    n

let name_of = function
  | GlobRef.ConstRef kn -> Constant.to_string kn
  | GlobRef.IndRef (mind, _) | GlobRef.ConstructRef ((mind, _), _) -> MutInd.to_string mind
  | GlobRef.VarRef id -> Id.to_string id

(* Place 2 of the name check (checkNames.mli), for a name that the check at
   load cannot see: a constant or an inductive that a term of an admitted
   library names and that no library declares, which the report prints as an
   axiom. Each object whose name an [axiom] or [flag] line would print is
   tested when the closure reaches it, as are the type names of each inductive
   block it resolves ([mind_node]). This is before the type verdict, whose
   conversion can reach an anomaly that prints an unresolved inductive's name,
   and before the statement's line, so a refusal leaves no END STATEMENT
   REPORT line. *)
let check_printed_name obj =
  let valid = match obj with
    | GlobRef.ConstRef kn -> CheckNames.valid_kername (Constant.user kn)
    | GlobRef.IndRef (mind, _) | GlobRef.ConstructRef ((mind, _), _) ->
      CheckNames.valid_kername (MutInd.user mind)
    | GlobRef.VarRef id -> CheckNames.valid_id id
  in
  if not valid then
    CErrors.user_err
      Pp.(str ("The statement report would print the name " ^ CheckNames.quote (name_of obj) ^
               ", which is not made of identifiers."))

module FlagSet = Stdlib.Set.Make (struct
    type t = string * GlobRef.t
    let compare (k1, o1) (k2, o2) =
      let c = String.compare k1 k2 in
      if Int.equal c 0 then GlobRef.UserOrd.compare o1 o2 else c
  end)

(** {6 Sealed implementations}

    The kernel checks a sealed module's implementation against its signature
    in the environment of the whole implementation (kernel/subtyping.ml): a
    conversion there can unfold any declaration of the implementation. So
    the signature's fields can rest on a declaration of the implementation
    that no term of the signature or of a proof names, through a check that
    no term records.

    So the closure walks every declaration of the implementation of the
    outermost sealed module that each object it reaches lies in, and of each
    module inside it but functors; an object lies in a module when its user or
    its canonical name does ([seals]). The head of an application or of an alias
    that the object lies in is read through the aliases and applications it
    names, and a functor parameter as the argument bound to it ([head_seals]):
    each sealed module that a head on the way is or lies in is walked the same
    way. An application is sealed itself when a head on the way is or lies in a
    sealed module, since its implementation is that head's body, which the
    kernel checked against the module's signature; and, outside the libraries
    the answer cannot write, when its type hides what its implementation gives,
    in it or in a module inside it (a constant that the type leaves without a
    body, or opaque, and that the implementation defines, gives as a primitive,
    or lacks; a constant, an inductive, a module or a rewrite rule that the
    implementation declares and the type drops; or a constant or an inductive
    that the type keeps and whose declaration in the implementation carries a
    relaxed typing flag that the type's does not), or when its implementation
    cannot be read ([hides]), since the kernel checked each argument against its
    parameter's type, and a functor's body against the functor's type, as it
    checks a signature ([is_sealed]). An object reached that lies in a module
    whose implementation [fields_of_mp] cannot read (a module whose reading
    cannot end, which only a library written by other means than the kernel
    holds, or a reading that nests more than [max_reading_depth] readings:
    [Unreadable]; the module whose reading failed stays unread for the run; or,
    for an object reached through a name outside a library the answer cannot
    write, a module of that library that applies a functor whose body is a
    structure, which [read_fields] does not read), where that module is sealed
    or lies in a sealed one, counts as an axiom: what the signature may rest on
    there cannot be walked. A module whose head reading cannot end is taken as
    sealed and unread, also when its own implementation can be read
    ([seal_of_path]), and an object whose seals walk a sealed implementation
    whose walk cannot end is an axiom ([closure]). *)

(* A module expression without its functor parameters: the body of [Module
   F (X : T) := E] is [E]. *)
let rec unfunctorized = function
  | MENoFunctor me -> me
  | MEMoreFunctor fe -> unfunctorized fe

(* Whether the implementation [fields] declares a constant, an inductive
   block, a module or a rewrite rule that the type [struc] drops. Labels lie
   in two namespaces, of objects and of modules (kernel/safe_typing.ml's
   [add_field]), so a module of the type does not stand for a constant of
   the same label, nor the reverse. *)
let drops fields struc =
  let add (objects, modules) (label, field) = match field with
    | SFBconst _ | SFBmind _ | SFBrules _ -> Id.Set.add label objects, modules
    | SFBmodule _ | SFBmodtype _ -> objects, Id.Set.add label modules
  in
  let objects, modules =
    List.fold_left add (Id.Set.empty, Id.Set.empty) struc
  in
  List.exists (fun (label, field) -> match field with
      | SFBconst _ | SFBmind _ | SFBrules _ -> not (Id.Set.mem label objects)
      | SFBmodule _ -> not (Id.Set.mem label modules)
      | SFBmodtype _ -> false)
    fields.structure

(* Whether the implementation's flags [impl] name a kind that the type's
   [typ] does not: a flag the closure reports, relaxed in the implementation
   where the type keeps the check. *)
let relaxes impl typ =
  List.exists (fun (kind, ()) -> not (List.mem_assoc kind typ)) impl

(* Whether the type [sign] of the module [mp] hides what the implementation of
   [mp] gives, in [mp] or in a module inside it: a constant that the type leaves
   without a body, or opaque, and that the implementation defines, gives as a
   primitive, or lacks; a constant, an inductive, a module or a rewrite rule
   that the implementation declares and the type drops; or a constant or an
   inductive that the type keeps and whose declaration in the implementation
   carries a relaxed typing flag that the type's does not ([relaxes] over the
   flags the closure reports, [typing_flags] for a constant and [mind_flags] for
   an inductive). A definition and a primitive are what a conversion can unfold
   or compute; a symbol computes only through rewrite rules, which [drops]
   reads. A primitive in a type is implemented only by the same primitive,
   given directly or through the alias of the field to itself that
   strengthening makes (kernel/subtyping.ml, [implements_same_primitive]), so
   it hides nothing there. A symbol in a type is refused by kernel/subtyping.ml
   wherever an implementation is checked against that type, and rocqchk's own
   check (checker/mod_checking.ml) makes that check for each module that has
   an implementation of its own, a structure or an expression ([Struct],
   [Algebraic]); a type that is the implementation's own structure holds the
   implementation's own symbols, so a symbol hides nothing there either. The
   kernel checked that implementation against the type in the environment of
   the whole implementation, so a field of the type can rest on what it hides
   through a conversion that no term records. An implementation
   that [fields_of_mp] cannot read may hide anything. A module of a library the
   answer cannot write hides nothing: a term reaches its fields as the
   environment declares them, and only a head on the way seals it. The check
   reads at most [max_walked_modules] modules, nested at most
   [max_reading_depth] deep ([walk_one]); past either, the type may hide
   anything. *)
let hides st mp sign =
  let budget = ref max_walked_modules in
  let rec go depth mp sign =
    not (walk_one budget depth)
    || match sign with
    | MoreFunctor _ -> false
    | NoFunctor struc ->
      match fields_of_mp st mp with
      | exception Not_found -> true
      | fields ->
        drops fields struc
        || List.exists (fun (label, field) -> match field with
            | SFBconst cb ->
              let bodyless = match cb.const_body with
                | Def _ | Primitive _ | Symbol _ -> false
                | Undef _ | OpaqueDef _ -> true
              in
              (match find_constant fields label with
               | None -> bodyless
               | Some impl ->
                 relaxes (typing_flags () impl.const_typing_flags [])
                   (typing_flags () cb.const_typing_flags [])
                 || bodyless
                    && (match impl.const_body with
                        | Def _ | Primitive _ -> true
                        | Undef _ | OpaqueDef _ | Symbol _ -> false))
            | SFBmind mib ->
              (match find_mind fields label with
               | Some impl -> relaxes (mind_flags () impl []) (mind_flags () mib [])
               | None -> false)
            | SFBmodule mb -> go (depth + 1) (MPdot (mp, label)) (mod_type mb)
            | SFBrules _ | SFBmodtype _ -> false)
          struc
  in
  not (in_library st mp) && go 0 mp sign

(* Whether a module, as its parent's implementation holds it, is sealed: the
   kernel checked an implementation against a signature it declares. So it is
   for [Module X : T. ... End X.] and [Module X : T := E.]; and for
   [Module X := F A ...] when [head_seals] finds a sealed module for its head
   ([head_has_seal]), or, for a module and not a partial application, when its
   type hides what its implementation gives ([hides]). The kernel checked each
   argument against its parameter's type, which can hide the argument's bodies
   as a signature does, and an application of a functor parameter in a functor's
   body, [Module N := H Y.], makes a module whose type is that parameter's and
   whose implementation is the argument's. [Module X. ... End X.] and
   [Declare Module X : T.] have no such check; the canonical names of the fields
   of an alias [Module X := Y.] are [Y]'s, whose path [seal_of_path] reads. *)
let is_sealed st mp mb ~head_has_seal = match mod_expr mb with
  | Struct _ -> true
  | Algebraic fe ->
    Option.has_some (mod_type_alg mb)
    || (match unfunctorized fe, mod_type mb with
        | MEapply _, NoFunctor _ -> head_has_seal || hides st mp (mod_type mb)
        | MEapply _, MoreFunctor _ -> head_has_seal
        | (MEident _ | MEwith _), _ -> false)
  | Abstract | FullStruct -> false

(* The seal of a module path, from the seal of its parent. A file, a functor
   parameter and a module that cannot be found are not sealed. No object
   lies under a functor, so no seal of a path through one is read: a
   functor's body is reached only as an application, which is a module of
   its own; and a functor's seal is unread only when a head reading it
   starts cannot end, never because [fields_of_mp] reads no unapplied
   functor. *)
let rec seal_of_path st mp =
  match ModPath.Map.find_opt mp st.seals with
  | Some seal -> seal
  | None when ModPath.Set.mem mp st.sealing -> raise Unreadable
  | None ->
    let unread () = match fields_of_mp st mp with _ -> false | exception Not_found -> true in
    let seal = match mp with
      | MPfile _ | MPbound _ ->
        { sealed = false; walks = ModPath.Set.empty; unread = false }
      | MPdot (parent, _) ->
        let parent = seal_of_path st parent in
        let mb = match lookup_module_in_impl st mp with
          | mb -> Some mb
          | exception Not_found -> None
        in
        st.sealing <- ModPath.Set.add mp st.sealing;
        let done_sealing () = st.sealing <- ModPath.Set.remove mp st.sealing in
        let heads () = match Option.bind mb (expr_heads st []) with
          | Some heads -> heads
          | None -> ModPath.Set.empty
        in
        match Fun.protect ~finally:done_sealing (fun () -> guarded st.head_depth heads) with
        | exception Unreadable when ModPath.Set.is_empty st.sealing ->
          (* A head whose reading cannot end fails every seal that needs it,
             up to this one, which started it: the module is taken as sealed
             and unread, so each object under it counts as an axiom, and the
             seal is kept for the run, as a failed reading is. *)
          { sealed = true; walks = parent.walks; unread = true }
        | own ->
          let head_has_seal = not (ModPath.Set.is_empty own) in
          let sealed =
            parent.sealed
            || Option.cata (is_sealed st mp ~head_has_seal) false mb
          in
          let path =
            if sealed && not parent.sealed then ModPath.Set.add mp parent.walks else parent.walks
          in
          let functor_ = Option.cata (fun mb -> Modops.is_functor (mod_type mb)) false mb in
          { sealed; walks = ModPath.Set.union own path;
            unread = sealed && not functor_ && (parent.unread || unread ()) }
    in
    st.seals <- ModPath.Map.add mp seal st.seals;
    seal

(* The sealed modules walked for the head of a module expression applied to
   [args]: the head's walks, and those that its own expression leads to,
   sealed or not, read through its parameters bound to [args]. With no
   argument, the head's walks hold them, and a head whose seal is unread
   fails the reading. *)
and head_seals st subs args = function
  | MEapply (me, mp) -> head_seals st subs (Mod_subst.subst_mp subs mp :: args) me
  | MEident mp ->
    let mp = Mod_subst.subst_mp subs mp in
    let seal = seal_of_path st mp in
    if List.is_empty args then (if seal.unread then raise Unreadable else seal.walks)
    else
      (match lookup_module_in_impl st mp with
       | mb ->
         (match guarded st.head_depth (fun () -> expr_heads st args mb) with
          | Some walks -> ModPath.Set.union seal.walks walks
          | None -> seal.walks)
       | exception Not_found -> seal.walks)
  | MEwith _ -> ModPath.Set.empty

(* What the head of a module's own expression, applied to [args], leads to
   ([head_seals]); [None] for a module whose implementation is no module
   expression, where the head ends. *)
and expr_heads st args mb = match mod_expr mb with
  | Algebraic fe ->
    Some (head_body st Mod_subst.empty_subst args (annotate fe (mod_type mb)))
  | Struct _ | Abstract | FullStruct -> None

and head_body st subs args = function
  | NoFunctor me -> head_seals st subs args me
  | MoreFunctor (mbid, _, e) ->
    match args with
    | [] ->
      (* A functor applied to fewer arguments than it has parameters, such
         as [PA := Swap Fst], has no object of its own: its heads are read
         where it is applied to all of them ([head_seals]). *)
      ModPath.Set.empty
    | mp :: args -> head_body st (bind_parameter st mbid mp subs) args e

(* The seals of an object's name: on the path of its user name and, where it
   differs, on the path of its canonical name, as for a field of an alias or
   of an included module. *)
let seals st obj =
  let paths user canonical =
    let u = KerName.modpath user and c = KerName.modpath canonical in
    (* The sealed modules of a library the answer cannot write are not walked
       whole: the closure follows only the terms it reaches there. An alias,
       an Include or a functor application that the answer writes names a
       library's module under the answer's own path, which the user name
       holds, so the seal of its canonical path, or of its head, is walked
       as the answer's. *)
    if in_library st u then []
    else if ModPath.equal u c then [seal_of_path st u]
    else
      let su = seal_of_path st u in
      let sc = seal_of_path st c in
      [su; sc]
  in
  match obj with
  | GlobRef.ConstRef kn -> paths (Constant.user kn) (Constant.canonical kn)
  | GlobRef.IndRef (mind, _) | GlobRef.ConstructRef ((mind, _), _) ->
    paths (MutInd.user mind) (MutInd.canonical mind)
  | GlobRef.VarRef _ -> []

(* Every declaration of the implementation of [mp] and of each module inside
   it, in the implementation view: each constant and each inductive block,
   under the canonical name [field_index.delta] gives it, so that the closure
   also reads the seals of that name's path ([seals]), and the objects each
   rewrite rule rewrites to. A module declared inside the implementation
   ([Declare Module N : T]) gives the fields of [T], whose constants without
   a body are axioms. A module type gives nothing: its fields declare and
   define nothing of the implementation, and a module of that type is a
   module of its own. A functor gives nothing either ([fields_of_mp] reads no
   field of an unapplied functor): no term uses its body but through an
   application. A module of the implementation whose reading fails gives
   nothing, and each object the closure reaches under it is an axiom
   ([seal_of_path]). The walk reads at most [max_walked_modules] modules,
   nested at most [max_reading_depth] deep, from [budget] and [depth]; past
   either it cannot end ([Unreadable]). *)
let rec implementation_members st budget depth mp acc =
  if not (walk_one budget depth) then raise Unreadable;
  match fields_of_mp st mp with
  | exception Not_found -> acc
  | fields ->
    List.fold_left (fun acc (label, field) ->
        match field with
        | SFBconst _ ->
          let c = Mod_subst.constant_of_delta_kn fields.delta (KerName.make mp label) in
          (Implementation, GlobRef.ConstRef c) :: acc
        | SFBmind _ ->
          let mind = Mod_subst.mind_of_delta_kn fields.delta (KerName.make mp label) in
          (Implementation, GlobRef.IndRef (mind, 0)) :: acc
        | SFBmodule _ -> implementation_members st budget (depth + 1) (MPdot (mp, label)) acc
        | SFBrules rules ->
          let rhs = List.map (fun (_, rule) -> Implementation, rule.rhs) rules.rewrules_rules in
          List.rev_append (refs_to_list (walk st (fresh_gen st) empty_refs rhs)) acc
        | SFBmodtype _ -> acc)
      acc fields.structure

(* The declarations of the implementation of the sealed module [root], or
   [None] when its walk cannot end. *)
let sealed_members st root =
  match ModPath.Map.find_opt root st.sealed_members with
  | Some members -> members
  | None ->
    let members =
      match implementation_members st (ref max_walked_modules) 0 root [] with
      | members -> Some members
      | exception Unreadable -> None
    in
    st.sealed_members <- ModPath.Map.add root members st.sealed_members;
    members

(** The axioms and flags of every object reachable from [root], and of every
    declaration of the sealed implementations that the seals of the objects
    reached walk, with the objects that Sealed implementations counts as
    axioms. The axioms are the objects themselves, not their printed names:
    two objects can print the same name (a constant [Q.g] of a module [Q] of
    the library [R.P] prints as the constant [g] of the library [R.P.Q]),
    and the comparator must tell them apart. An object whose seals walk a
    sealed implementation whose walk cannot end is an axiom too. A name the
    report must not print stops the walk ([check_printed_name]). *)
let closure st root =
  let rec loop public_seen implementation_seen walked axioms flags = function
    | [] -> axioms, flags
    | (view, obj) :: todo ->
      let seen = match view with
        | Public -> RefSet.mem obj public_seen
        | Implementation -> RefSet.mem obj implementation_seen
      in
      if seen then loop public_seen implementation_seen walked axioms flags todo
      else
        let n = node st view obj in
        let obj_seals = seals st obj in
        let walks =
          List.fold_left (fun walks s -> ModPath.Set.union s.walks walks)
            ModPath.Set.empty obj_seals
        in
        let unwalked =
          ModPath.Set.exists (fun root -> Option.is_empty (sealed_members st root)) walks
        in
        let axiom = n.axiom || unwalked || List.exists (fun s -> s.unread) obj_seals in
        if axiom || not (List.is_empty n.flags) then check_printed_name obj;
        let axioms = if axiom then GlobRef.Set_env.add obj axioms else axioms in
        let flags = List.fold_left (fun flags f -> FlagSet.add f flags) flags n.flags in
        let public_seen, implementation_seen = match view with
          | Public -> RefSet.add obj public_seen, implementation_seen
          | Implementation -> public_seen, RefSet.add obj implementation_seen
        in
        let walked, todo =
          ModPath.Set.fold (fun root (walked, todo) ->
              ModPath.Set.add root walked,
              List.rev_append (Option.default [] (sealed_members st root)) todo)
            (ModPath.Set.diff walks walked) (walked, todo)
        in
        loop public_seen implementation_seen walked axioms flags (List.rev_append n.refs todo)
  in
  loop RefSet.empty RefSet.empty ModPath.Set.empty
    GlobRef.Set_env.empty FlagSet.empty [Public, root]

(* The printed names of the axioms and flags, for the report's lines. They
   are not identities: two objects can print the same name and then make
   one line, so no grader may check these lines against a permitted list by
   name ([Check_closure.print]'s documentation). *)
let axiom_names axioms =
  GlobRef.Set_env.fold (fun obj acc -> CString.Set.add (name_of obj) acc) axioms CString.Set.empty

let flag_names flags =
  FlagSet.fold (fun (kind, obj) acc -> CString.Set.add (kind ^ " " ^ name_of obj) acc)
    flags CString.Set.empty

(** {6 The type match} *)

(* The universe comparison that checking [Definition f := model] against a
   monomorphic [Parameter f : <type>] of a sealing module type makes
   (vernac/declaremods.ml's [RawModOps.Interp.end_module_core], which runs
   [Mod_typing.finalize_module] with [Reductionops.inferred_universes] and
   adds the constraints it collects to the global graph before
   [Global.end_module] checks the module again): a comparison that does not
   hold yet adds the constraints it needs, if they are consistent with the
   environment. The state is the universe graph with those constraints; the
   error marks a needed constraint that is inconsistent. *)
let infer_universes : (UGraph.t, unit) Conversion.universe_compare =
  let merge csts g =
    match UGraph.merge_constraints csts g with
    | g -> Result.Ok g
    | exception UGraph.UniverseInconsistency _ -> Result.Error (Some ())
  in
  let leq u v g =
    match UGraph.enforce_leq_alg u v g with
    | _, g -> Result.Ok g
    | exception UGraph.UniverseInconsistency _ -> Result.Error (Some ())
  in
  let compare_sorts pb s1 s2 g =
    let holds = match pb with
      | Conversion.CUMUL -> UGraph.check_leq_sort Sorts.Quality.equal g s1 s2
      | Conversion.CONV -> UGraph.check_eq_sort Sorts.Quality.equal g s1 s2
    in
    if holds then Result.Ok g
    (* As pretyping/reductionops.ml's [Infer]: the qualities must already
       compare, and only the universe constraint is inferred. The checked
       comparison above has decided every case with an impredicative sort. *)
    else match s1, s2 with
      | (Sorts.SProp | Sorts.Prop), _ | _, (Sorts.SProp | Sorts.Prop) -> Result.Error None
      | _ when not (Sorts.Quality.equal (Sorts.quality s1) (Sorts.quality s2)) -> Result.Error None
      | _ ->
        let u1 = Sorts.univ_of_sort s1 and u2 = Sorts.univ_of_sort s2 in
        match pb with
        | Conversion.CUMUL -> leq u1 u2 g
        | Conversion.CONV ->
          (* As engine/univSubst.ml's [enforce_eq]: only two levels can be made equal. *)
          match Univ.Universe.level u1, Univ.Universe.level u2 with
          | Some _, Some _ -> Result.bind (leq u1 u2 g) (leq u2 u1)
          | _ -> Result.Error (Some ())
  in
  let compare_instances ~flex u1 u2 g =
    if UGraph.check_eq_instances Sorts.Quality.equal g u1 u2 then Result.Ok g
    else if flex then Result.Error None
    else
      let qcsts, ucsts = UVars.enforce_eq_instances u1 u2 UVars.empty_unif_constraints in
      if UVars.QUnifConstraints.is_trivial qcsts then merge ucsts g else Result.Error None
  in
  let compare_cumul_instances pb variances u1 u2 g =
    let qcsts, ucsts = Conversion.get_cumulativity_constraints pb variances u1 u2 in
    if UVars.QUnifConstraints.is_trivial qcsts then merge ucsts g else Result.Error None
  in
  { Conversion.compare_sorts; compare_instances; compare_cumul_instances }

(* Whether the model constant can stand for the trusted constant in a module
   sealed by a signature that declares the trusted type T: whether [Definition
   f := model] ([Polymorphic] when T is) is accepted for the field [Parameter f
   : T] (kernel/subtyping.ml's [check_constant]). The model's type must be
   cumulative to T. Against a monomorphic T, a needed universe constraint is
   added when it is consistent with the environment; against a polymorphic T,
   the definition's universe context must be T's and adds no constraint.
   Elaborating the definition takes a polymorphic model at fresh universes,
   and can minimize them when the model's universe context has sort variables
   or constraints; this check does not replay that, so it answers
   [universes-differ] for such a model, which the sealing may still accept. *)
let type_verdict env model trusted =
  let cm = Environ.lookup_constant model env and ct = Environ.lookup_constant trusted env in
  let infer env =
    let state = Environ.universes env, infer_universes in
    match Conversion.generic_conv Conversion.CUMUL ~l2r:false TransparentState.full env state
            cm.const_type ct.const_type with
    | Result.Ok _ -> "match"
    | Result.Error None -> "mismatch"
    | Result.Error (Some ()) -> "universes-differ"
  in
  (* The definition's context [am] must be T's context [at]; the types are
     compared under [at]. A failure that ignoring universe levels removes needs a
     constraint that [at] does not give. *)
  let against_polymorphic am at =
    if Subtyping.check_polymorphic_universes env at am then
      let env = Environ.push_context ~strict:false (UVars.AbstractContext.repr at) env in
      match Conversion.default_conv_leq env cm.const_type ct.const_type with
      | Result.Ok () -> "match"
      | Result.Error () ->
        match Conversion.default_conv_leq (Environ.set_type_in_type true env)
                cm.const_type ct.const_type with
        | Result.Ok () -> "universes-differ"
        | Result.Error () -> "mismatch"
    else "universes-differ"
  in
  let minimizable am =
    fst (UVars.AbstractContext.size am) > 0
    || not (PConstraints.is_empty (UVars.UContext.constraints (UVars.AbstractContext.repr am)))
  in
  match cm.const_universes, ct.const_universes with
  | Monomorphic, Monomorphic -> infer env
  | Monomorphic, Polymorphic at -> against_polymorphic UVars.AbstractContext.empty at
  | Polymorphic am, _ when minimizable am -> "universes-differ"
  | Polymorphic am, Monomorphic ->
    (* The model's bound universes are fresh in [env]: they are its instance. The
       definition declares them as global universes, which [Global.push_context_set]
       does with [~strict:true], so each is above [Set] and cannot be taken as it. *)
    infer (Environ.push_context ~strict:true (UVars.AbstractContext.repr am) env)
  | Polymorphic am, Polymorphic at -> against_polymorphic am at

(** {6 The report} *)

(* One message per line, so that a long report never builds one [Pp.t]. *)
let line fmt = Printf.ksprintf (fun s -> Feedback.msg_notice (Pp.str s)) fmt

(* Test-only seam: a test sets this for one process to exercise the public
   incomplete-report contract. It has no effect unless the test variable is
   explicitly set. *)
let test_fault () =
  match Sys.getenv_opt "COQ_TEST_SUITE_STATEMENT_REPORT_FAILURE" with
  | Some "1" -> CErrors.user_err Pp.(str "test statement-report failure")
  | None | Some _ -> ()

(* The walk's caches, which a run keeps across the constants it asks for. *)
let closure_state ~library env access = {
  env; access; library; fields = ModPath.Map.empty;
  public_nodes = RefMap.empty; implementation_nodes = RefMap.empty;
  seals = ModPath.Map.empty; sealing = ModPath.Set.empty; reading = ModPath.Set.empty;
  reader_depth = ref 0; head_depth = ref 0;
  sealed_members = ModPath.Map.empty; type_structures = ModPath.Map.empty;
  step_layers = ModPath.Map.empty; gen = 0;
  keys = Array.make cache_size Constr.mkProp; gens = Array.make cache_size (-1);
}

let print ~library env access requests =
  let index =
    Environ.fold_constants (fun c _ acc -> CString.Map.add (Constant.to_string c) c acc)
      env CString.Map.empty
  in
  let st = closure_state ~library env access in
  line "STATEMENT REPORT";
  test_fault ();

  List.iter (fun r ->
      let trusted = Option.default "-" r.req_trusted in
      match CString.Map.find_opt r.req_model index with
      | None -> line "statement %s %s %s model-missing 0 0" r.req_name r.req_model trusted
      | Some model ->
        let axioms, flags = closure st (GlobRef.ConstRef model) in
        let axioms = axiom_names axioms and flags = flag_names flags in
        let verdict = match r.req_trusted with
          | None -> "not-requested"
          | Some t ->
            match CString.Map.find_opt t index with
            | None -> "trusted-missing"
            | Some t -> type_verdict env model t
        in
        line "statement %s %s %s %s %d %d" r.req_name r.req_model trusted verdict
          (CString.Set.cardinal axioms) (CString.Set.cardinal flags);
        CString.Set.iter (line "axiom %s %s" r.req_name) axioms;
        CString.Set.iter (line "flag %s %s" r.req_name) flags)
    requests;
  line "END STATEMENT REPORT"

(** {6 The closure, for [rocqchk -compare]} *)

(* The comparator needs the axioms and flags of a constant, not the report's
   text, and it asks for several constants in one run, so it keeps one
   [closure_state] for the run. *)

type closure_state = state

let axioms_and_flags st kn =
  let axioms, flags = closure st (GlobRef.ConstRef kn) in
  let axioms = List.map (fun obj -> name_of obj, obj) (GlobRef.Set_env.elements axioms) in
  let flags =
    List.map (fun (kind, obj) -> kind, name_of obj, obj) (FlagSet.elements flags)
    |> List.stable_sort (fun (k1, n1, _) (k2, n2, _) ->
        let c = String.compare k1 k2 in if Int.equal c 0 then String.compare n1 n2 else c)
  in
  List.stable_sort (fun (a, _) (b, _) -> String.compare a b) axioms, flags
