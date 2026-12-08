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
open CheckNames

(* The messages of the refusals of a library's modules. A module typing
   error has the words of vernac/himsg.ml, without the terms and the
   universes it carries; each name goes through [CheckNames.quote]; and a
   message is one [str], with no break hint, so that it is printed on one
   line, which dev/ci/forge-check.sh matches. *)

let mp p = quote (ModPath.to_string p)
let library dp = "library " ^ quote_dirpath dp

let status yes no b =
  "a " ^ (if b then yes else no) ^ " declaration was expected, but a " ^
  (if b then no else yes) ^ " declaration was found"

let mismatch = function
  | InductiveFieldExpected _ -> "an inductive definition is expected"
  | DefinitionFieldExpected -> "a definition is expected"
  | ModuleFieldExpected -> "a module is expected"
  | ModuleTypeFieldExpected -> "a module type is expected"
  | NotConvertibleInductiveField (l, _) -> "types given to " ^ quote_id l ^ " differ"
  | NotConvertibleConstructorField (l, _) -> "types given to constructor " ^ quote_id l ^ " differ"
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
    "inductive type names differ: expected " ^ quote_id expected ^ " but found " ^ quote_id got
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
    "aliases to inductive types do not match: expected " ^ mind_parts expected ^
    " but found " ^ mind_parts got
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
  | LabelAlreadyDeclared l -> "the label " ^ quote_id l ^ " is already declared"
  | NotAFunctor -> "application of a non-functor"
  | IsAFunctor p -> mp p ^ " is not expected to be a functor"
  | IncompatibleModuleTypes _ -> "incompatible module types"
  | NotEqualModulePaths (p, p') -> "module " ^ mp p ^ " is not equal to " ^ mp p'
  | NoSuchLabel (l, p) -> "no field named " ^ quote_id l ^ " in " ^ mp p
  | NotAModuleLabel l -> quote_id l ^ " is not the name of a module field"
  | NotAConstant l -> quote_id l ^ " is not a constant"
  | IncorrectWithConstraint (l, _) -> "incorrect constraint for label " ^ quote_id l
  | GenerativeModuleExpected l -> "the module " ^ quote_id l ^ " is not generative"
  | LabelMissing (l, s) -> "the field " ^ quote_id l ^ " is missing in " ^ quote s
  | IncludeRestrictedFunctor p -> "cannot include the functor " ^ mp p

let line s = hov 0 (str ("Error: Module typing error: " ^ s ^ "."))

(* [Modops.ModuleTypingError] outside the check of a library's modules. *)
let typing e = line (typing_error e)

let typing_refused dp entry e =
  let entry = match entry with
    | Some (user, canonical) -> "the entry " ^ quote_kn user ^ " -> " ^ quote_kn canonical ^ " of "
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
    let descr = match entry with
      | CheckResolvers.KnEntry (key, target) -> "the entry " ^ quote_kn key ^ " -> " ^ quote_kn target
      | CheckResolvers.MpEntry (key, target) -> "the entry " ^ mp key ^ " -> " ^ mp target
      | CheckResolvers.InlineKey key -> "the Inline hint " ^ quote_kn key
    in
    let why = match why with
      | CheckResolvers.StoredHash -> "has a key whose stored hash is not its name's"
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
    line (resolver ^ " has " ^ descr ^ ", which " ^ why)
