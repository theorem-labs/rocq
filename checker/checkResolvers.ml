(************************************************************************)
(*         *      The Rocq Prover / The Rocq Development Team           *)
(*  v      *         Copyright INRIA, CNRS and contributors             *)
(* <O___,, * (see version control and CREDITS file for authors & dates) *)
(*   \VV/  **************************************************************)
(*    //   *    This file is distributed under the terms of the         *)
(*         *     GNU Lesser General Public License Version 2.1          *)
(*         *     (see LICENSE file for the text of the license)         *)
(************************************************************************)

open Util
open Names
open Declarations
open Mod_declarations

(** {6 The delta resolvers a library stores }

    [Mod_subst.kn_of_delta] gives a constant or an inductive type the
    canonical name that an [Equiv] entry of a resolver has for its user
    name, or else the one that the nearest module-path entry above it gives
    ([Mod_subst.find_prefix]), and conversion compares canonical names. The
    alias checks justify the entries they read:
    [Mod_checking.check_structure_field] names each constant and inductive
    field of a structure through the structure's resolver and checks it as
    an alias of that name ([Subtyping.check_constant_alias],
    [check_inductive_alias]), and [Mod_checking.check_nested_resolver] does
    the same for the fields of the modules nested in it that are no
    functors. [check_resolvers] judges the entries they do not read, before
    anything reads a resolver of the library, in each resolver that the
    library stores: that of its root, of each module, functor and module
    type, of the type of each functor parameter (owner the bound path), and
    of each [Struct] implementation (owner the module, with the
    implementation's structure). The resolvers in the substitutions of an
    opaque proof are not walked: the proof they give is typed in full
    ([Mod_checking.check_constant_declaration]).

    A key is placed below the owner of its resolver by its labels, through
    the module fields of the owner's structure (a functor's: the structure
    under its parameters) that are no functors.

    Accepted as they are: an [Equiv] entry keyed at a constant or inductive
    field found that way, which the alias checks read; a module-path
    entry of a path to itself, keyed at the owner, at a module found that
    way or at the path of a nested functor or module type, which renames
    nothing (coqc writes them at the path of a nested functor or module
    type, [Modops.strengthen_and_subst_struct]); and an [Inline] hint keyed
    below the owner, which renames nothing ([Mod_subst.kn_of_delta]).

    Refused whatever the target: an [Equiv] key whose stored hash is not its
    name's (a resolver is searched by that hash); a key outside the owner, of
    any kind (an [Inline] hint's key included), whether or not a structure
    declares it (the first soundness point below says why); a module-path key
    at a strict prefix of the owner (a resolver renames below its root only);
    and a resolver whose root is not its owner.

    A module-path entry [K -> V], [V] not [K], keyed at the owner or at a
    module found that way, renames the constant and inductive fields of [K]
    and of the modules in it that are no functors, which the alias checks
    read, and also the names in the functors and module types nested in
    [K], which no alias check reads: a forged [L.Outer2 -> L.Nowhere],
    where [Outer2] holds a module type only, renames nothing that an alias
    check reads. coqc writes such entries for a module alias [K := V] (row
    B9). It is judged by its target as the entries below are, and the third
    point of their soundness below holds for the names it renames in those
    functors and module types.

    Every other key below the owner names no constant or inductive type that
    the environment holds under its user name, nor, for a module path, any
    name below it: a name in the body of a nested functor or in a nested
    module type, a label that no field of a structure has (a constructor's
    or a later inductive type's of a block too), a path that no module is
    at, the path of a nested functor or module type. coqc writes such
    entries:
    [M := F A] copies the entries of [A] below [M.E] for a field [E := X] of
    [F], also at labels that the type of [X] does not declare (with [K := Q]
    in [A], the module-path entry [M.E.K -> Q], whose target has another
    last label); an alias [N2 := N] of an alias [N := M] has [N2.U -> N.U]
    for a module type [U] of [M]; [T with Module F := G] keys the entries of
    the functor [G] below [T.F] (rocq-stdlib 9.2.0 has the first two, in
    FSets and Structures.OrdersEx).

    Such an entry, and a module-path entry [K -> V] keyed at the owner or at
    a module found that way, is accepted when its target is declared: for a
    kernel name, with the label of its key, as a constant, inductive or
    rewrite-rules field at the target's path in a structure of this library
    or of a library of the environment, the body of a functor, a module
    type, a [Struct] implementation and the type of a functor's parameter
    included; for a module path, whatever its last label, as the path of a
    module, a functor or a module type in such a structure, a functor's
    parameter, or the root of this library or of a library of the
    environment. It is refused otherwise. An entry keyed at a rewrite-rules
    field, which no alias check reads, is judged in the same way, and its
    target must be a rewrite-rules field.

    Accepting such an entry is sound because:
    - no check of a declared field reads its key. [Modops.add_structure]
      gives the environment the constant and inductive fields of a module
      and of the modules in it that are no functors, each under its user
      name, and nothing of a functor's body or of a module type, so no
      declaration of the environment has the key, or a name below a
      module-path key, for user name. The alias checks read the entries of
      declared names, and [Mod_subst.kn_of_delta] gives a name the target
      of a module-path entry only when the key is a prefix of the name's
      path. A key below the owner gains no declaration later: a functor is
      applied to a module only after [Subtyping.check_subtypes] has found
      in the module every field of the type of the functor's parameter
      ([Mod_checking.check_mexpr]), so that the body of the functor names
      declared fields of the module only. A key outside the owner could
      gain one: a later library [B] with [Module M := A.N] makes
      [Modops.strengthen_and_subst_module_body]
      ([subst_dom_delta_resolver]) keep an entry's key of [A.N] and move
      the resolver's root to [B.M], so the declared [B.M.I] takes the
      canonical part the entry's target gives it -- an inductive's identity
      moved to a structurally equal block. No file coqc writes holds such a
      key: [Deltamap.add_kn] and [add_mp] (kernel/mod_subst.ml) assert that
      every key is below the resolver's root, and the walk requires that root
      to be the owner ([has_root_delta_resolver], the [Root] refusal below),
      so every key is below the owner. The walk refuses a key outside the
      owner whatever its target (count.ml's W5:outside and W10:outside
      count none in rocq-stdlib V9.2.0, 647 libraries, nor in a grade tree
      of 4,235 libraries);
    - a term leaf that carries the key, or a name below it, is refused as a
      name that the environment does not hold ([Typeops.check_constant] and
      [Inductive.lookup_known_mind_key]);
    - [Subtyping.check_subtypes] binds the path of each functor and module
      type nested in the signature that it compares exactly, with the own
      resolver of the functor or module type that it compares it with
      ([Subtyping.bind_path_exactly]), so no reader reads such a key
      through the resolver of a module that holds the functor or the module
      type. The alias branch of [Modops.strengthen_and_subst_struct] binds
      the own path of a nested functor
      ([Mod_declarations.subst_module_body]) or module type to an empty
      resolver. Without the binding of [check_subtypes], a key below a
      nested functor (rows A2-kn and A2-mp of
      test-suite/misc/rocqchk_resolver_entries.sh) or module type (rows
      B-kn and B-mp) makes rocqchk accept a file in which a module's stored
      type and its implementation differ; with it, rocqchk refuses each of
      them.
    The label of a kernel name's target is the invariant of [Mod_subst]
    that substitution relies on ([Subtyping.same_label]). A module path has
    no such invariant: coqc gives [M.E.K] the target [Q].

    test-suite/misc/rocqchk-resolver-entries/count.ml holds the same rule
    over the values that a file stores, for the tests
    (test-suite/misc/rocqchk_resolver_entries.sh) and for the counts of
    honest libraries: the two change together. *)

type resolver_entry =
  | KnEntry of KerName.t * KerName.t
  | MpEntry of ModPath.t * ModPath.t
  | InlineKey of KerName.t

type unjustified_entry =
  | StoredHash
  | OutsideOwner
  | AboveOwner
  | TargetLabel
  | TargetUndeclared
  | TargetNotRules
  | ModuleTargetUndeclared

type unjustified =
  | Root
  | Entry of resolver_entry * unjustified_entry

exception UnjustifiedEntry of { library : DirPath.t; owner : ModPath.t; why : unjustified }

(* What a library declares, wherever: [names], each constant, inductive and
   rewrite-rules field of a structure, to whether it is a rewrite-rules
   field, the last field of a name; [paths], each module, functor, module
   type and functor parameter, and the library's root ([check_resolvers]
   adds it). *)
type declared = {
  names : bool KerName.Map.t;
  paths : ModPath.Set.t;
}

let rec declared_structure mp struc declared =
  let add declared (l, field) = match field with
    | SFBconst _ | SFBmind _ ->
      { declared with names = KerName.Map.add (KerName.make mp l) false declared.names }
    | SFBrules _ ->
      { declared with names = KerName.Map.add (KerName.make mp l) true declared.names }
    | SFBmodule mb ->
      let mp = MPdot (mp, l) in
      let declared = { declared with paths = ModPath.Set.add mp declared.paths } in
      let declared = declared_signature mp (mod_type mb) declared in
      (match mod_expr mb with
       | Struct (_, struc) -> declared_structure mp struc declared
       | Abstract | Algebraic _ | FullStruct -> declared)
    | SFBmodtype mtb ->
      let mp = MPdot (mp, l) in
      declared_signature mp (mod_type mtb)
        { declared with paths = ModPath.Set.add mp declared.paths }
  in
  List.fold_left add declared struc

and declared_signature mp sign declared = match sign with
  | NoFunctor struc -> declared_structure mp struc declared
  | MoreFunctor (mbid, mtb, body) ->
    let bound = MPbound mbid in
    let declared = { declared with paths = ModPath.Set.add bound declared.paths } in
    declared_signature mp body (declared_signature bound (mod_type mtb) declared)

(* The fields of a structure by label, in its two namespaces
   ([Mod_checking.check_labels]), the first field of a label: [objects], a
   constant, an inductive or a rewrite-rules field, to whether it is a
   rewrite-rules field; [modules], a module that is no functor, to its own
   fields, and a functor or a module type, to [None]. An entry that needs
   them builds them. *)
type fields = {
  objects : bool Id.Map.t Lazy.t;
  modules : fields option Id.Map.t Lazy.t;
}

let rec fields_of struc =
  let first l v map = if Id.Map.mem l map then map else Id.Map.add l v map in
  let add_object map (l, field) = match field with
    | SFBconst _ | SFBmind _ -> first l false map
    | SFBrules _ -> first l true map
    | SFBmodule _ | SFBmodtype _ -> map
  in
  let add_module map (l, field) = match field with
    | SFBmodule mb ->
      let fields = match mod_type mb with
        | NoFunctor struc -> Some (fields_of struc)
        | MoreFunctor _ -> None
      in
      first l fields map
    | SFBmodtype _ -> first l None map
    | SFBconst _ | SFBmind _ | SFBrules _ -> map
  in
  { objects = lazy (List.fold_left add_object Id.Map.empty struc);
    modules = lazy (List.fold_left add_module Id.Map.empty struc) }

type place =
  | Structure of fields (* a structure, through modules that are no functors *)
  | OwnPath (* the path of a functor or of a module type *)
  | Nowhere (* below a functor or a module type, or where no module is *)

let rec place fields = function
  | [] -> Structure fields
  | l :: labels ->
    match Id.Map.find_opt l (Lazy.force fields.modules) with
    | Some (Some fields) -> place fields labels
    | Some None when List.is_empty labels -> OwnPath
    | Some None | None -> Nowhere

(* The labels from [owner] down to [mp], when [mp] is [owner] or below it. *)
let labels_below owner mp =
  let rec below mp labels =
    if ModPath.equal mp owner then Some labels
    else match mp with
      | MPdot (mp, l) -> below mp (l :: labels)
      | MPfile _ | MPbound _ -> None
  in
  below mp []

(* [mb] is the module of the library [library], whose resolvers have the
   entries that its file stores ([Safe_checking.import]), and [env] holds
   the libraries loaded before it. *)
let check_resolvers env library mb =
  (* What the library of [mp] declares, computed when an entry first needs
     it: for this library and a library that the environment holds, its
     root and what its structures declare; nothing, for another library. *)
  let libraries = ref DirPath.Map.empty in
  let declared mp =
    let dp = ModPath.dp mp in
    match DirPath.Map.find_opt dp !libraries with
    | Some index -> index
    | None ->
      let root = MPfile dp in
      let held = { names = KerName.Map.empty; paths = ModPath.Set.singleton root } in
      let index =
        if DirPath.equal dp library then declared_signature root (mod_type mb) held
        else match Environ.lookup_module root env with
          | mb -> declared_signature root (mod_type mb) held
          | exception Not_found -> { names = KerName.Map.empty; paths = ModPath.Set.empty }
      in
      libraries := DirPath.Map.add dp index !libraries;
      index
  in
  (* By the name and not by the stored hash, which a target may have wrong. *)
  let declared_name kn =
    let mp, l = KerName.repr kn in
    KerName.Map.find_opt (KerName.make mp l) (declared mp).names
  in
  let declared_path mp = ModPath.Set.mem mp (declared mp).paths in
  let check_resolver owner struc reso =
    let refuse why = raise (UnjustifiedEntry { library; owner; why }) in
    if not (Mod_subst.has_root_delta_resolver owner reso) then refuse Root;
    let fields = fields_of struc in
    let check_mp key target () =
      let refuse why = refuse (Entry (MpEntry (key, target), why)) in
      let by_target ?(why = TargetUndeclared) () =
        if not (declared_path target) then refuse why
      in
      match labels_below owner key with
      | None ->
        if ModPath.subpath key owner then refuse AboveOwner
        else refuse OutsideOwner
      | Some labels ->
        match place fields labels with
        | Structure _ ->
          if not (ModPath.equal key target) then by_target ~why:ModuleTargetUndeclared ()
        | OwnPath -> if not (ModPath.equal key target) then by_target ()
        | Nowhere -> by_target ()
    in
    let check_kn key target () =
      let refuse why = refuse (Entry (KnEntry (key, target), why)) in
      let mp, l = KerName.repr key in
      if not (Int.equal (KerName.hash key) (KerName.hash (KerName.make mp l))) then
        refuse StoredHash;
      let by_target ~rules =
        if not (Id.equal l (KerName.label target)) then refuse TargetLabel
        else match declared_name target with
          | None -> refuse TargetUndeclared
          | Some is_rules -> if rules && not is_rules then refuse TargetNotRules
      in
      match labels_below owner mp with
      | None -> refuse OutsideOwner
      | Some labels ->
        match place fields labels with
        | Structure fields ->
          (match Id.Map.find_opt l (Lazy.force fields.objects) with
           | Some false -> ()
           | Some true -> by_target ~rules:true
           | None -> by_target ~rules:false)
        | OwnPath | Nowhere -> by_target ~rules:false
    in
    (* An [Inline] hint renames nothing ([Mod_subst.kn_of_delta]), so a key
       below the owner keeps no reader from a declared name. A key outside
       the owner is refused whatever declares it, as [check_kn] refuses a
       kernel name there: the first soundness point of the header says why. *)
    let check_inline key () =
      let refuse why = refuse (Entry (InlineKey key, why)) in
      match labels_below owner (KerName.modpath key) with
      | None -> refuse OutsideOwner
      | Some _ -> ()
    in
    Mod_subst.fold_delta_resolver check_mp check_kn check_inline reso ()
  in
  let rec visit_signature mp sign reso =
    check_resolver mp (Mod_impl.functor_result sign) reso;
    visit_parameters mp sign
  and visit_parameters mp = function
    | NoFunctor struc -> visit_structure mp struc
    | MoreFunctor (mbid, mtb, body) ->
      visit_signature (MPbound mbid) (mod_type mtb) (mod_delta mtb);
      visit_parameters mp body
  and visit_structure mp struc =
    let visit (l, field) = match field with
      | SFBmodule mb -> visit_module (MPdot (mp, l)) mb
      | SFBmodtype mtb -> visit_signature (MPdot (mp, l)) (mod_type mtb) (mod_delta mtb)
      | SFBconst _ | SFBmind _ | SFBrules _ -> ()
    in
    List.iter visit struc
  and visit_module mp mb =
    visit_signature mp (mod_type mb) (mod_delta mb);
    match mod_expr mb with
    | Struct (reso, struc) ->
      check_resolver mp struc reso;
      visit_structure mp struc
    | Abstract | Algebraic _ | FullStruct -> ()
  in
  visit_module (MPfile library) mb
