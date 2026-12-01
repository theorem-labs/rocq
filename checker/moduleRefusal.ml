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
open Names
open Modops

(* The messages of the refusals of a library's modules. A module typing
   error has the words of vernac/himsg.ml, without the terms and the
   universes it carries; each name goes through [CheckNames.quote]; and a
   message is one [str], with no break hint, so that it is printed on one
   line, which dev/ci/forge-check.sh matches. *)

let quote = CheckNames.quote
let kn = CheckNames.quote_kn
let mp p = quote (ModPath.to_string p)
let id l = quote (Id.to_string l)
let library dp = "library " ^ CheckNames.quote_dirpath dp
let mind = CheckNames.mind_parts

let status yes no b =
  "a " ^ (if b then yes else no) ^ " declaration was expected, but a " ^
  (if b then no else yes) ^ " declaration was found"

let mismatch = function
  | InductiveFieldExpected _ -> "an inductive definition is expected"
  | DefinitionFieldExpected -> "a definition is expected"
  | ModuleFieldExpected -> "a module is expected"
  | ModuleTypeFieldExpected -> "a module type is expected"
  | NotConvertibleInductiveField (l, _) -> "types given to " ^ id l ^ " differ"
  | NotConvertibleConstructorField (l, _) -> "types given to constructor " ^ id l ^ " differ"
  | NotConvertibleBodyField _ -> "the body of definitions differs"
  | NotConvertibleTypeField _ -> "the types differ"
  | CumulativeStatusExpected b -> status "cumulative" "non-cumulative" b
  | PolymorphicStatusExpected b -> status "polymorphic" "monomorphic" b
  | TemplateStatusExpected b -> status "template" "non-template" b
  | PrivateStatusExpected p ->
    let status = match p with
      | None -> "non-private"
      | Some true -> "locally private"
      | Some false -> "private"
    in
    "a " ^ status ^ " declaration was expected"
  | NotSameConstructorNamesField _ -> "constructor names differ"
  | NotSameInductiveNameInBlockField (got, expected) ->
    "inductive type names differ: expected " ^ id expected ^ " but found " ^ id got
  | FiniteInductiveFieldExpected kind ->
    let kind = match kind with
      | Declarations.Finite -> "inductive"
      | Declarations.CoFinite -> "coinductive"
      | Declarations.BiFinite -> "non-recursive"
    in
    "type is expected to be " ^ kind
  | InductiveNumbersFieldExpected { got; expected } ->
    "number of inductive types differs: expected " ^ string_of_int expected ^
    " but found " ^ string_of_int got
  | InductiveParams _ -> "parameters differ"
  | InductiveUniformParams { got; expected } ->
    "number of uniform parameters differs: expected " ^ string_of_int expected ^
    " but found " ^ string_of_int got
  | RecordFieldExpected b -> "type is expected " ^ (if b then "" else "not ") ^ "to be a record"
  | RecordProjectionsExpected _ -> "projection names differ"
  | NotEqualInductiveAliases (got, expected) ->
    "aliases to inductive types do not match: expected " ^ mind expected ^
    " but found " ^ mind got
  | IncompatibleUniverses _ -> "the universe constraints are inconsistent"
  | IncompatibleQualities _ -> "the sort qualities are inconsistent"
  | IncompatiblePolymorphism _ ->
    "conversion of polymorphic values generates additional constraints"
  | IncompatibleUnivConstraints _ -> "incompatible polymorphic binders"
  | IncompatibleVariance -> "incompatible variance information"
  | NoRewriteRulesSubtyping -> "subtyping for rewrite rule blocks is not supported"

(* A trace has the innermost submodule first. *)
let rec submodules path = function
  | Submodule l :: trace -> submodules (Id.to_string l :: path) trace
  | ([] | FunctorArgument _ :: _) as trace -> path, trace

let rec within = function
  | [] -> ""
  | FunctorArgument n :: trace -> " of functor argument " ^ string_of_int n ^ within trace
  | Submodule _ :: _ as trace ->
    let path, trace = submodules [] trace in
    " of " ^ quote (String.concat "." path) ^ within trace

let typing_error = function
  | SignatureMismatch (trace, l, why) ->
    let path, trace = submodules [Id.to_string l] trace in
    "signature components for field " ^ quote (String.concat "." path) ^ within trace ^
    " do not match: " ^ mismatch why
  | LabelAlreadyDeclared l -> "the label " ^ id l ^ " is already declared"
  | NotAFunctor -> "application of a non-functor"
  | IsAFunctor p -> mp p ^ " is not expected to be a functor"
  | IncompatibleModuleTypes _ -> "incompatible module types"
  | NotEqualModulePaths (p, p') -> "module " ^ mp p ^ " is not equal to " ^ mp p'
  | NoSuchLabel (l, p) -> "no field named " ^ id l ^ " in " ^ mp p
  | NotAModuleLabel l -> id l ^ " is not the name of a module field"
  | NotAConstant l -> id l ^ " is not a constant"
  | IncorrectWithConstraint (l, _) -> "incorrect constraint for label " ^ id l
  | GenerativeModuleExpected l -> "the module " ^ id l ^ " is not generative"
  | LabelMissing (l, s) -> "the field " ^ id l ^ " is missing in " ^ quote s
  | IncludeRestrictedFunctor p -> "cannot include the functor " ^ mp p

let line s = hov 0 (str ("Error: Module typing error: " ^ s ^ "."))

(* [Modops.ModuleTypingError] outside the check of a library's modules. *)
let typing e = line (typing_error e)

let typing_refused dp entry e =
  let entry = match entry with
    | Some (user, canonical) -> "the entry " ^ kn user ^ " -> " ^ kn canonical ^ " of "
    | None -> "in "
  in
  line (entry ^ library dp ^ ": " ^ typing_error e)

let unknown_module dp p =
  line ("module " ^ mp p ^ " is not in the environment, in " ^ library dp)

let unjustified dp owner why =
  let resolver = "the resolver of " ^ mp owner ^ " in " ^ library dp in
  match why with
  | CheckResolvers.Root -> line (resolver ^ " has a root that is not " ^ mp owner)
  | CheckResolvers.Entry (entry, why) ->
    let key, target = match entry with
      | CheckResolvers.KnEntry (key, target) -> kn key, kn target
      | CheckResolvers.MpEntry (key, target) -> mp key, mp target
    in
    let why = match why with
      | CheckResolvers.StoredHash -> "has a key whose stored hash is not its name's"
      | CheckResolvers.DeclaredOutside ->
        "has a key that is declared outside the resolver's owner"
      | CheckResolvers.OutsideOwner ->
        "has a key outside the resolver's owner"
      | CheckResolvers.AboveOwner ->
        "has a key that is a strict prefix of the resolver's owner"
      | CheckResolvers.TargetLabel ->
        "no alias check reads, and has a target with another label"
      | CheckResolvers.TargetUndeclared ->
        "no alias check reads, and has a target that nothing declares"
      | CheckResolvers.TargetNotRules ->
        "is keyed at a rewrite-rules field, and has a target that is not one"
      | CheckResolvers.ModuleTargetUndeclared -> "has a target that nothing declares"
    in
    line (resolver ^ " has the entry " ^ key ^ " -> " ^ target ^ ", which " ^ why)
