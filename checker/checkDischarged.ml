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
open Constr
open Declarations
open Environ
open CheckDischargedKeys
open CheckDischargedMemo

module RelDecl = Context.Rel.Declaration
module NamedDecl = Context.Named.Declaration

(** {6 Checking an opaque body discharged from sections}

    Discharging a section turns each use of a section definition [c] into
    [c x1 .. xn], the discharged [c] applied to the section variables, which
    are Rels of the block of binders that cooking puts in front of the body.
    The lazy machine (kernel/cClosure.ml) keeps the value of a constant once
    per conversion, but [c xs] beta-reduces that value into a new closure at
    each occurrence, so the reduction of one occurrence is never shared with
    another. Inside the section, where coqc checks the body at Qed, the
    section variables are variables of the environment ([Var]), and [c] is
    a constant with no argument whose section hypotheses are those
    variables, reduced once. A chain of section definitions that each read
    the previous one twice makes the check of the discharged body
    exponential.

    So the body is checked here in that section form ([prepare]): each
    variable of the named block ([split]) becomes a variable of the
    environment, and each such [c xs] a fresh constant [c'] with no
    argument, whose section hypotheses are the variables of [xs] and whose
    value is [c]'s body at [xs]; each [c xs rest] of the body and of the
    statement becomes [c' rest]. The lazy machine keeps the value of [c']
    as it keeps any constant's, so [c'] is reduced once per conversion, as
    [c] is inside the section.

    The named block is the assumptions of the block before the first one
    whose type mentions a local definition of the block, a section [Let]
    ([split]). The local definitions, and the assumptions from that one on,
    stay binders of the rewritten body, in their order, so the stock check
    types them as it types the cooked body. The statement substitutes the
    [Let]s ([Cooking.abstract_as_type]) and the body keeps them as let-ins,
    whose typing substitutes their values in the type of what follows
    ([Typeops.execute] of LetIn), so the stock check compares a [Let]'s
    value with itself, or its Rel with itself, where it compares the
    statement with the type of the body, and the rewritten check does the
    same. A [Let] as a variable of the environment would meet its value
    there; so would an assumption named with the values substituted in its
    type, where the body uses it at a type that holds the [Let]'s Rel; and
    conversion reduces the value, by match and fixpoint reduction too,
    before it unfolds the variable or the Rel ([Conversion.eqappr]), which
    can take far longer than the whole stock check.

    Such a [c xs], a key, is a section constant applied first to as many
    variables of the named block as the cookings of this body apply it to
    ([CheckDischargedKeys.head]), and it is bound only if [c] occurs
    in no term that the check reads and that is not rewritten
    ([CheckDischargedKeys.find_keys]). Where conversion meets one constant
    on both sides, as in [c xs] against [c ts], it compares [xs] with [ts]
    first and stops there when they are convertible ([Conversion]:
    [conv_table_key], then [convert_stacks]). Against [c'] it unfolds one
    of the two instead, and then possibly a constant in its value, whose
    reduction the stock check never does and which can take far longer than
    the whole stock check. Cooking applies [c] to the same variables at
    each of its occurrences, so in the rewritten terms [c'] only meets
    [c']. Nothing here checks that: a body that applies [c] to other
    variables elsewhere gets one constant for each, which can make the
    check slower but changes no verdict
    ([CheckDischargedKeys.key_values]). A global constant can occur in
    other forms, as in [g n] against [g (0 + n)], so it is never a key; and
    the terms that are not rewritten, such as the named block or the type
    of a section lemma, hold [c xs] as it is.

    The binding pays where the value of a key holds keys: the stock check
    puts each of them in a new closure wherever it unfolds the key, so a
    chain of K section definitions, each holding the one before it twice,
    is reduced about 2^K times, and once each with the binding. Where no
    value holds keys twice, nothing doubles: the binding shares only the
    reduction of a key's value between the places where one conversion
    unfolds it, and that has cost more than it saved. On r188's release
    tree, a grade tree of 4,178 libraries, a
    version of this check that bound keys whether or not they formed a
    chain checked the 939 proofs with one key in 78.6 s, with their key
    search and rewritten checks, where the stock check took 66.1 s; those
    with 2 to 4 keys took 25.9 s against 23.6 s, and those with 5 to 19
    keys 4.6 s against 4.0 s. So the keys are bound only when they form a
    chain, the value of one of them holding keys at least twice, counted as
    [CheckDischargedKeys.chain_gate] counts them (the chain gate, decided
    before any key's value is unfolded); else the stock check runs.

    This check types the pieces apart, where the stock check types the
    whole cooked body with one [HConstr.of_constr] ([Typeops.infer]). That
    [of_constr] gives a [Const], [Ind] or [Construct] leaf the earlier
    entry of its hash that [HConstr.eq_leaf] identifies with it
    ([HConstr.nonrel_leaf]). [eq_leaf] compares both name parts and the
    universe instance, so each leaf is typed as it is. This
    check types the named block ([Typeops.infer_type] in [prepare]), each
    key [c xs] ([find_keys]) and the rewritten body, each with an
    [of_constr] of its own, and compares the domains of the named block
    with the statement, and binds the keys, with the terms as they are. The
    leaf gate ([leaf_gate]), once
    [find_keys] has passed the chain gate (a body with no chain pays
    nothing for it), falls back unless, among the leaves of the cooked body
    (the named block included), of the statement, and of the declarations
    of the inductives that their matches read, no two constants have one
    user name and two canonical names, no two inductives or constructors
    have one user mutual inductive and two canonical ones, and no constant
    names the module path of the keys' constants (so no leaf has the user
    or the canonical name of a [c']). The stock check refuses
    a body with such a pair of names: [Typeops.check_constant] and
    [checked_mind_specif] compare the canonical name of each leaf that it
    types with the one that the environment gives its user name, and two
    canonical names of one user name are not both that one.

    The claim: with no pair of leaves among the cooked body, the
    statement, the named block, the declarations of the inductives that
    their matches read (their parameters, arity contexts and constructor
    contexts, and the inductive of each match; the gate reads more of them,
    see [leaf_gate]) and every fresh [c'] that
    [HConstr.eq_leaf] identifies but [Constr.equal] does not, the stock
    check's single [of_constr] and the typing of the pieces see the same
    terms. [eq_leaf] identifies no such pair, so the claim
    holds of every term. Why:
    - [of_constr] enters a term that is not a subterm of the body only at
      a [Case], where [of_constr_aux] builds the contexts of the return
      clause and of the branches from the inductive's declaration in the
      environment ([Inductive.lookup_known_mind_specif],
      [Inductive.expand_arity] of the case info's inductive, and
      [Inductive.expand_branch_contexts]), and pushes those contexts with
      [of_constr]. The gate reads those declarations. [Fix] and [CoFix]
      push their own types, [Proj] only hashconses its name, primitive
      integers, floats and strings are leaves, and an [Array] holds only
      subterms and an instance; instances are hashconsed exactly,
      [push_assum], [push_letin] and [push_unknown_rel] only number binders
      by entries already made, and typing builds the inductive of a match
      from its case info outside the table ([HConstr.of_kind_nohashcons]).
    - [of_constr] changes a term only where it replaces a node by an
      earlier entry of its table. A leaf goes by [nonrel_leaf], which looks
      it up by the hash of its user name ([hash_kind]) and keeps the entry
      that [eq_leaf] identifies with it. [eq_leaf] identifies two [Var]s by
      [Id.equal], and two [Const]s (or [Ind]s, or [Construct]s) when both
      parts of their names are equal ([Constant.UserOrd.equal] and
      [Constant.CanOrd.equal], through [KerName.equal]) and their instances
      are [UVars.Instance.equal]. [KerName.equal] returns false for two names
      whose stored hashes are both non-negative and differ, and otherwise
      compares the structure, the label and the module path, alone
      (kernel/names.ml); so the entry [eq_leaf] identifies has the same user
      and canonical structure and the same instance as the leaf, and the
      replacement changes no term, except where one of two stored hashes, of
      the user or of the canonical part, is negative: then the leaf takes the
      earlier entry's stored hash (the environment's maps, [Cmap_env] and
      [Mindmap_env], bucket a name by the stored hash of its user part), and
      the gate falls back on that pair ([same_name] on both parts, below).
      [Constr.equal] compares the canonical parts of a name only, so every
      pair [eq_leaf] identifies [Constr.equal] identifies too. The pairs
      [eq_leaf] keeps apart that [Constr.equal] would merge are two names
      with one canonical structure but different user parts ([B.x] and [A.x]
      of canonical [A.x], as an [Include] writes them), told apart by the
      user part, and two names of one structure whose stored hashes are both
      non-negative and differ, told apart by [KerName.equal]'s hash; keeping
      either pair apart only shares less. The gate falls back on a body whose
      leaves hold one user name by structure that is not the same by
      structure and stored hash ([same_name]), or one user name with two
      canonical names, so that this check and the stock check (which compares
      each leaf's canonical name with the one the environment gives its user
      name) treat such names alike.
    - Any other node goes by [raw_equal]: the same binder uid for a [Rel],
      and [Constr.hasheq_kind] on its kind, whose subterms are earlier
      entries compared physically and whose other data [of_constr_aux]
      first hashconses in global tables whose equality is exact: names
      compare their user and their canonical parts, a case info its
      inductive, parameters, constructor arities and style (every field
      that typing reads), a binder annotation its name and relevance, an
      instance its levels; sorts and identifiers are hashconsed as they
      are, and the relevance of a [Proj] or of a [Case]'s return clause is
      compared physically, unshared, which only shares less. An integer is
      compared physically (it is unboxed), a string by [Pstring.equal], and
      a float by [Float64.equal], which identifies every NaN: the kernel
      computes with floats through [Float64], which maps every NaN to one
      value ([Float64.to_float]), has one NaN class ([classify]) and orders
      NaNs as equal ([total_compare]). So a NaN shared with another changes
      no step. A [Rel] keeps its index; its uid names its binder by the
      binder's type, or value and type ([push_assum], [push_letin]), and
      changes no term. So such a node is replaced by one built from the
      same entries with the same data: the same term.
    - [Typeops.execute] keeps the type of each node of more than one
      occurrence in a table made for each call and keyed by those entries
      ([HConstr.Tbl.find_opt] with [equal]): it gives an entry the type
      that typing it computes, that of the same term in the same binders.
      No two calls share it, so neither do the stock check and this one,
      nor the pieces.
    So each [of_constr], the stock check's of the cooked body and this
    check's of the named block, of each [c xs] and of the rewritten body
    (whose other leaves are the variables of the named block, compared by
    [Id.equal], and the [c'], whose names no other leaf has), types its
    term as it is; [prepare] says why the pieces, typed as they are, are
    accepted only where the cooked body, typed as it is, is.

    The keys' constants live in a module path that holds 16 bytes of
    /dev/urandom, read once per process ([key_path]); without them, every
    body takes the stock check. A .vo file can name any module path. The
    stock check compares the canonical name of every leaf with the one that
    the environment gives its user name, and the environment's canonical
    names come from the delta resolvers of .vo files. Such a name in
    the body of a global constant, which this check does not read, can
    meet a [c'] where conversion unfolds that constant, and conversion
    compares two constants by their canonical names. With the random
    module path, a .vo file names a [c'] only by guessing 128 bits: for q
    distinct guessed paths in one input, the chance that one is the path is
    at most min(1, q / 2^128), the bytes being uniform and independent of
    the input; the gate still refuses a leaf that names it. When no input
    names the path, no output, error or verdict depends on these bytes: no
    message holds the name of a key's constant (an error of the rewritten
    check falls back), and the test-only trace names the constant checked.

    The steps, in order:
    - [check]: the early exits listed there;
    - [peel]: the block, the first binders of the body;
    - [split]: the named block, and the body under it;
    - [CheckDischargedKeys.has_key]: for a body with no key that can be
      bound, the stock check runs;
    - [Typeops.infer_type] types the named block in one pass, then
      [statement_in_block] compares each domain of the statement with its
      variable and gives the statement under the named block;
    - [CheckDischargedKeys.find_keys]: if they form a chain, the keys to
      bind, each with its value and type, within a budget of work; on a
      native cast in the body or the statement under the named block it
      falls back before the chain gate ([Native_cast]; [prepare] says why);
    - [leaf_gate]: the leaves of the cooked body, of the statement and of
      the inductive declarations that their matches read, within its own
      copy of the budget;
    - [prepare]: the named block and the keys' constants, in the
      environment, and [subst] rewrites the body and the statement with
      them;
    - test only, [put_back_check]: [put_back] gives back, from what the
      rewritten check reads, the body and the statement under the named
      block, the types of the named block, and each key's value and type,
      and [unsplit] gives back the cooked body from the named block and
      the body under it; and the stock check's own [HConstr.of_constr] of
      the cooked body, in its environment, must give back a term that
      [Constr.equal] finds equal to it (canonical names), the HConstr
      cross-check of what the leaf gate admitted;
    - [check]: [stock], the stock check that [Mod_checking] passes in, runs
      on the rewritten body and statement, in the environment that holds the
      named block and the constants.

    When that does not accept, [stock] runs on the cooked body instead, and
    its verdict and error stand: a shape that this check does not expect, a
    native cast in the body or the statement under the named block, a
    refusal of the rewritten body, and any exception but an interrupt or
    memory exhausted all fall back. So this check refuses nothing itself,
    but the test-only put-back assertion, and the verdicts are the stock
    check's as long as the stock check accepts the cooked body whenever it
    accepts the rewritten one ([prepare] says why it does). The comment of
    each function says why it keeps that. *)

(* An interrupt or memory exhausted ends this check as it would end the
   stock check. Any other exception here, Stack_overflow included, runs the
   stock check. *)
let falls_back = function
  | Sys.Break | Out_of_memory -> false
  | _ -> true

let attempt f = try Some (f ()) with e when falls_back e -> None

(* The try must leave nothing of itself in rocqchk's output: what rocqchk
   prints while it checks a file must be what rocqchk without the try
   prints. The try types terms ([prepare], and the stock check of the
   rewritten body under the named block), and typing prints: a compiled
   cast whose two types are not syntactically equal warns each time it is
   typed ("Native compiler is disabled, falling back to VM conversion
   test.", [Nativeconv.native_conv_gen]; "Bytecode compiler failed,"
   [Vconv.vm_conv_gen], when the compiler raises). A warning of the try
   would be a line the base does not print, and a try that accepted in
   silence where the base speaks would drop a line.

   So [accepted_silently f] runs the try with the error formatter's output
   function swapped, and the try counts as accepted only when it accepted
   and wrote nothing. What it wrote is dropped: without the try nothing of
   it is written at all.

   What the swap catches. rocqchk prints feedback with one console listener
   on [Format.err_formatter] ([Coqchk_main.init_with_argv]), which writes
   every message there with at least a newline, and [CWarnings.warn] ends
   in [Feedback.msg_warning]. The formatter's newline, blank and indent
   functions write through its output function, so swapping that one
   function holds back the whole of a message; [CheckWorkers.hold_on]
   swaps the same formatter the same way, for the same reason.

   Why a try that accepts in silence stands for a stock check that prints
   nothing. That is the case to argue, since it is the one where [stock]
   does not run, so a line it would print would be lost; an abandoned try
   needs no argument of its own, because its text is dropped and [stock]
   then prints the base's lines, with the one exception named at the end of
   this comment.

   A cast prints where its conversion does not answer at once. The native
   compiler is off in rocqchk ([Coqchk_main]), so a [NATIVEcast] warns
   whenever [leq_constr_univs] does not accept its two types
   ([Nativeconv.native_conv]), and a compiled cast of either kind can also
   warn by the compiler raising, since the native one falls back to the VM's
   conversion ([Nativeconv.native_conv_gen], [Vconv.vm_conv_gen]), which no
   comparison of types decides. The try types no native cast of the body
   under the named block: [CheckDischargedKeys.find_keys] falls back on
   each ([Native_cast]) before the try has typed anything but the named
   block ([prepare] says why), and on each of the statement under it too,
   which the try does not type (below). For the compiler raising,
   [CheckDischargedKeys.cast_gate] carries the step: it falls back, with the
   VM on, for every VM cast of the body that can reach a key, so a cast the
   try types holds no [c'] once rewritten, and the compiled conversion runs
   on it as on the cooked one (its comment). That conversion runs only where
   [leq_constr_univs] does not accept the two types ([Vconv.vm_conv]), and
   two premises make the stock check run it only where the try does; neither
   is injectivity, which gives only that equal images come from equal cooked
   terms. The first is [prepare]'s and its comment states it; the second is
   [subst]'s, and so does its own:
   - the type the try infers for a cast's term is the image of the type the
     stock check infers for it, which is what makes the comparison the try
     makes the image of the comparison the stock check makes, one side of it
     being inferred rather than a subterm of the body ([Typeops.check_cast]).
     [prepare] argues that the verdicts correspond, and the types do so for
     the same reasons it gives there: a named variable's declaration is the
     image of its Rel's type, and a key's constant has for its type the image
     of the type inferred for the key in the block
     ([CheckDischargedKeys]'s [key_term]);
   - what [subst] leaves alone, which is what makes [leq_constr_univs] accept
     two cooked types wherever it accepts their images.
   A key is a section constant applied to variables of the block, so a key
   occurrence holds no cast of its own, and the try types the casts of the
   body under the named block, all of them VM or default casts, in the
   image of that body. Those of the named block's own variable types it
   types as they stand, under the re-indexing of Rels that [split] makes,
   which is injective and touches no sort either ([prepare] types the block
   as a product), and it compares a native one as the stock check does:
   each assumption before a named variable is named too ([split]), so the
   binders that the stock check has above a named variable's type and the
   try does not are section [Let]s, which in the closure that
   [Nativeconv.native_conv] makes are let-ins, and conversion reduces those
   before it compares. So the try warns at those exactly where the stock
   check does. The
   statement is not typed by the try at all: [statement_in_block] only
   converts it, and the comparison [stock] makes against it is the image of
   the comparison the cooked check makes.

   The swap is this process's own: rocqchk runs no thread, its one signal
   handler only writes to a pipe, or outside a worker sets a flag
   ([CheckWorkers]), and each try restores the functions it found on every
   exit from its capture, an exception included, outside a window that
   [Util.protect_state] leaves open ([accepted_silently] says which), so it
   nests inside [CheckWorkers.hold_on]'s swap of the same formatter
   ([CheckLibrary]'s walk). [stock] of the cooked
   body runs after this returns ([check]), outside the swap. The test-only
   trace prints after the decision, outside the swap. [put_back_check] makes
   no message of its own: a difference is an anomaly, which the exception
   branch below re-raises with the formatter put back; under hconstr its
   [HConstr.of_constr] does print, inside the swap, which abandons the try
   and loses nothing, since the stock check prints its own.

   The exception, which this check does not close: the bytecode
   compiler refusing a body for size prints [warn_compile_error]
   ([Vmbytegen]) and [Vmsymtable.slot_for_getglobal] still caches the slot,
   so a try that is the first to compile such a global holds that line back
   and nothing prints it again. [Vmerrors] gives the two refusals and their
   limits, and a forged file reaches one: a .vo whose inductive is widened
   to more than 16,777,216 constant constructors. *)
(* Holding the try's output back is sound only where the try's copy of a
   message is not the only one the run would ever print, and a debug component
   can break that. A component that prints while a term is typed does not: the
   try is abandoned for printing, and the stock check of the cooked body
   prints its own copies, as a run without the try does. The VM does. Where a
   conversion of the try is the first to evaluate a global, its compilation
   prints under the components vmbytecode ([Vmbytegen]), vmlambda ([Vmlambda])
   and vmznative ([Vmznative.pin_of_body], which
   [Vmbytegen.compile_constant_body] calls), and
   [Vmsymtable.slot_for_getglobal] caches the slot it built, so the stock
   check skips that compilation and prints nothing in its place: the try's
   held-back lines would be the only ones the run ever made.

   So the try runs only while every entry that is on is one of these, none of
   which prints inside work that is cached across the try and the stock check:
   - hconstr prints after each [HConstr.of_constr] (kernel/hConstr.ml), whose
     tables are made per call, so the stock check prints its own;
   - hcons prints the term table's statistics after each [Constr.hcons]
     (kernel/constr.ml), which the typing path does not call;
   - checker-workers prints the walk's scheduling ([CheckWorkers]) and
     checker-summary the step count of the final environment summary
     ([Mod_impl], which [Check_stat] reads), neither inside a body's check;
   - misc (lib/cDebug.ml) prints the load path and the detail of a final
     error;
   - native-compiler ([Nativecode]) prints nothing here at all, since rocqchk
     turns the native compiler off ([Coqchk_main],
     Safe_typing.set_native_compiler false);
   - backtrace is no component of the map at all, and prints nothing: it
     reports whether backtraces are recorded, which [OCAMLRUNPARAM=b] sets
     too.
   Every other entry turns the try off, the three VM components above and any
   component added later, so this stays an argument about the entries this
   file has read rather than a promise about the ones it has not.

   [CDebug] exports no lookup of a component by its name (some of the flags
   themselves are exported, as [Vmbytegen.dump_bytecode_flag] and
   [Vmlambda.dump_lambda_flag] are, and vmznative's is not), so this reads
   [CDebug.get_flags]. That string is "all" or "-all", then "backtrace" or
   "-backtrace", then each registered component by its name or its name with
   a "-" before it: its own documentation gives the first and the components,
   and [CDebug.get_flags] itself gives the order, backtrace included. So
   [-debug] and [-d all], which call [CDebug.set_debug_all], turn the try off
   at the "all" entry
   before any component is read, and a run that names one VM component turns
   it off at that name. The flags are set once, in [Coqchk_main]'s argument
   parsing and before any body is checked, so this is read once. *)
let keeps_the_try =
  ["backtrace"; "checker-summary"; "checker-workers"; "hcons"; "hconstr"; "misc"; "native-compiler"]

let vouched_entry_only = lazy
  (not
     (List.exists
        (fun s -> not (String.equal s "") && s.[0] <> '-'
                  && not (List.exists (String.equal s) keeps_the_try))
        (String.split_on_char ',' (CDebug.get_flags ()))))

(* Test only: ROCQCHK_CAPTURE_RAISE makes [accepted_silently] raise, or
   write, at a point of its capture, so that a test can end the capture at
   each point on purpose, with no timing, as ROCQCHK_WORKER_RELEASE_AT opens
   each race window of [CheckWorkers]. Nothing else can: rocqchk never calls
   [Sys.catch_break], so an interrupt kills it, its one signal handler raises
   nothing, and memory exhausted or a stack overflow arrive where they
   arrive.

   The value is a comma-separated list of <point>:<kind> entries. The
   points, in the order the capture meets them: entry (right after the
   output functions are swapped), try (the start of the try, inside its
   capture), tried (after the try, before the flush), flush (inside the
   flush's capture, before the flush call) and exit (after the flush, the
   capture's last act). The kinds: break raises [Sys.Break], oom raises
   [Out_of_memory], failure raises [Failure "rocqchk capture test: <point>"],
   and print, at try alone, writes "rocqchk capture test: try" to
   [Format.err_formatter] with no flush and raises nothing. At each point the
   entries that name it act in their order. An entry that names no point or
   kind of these, or print at another point, does nothing: a name is matched
   as it is written, with no trimming and no case folding.

   No kind makes [accepted_silently] true: each one raises out of it, or
   writes, which makes the try count as not accepted. So where an entry
   acts, a run ends with the exception, or falls back to the stock check
   where the try wrote, and never accepts a body that the stock check
   refuses. At try the switch stands for an exception that leaves [shared]
   ([check]): [Sys.Break], which rocqchk itself never raises, memory
   exhausted, or the cross-check's anomaly; a [Failure] of the try's own
   typing falls back inside [attempt] and never reaches the capture. Read
   once, when this module loads, as ROCQCHK_COOK_CROSS_CHECK is
   ([cross_check_on]); unset or empty, each point costs a call that tests
   an empty list, and the switch changes no output, verdict or exit
   status. *)
type capture_point = At_entry | At_try | At_tried | At_flush | At_exit

type capture_kind = Raise_break | Raise_oom | Raise_failure | Print

let capture_points =
  ["entry", At_entry; "try", At_try; "tried", At_tried; "flush", At_flush; "exit", At_exit]

let capture_kinds =
  ["break", Raise_break; "oom", Raise_oom; "failure", Raise_failure; "print", Print]

let parse_capture_raise = function
  | None -> []
  | Some s ->
    List.filter_map (fun entry ->
        match String.split_on_char ':' entry with
        | [p; k] ->
          begin match List.assoc_opt p capture_points, List.assoc_opt k capture_kinds with
            | Some p, Some Print when p <> At_try -> None
            | Some p, Some k -> Some (p, k)
            | _ -> None
          end
        | _ -> None)
      (String.split_on_char ',' s)

let capture_raise = parse_capture_raise (Sys.getenv_opt "ROCQCHK_CAPTURE_RAISE")

(* Never inlined, so that a backtrace names it as the raise of the switch. *)
let[@inline never] capture_act p k =
  let text = "rocqchk capture test: " ^ fst (List.find (fun (_, q) -> q = p) capture_points) in
  match k with
  | Raise_break -> raise Sys.Break
  | Raise_oom -> raise Out_of_memory
  | Raise_failure -> raise (Failure text)
  | Print -> Format.pp_print_string Format.err_formatter text

let capture_test_at p = match capture_raise with
  | [] -> ()
  | l -> List.iter (fun (q, k) -> if q = p then capture_act p k) l

let accepted_silently f =
  let said = ref false in
  let ppf = Format.err_formatter in
  let flushed = ref false in
  let () = Format.pp_print_flush ppf () in
  (* The capture runs through [Util.protect_state]. [freeze] reads the
     output functions that the capture finds and changes nothing. The scope
     swaps them as its first act, so an exception that arrives before the
     scope starts leaves nothing swapped; it runs the try, then flushes the
     formatter while it is still swapped, since a message the try left
     pending is its own, and counts. [unfreeze] restores the functions
     [freeze] read on every exit from the scope, an exception included,
     since a formatter left swapped would swallow the rest of the run, the
     fatal error included. Where the scope's flush did not complete,
     [unfreeze] first flushes while still swapped, so that text the try left
     pending is dropped rather than written through the functions it
     restores. It drops any exception of that flush, since the capture then
     ends with an exception anyway (the one that leaves the scope, or the
     try's or the scope's flush's, which is raised again below), and so it
     raises nothing of its own.

     [Util.protect_state] blocks none of the asynchronous exceptions that can
     reach rocqchk (memory exhausted, a stack overflow): where clib/dune
     selects clib/memprof_coq.std.ml, without the optional package
     memprof-limits, it is [Fun.protect], and where it selects
     clib/memprof_coq.memprof.ml it is [Memprof_limits.Masking.with_resource],
     whose masking covers only the interrupts that memprof-limits' own
     callbacks raise (its documentation, "Limitations"). So a window stays
     open in either build. Where it is [Fun.protect] (OCaml's fun.ml), an
     asynchronous exception that arrives after the scope has ended, by a
     return or a raise, and before [unfreeze] runs leaves as itself, and one
     that arrives in [unfreeze] outside its handler, at the call that
     restores the functions, leaves as [Fun.Finally_raised]; either way the
     functions can stay swapped. ROCQCHK_CAPTURE_RAISE has no point there.

     The try's own exception is what the run reports: the flush's is dropped
     on that path, because what it would have attributed is one line of a
     run that is ending anyway. An exception from the flush where the try
     returned is re-raised instead. Both go through [Exninfo], as
     [CheckLibrary] re-raises [Sys.Break], which carries the info of the
     raise and, where recording was turned on through
     [Exninfo.record_backtrace], the raw backtrace too: that is [-d backtrace]
     ([CDebug.set_flags]), which [keeps_the_try] vouches for, and [-debug] or
     [-d all], which turn the try off. [-d misc] calls
     [Printexc.record_backtrace] itself ([Coqchk_main]), which [Exninfo] does
     not see, so [-d misc] by itself keeps the info alone. *)
  let freeze () = Format.pp_get_formatter_output_functions ppf () in
  let unfreeze (out, flush) =
    if not !flushed then (try Format.pp_print_flush ppf () with _ -> ());
    Format.pp_set_formatter_output_functions ppf out flush
  in
  let ran, flush_result = Util.protect_state ~freeze ~unfreeze ~scope:(fun () ->
      Format.pp_set_formatter_output_functions ppf
        (fun _ _ len -> if len > 0 then said := true) ignore;
      capture_test_at At_entry;
      let ran = match capture_test_at At_try; f () with
        | v -> Ok v
        | exception e -> Error (Exninfo.capture e)
      in
      capture_test_at At_tried;
      let flush_result = match capture_test_at At_flush; Format.pp_print_flush ppf () with
        | () -> flushed := true; Ok ()
        | exception e -> Error (Exninfo.capture e)
      in
      capture_test_at At_exit;
      ran, flush_result)
  in
  match ran, flush_result with
  | Error e, _ -> Exninfo.iraise e
  | Ok _, Error e -> Exninfo.iraise e
  | Ok accepted, Ok () -> accepted && not !said

(* [env_flag var]: whether the environment variable [var] is set to a
   non-empty value, as [CheckLibrary.cook_cross_check_on] reads
   ROCQCHK_COOK_CROSS_CHECK. *)
let env_flag var = match Sys.getenv_opt var with
  | None | Some "" -> false
  | Some _ -> true

(* Test only: with ROCQCHK_COOK_CROSS_CHECK set, [put_back_check] runs on
   each body that this check rewrites. *)
let cross_check_on = env_flag "ROCQCHK_COOK_CROSS_CHECK"

(* Test only: with ROCQCHK_DISCHARGED_TRACE set, [check] prints to stderr,
   for each opaque body, which check decided it: "rocqchk: the rewritten
   check accepted <constant>", or "rocqchk: the stock check ran for
   <constant>", followed by " (the leaf gate)" when a leaf clash
   ([Leaf_clash]) made it fall back, or by " (a native cast)" when a native
   cast in the body or the statement under the named block ([Native_cast])
   did. A variable of its own: the test suite sets
   ROCQCHK_COOK_CROSS_CHECK for every test, and some tests compare
   rocqchk's whole output with a fixed one. Unset, this check prints
   nothing. *)
let trace_on = env_flag "ROCQCHK_DISCHARGED_TRACE"

(* The swap catches what the try writes through [Format.err_formatter], and
   nothing else. Two switches write a record of the try's own VM work past
   that formatter, each by a route of its own, so with either of them on
   this check runs the stock check at once, as it does for a debug
   component it does not vouch for:
   - ROCQ_VM_BINNUM_STATS ([Vmbinnum]): the bytecode machine's counters keep
     an abandoned try's calls, and each process prints them through
     [Printf.eprintf] after its checking has ended - the main process from
     [Vmbinnum]'s at_exit, and a worker from the [Vmbinnum.print_stats] it
     calls itself before [Unix._exit], its at_exit being the main process's
     ([CheckWorkers]) - so an abandoned try's calls would be counted once
     more than the base counts them. Read as [Vmbinnum.stats_level] reads
     it, where unset and "0" are off, and where every other value but "1"
     and "2" stops the process before this is read.
   - ROCQ_VMZNATIVE_DUMP ([Vmznative]): the file it names takes a line for
     each body that reaches [Vmznative.pin_of_body] and encodes (a
     universe-polymorphic body, and one whose entry function BINNUM already
     binds, never reach it: [Vmbytegen]'s gate before the call), written
     while the body is compiled and straight to a channel of its own, so the
     swap around the try catches none of it and the rule that a try which
     wrote anything is abandoned cannot see such a line. No case is known
     where the try writes one the
     stock check does not: the keys' constants carry no code, so the VM sets
     them as values rather than compiling them
     ([Vmsymtable.slot_for_getglobal]), [Native_cast] drops the try for
     every native cast of the roots, and the cast gate, with the VM on, for
     every VM cast that can reach a key, so the VM meets the globals
     it meets without the try, and a slot one of them compiled is cached for
     the stock check that follows. This exit is that precaution rather than
     a known difference, and it costs the fast path only under a switch no
     grader sets. Read as [Vmznative.dump_channel] reads it, where only
     unset is off: it passes whatever name is set, the empty one included,
     to [open_out_gen], which raises on that one when the dump is first
     reached.
   Two other switches of the VM, and one counter, are left out on purpose:
   ROCQ_VM_BINNUM selects which routines run and ROCQ_VM_INLINE what is
   compiled again, and each prints only an error on a bad value, when its
   module is initialised and before any body is checked;
   [Vmsymtable.compiled_again] is a counter that nothing outside its own
   file and a unit test reads. [-profile] is left out
   too: it records this checker's own spans, which differ with the fast path
   whether or not the VM runs, so it is a timing record rather than output.
   [-m] is left out for the same reason: the try allocates, and that number
   is a measurement of this run rather than its output. *)
let binnum_stats_on = match Sys.getenv_opt "ROCQ_VM_BINNUM_STATS" with
  | None | Some "0" -> false
  | Some _ -> true

let znative_dump_on = Option.has_some (Sys.getenv_opt "ROCQ_VMZNATIVE_DUMP")

let vm_writes_outside_capture = binnum_stats_on || znative_dump_on

(* [peel n body]: the block, the first [n] binders of the body, as cooking
   puts it there ([Cooking.abstract_as_body]: [it_mkLambda_or_LetIn]); [n]
   is the number of section names that the cookings abstract. Its
   declarations, the outermost first, and the body under it. A body with
   fewer binders is not of that shape. [Term.decompose_lambda_n_decls]
   would skip a [Cast] between the binders, which the stock check types;
   this check falls back on such a body. *)
let peel n body =
  let rec peel i acc c =
    if Int.equal i n then Array.of_list (List.rev acc), c
    else match kind c with
      | Lambda (na, t, c) -> peel (i + 1) (RelDecl.LocalAssum (na, t) :: acc) c
      | LetIn (na, v, t, c) -> peel (i + 1) (RelDecl.LocalDef (na, v, t) :: acc) c
      | _ -> raise Fallback
  in
  peel 0 [] body

(* The named block and the body under it. *)
type split = {
  ctx : rel_context; (* the named block, innermost first *)
  rest : constr; (* the body under it *)
  named : int array; (* the positions in the block of its variables *)
  kept : int array; (* the positions of the other binders *)
}

(* [split decls body rest]: for the block [decls] of [body], with [rest]
   under it (from [peel]), the named block: its assumptions before the
   first one whose type mentions a local definition of the block (the
   header says why), at least one. The body under it is the other binders
   of the block, in their order, around [rest]. When the named block is
   the first binders of the block, that is [body] under them; else its
   terms are re-indexed, in one pass over [rest]: the named block first,
   the other binders after it, which none of the named types mentions. A
   term at position [p] of the block (under its binders before [p])
   mentions the binder at position [i] as Rel [p - i] at depth 0; under
   [named] variables of the named block, then [kept] other binders, that
   is Rel [kept + named - j] for the [j]th variable and Rel [kept - j] for
   the [j]th other binder, from 0. *)
let split decls body rest =
  let n = Array.length decls in
  let is_let i = i >= 0 && RelDecl.is_local_def decls.(i) in
  let mentions_let i t =
    let exception Found in
    (* a lost entry ([memoized]) walks the node again *)
    let memo = Memo.create ~size:16 () in
    let rec walk k c = match kind c with
      | Rel r -> if r > k && is_let (i - (r - k)) then raise Found
      | _ when is_leaf c -> ()
      | _ -> memoized memo k c (fun () -> Constr.iter_with_binders succ walk k c)
    in
    match walk 0 t with
    | () -> false
    | exception Found -> true
  in
  let rec cut i =
    if Int.equal i n then n
    else match decls.(i) with
      | RelDecl.LocalAssum (_, t) when mentions_let i t -> i
      | RelDecl.LocalAssum _ | RelDecl.LocalDef _ -> cut (i + 1)
  in
  let cut = cut 0 in
  let is_named i = i < cut && RelDecl.is_local_assum decls.(i) in
  let positions = List.init n Fun.id in
  let named = Array.of_list (List.filter is_named positions) in
  let kept = Array.of_list (List.filter (fun i -> not (is_named i)) positions) in
  let m = Array.length named in
  let () = if Int.equal m 0 then raise Fallback in
  if Int.equal named.(m - 1) (m - 1) then
    let rec under i c =
      if Int.equal i m then c
      else match kind c with
        | Lambda (_, _, c) | LetIn (_, _, _, c) -> under (i + 1) c
        | _ -> raise Fallback
    in
    let ctx = List.rev (Array.to_list (Array.sub decls 0 m)) in
    { ctx; rest = under 0 body; named; kept }
  else
    let index = Array.make n 0 in
    let () = Array.iteri (fun j i -> index.(i) <- j) named in
    let () = Array.iteri (fun j i -> index.(i) <- j) kept in
    let visit c = if not (canonical c) then raise Fallback in
    let reindex ~p ~named:nn ~kept:nk t =
      subst_rels ~visit (fun k r ->
          let i = p - r in
          let () = if i < 0 then raise Fallback in
          let s = if is_named i then nk + nn - index.(i) else nk - index.(i) in
          let () = if s <= 0 then raise Fallback in
          mkRel (k + s)) t
    in
    let ctx = List.rev (Array.to_list (Array.mapi (fun j i ->
        RelDecl.map_constr (reindex ~p:i ~named:j ~kept:0) decls.(i)) named)) in
    let kept_ctx = List.rev (Array.to_list (Array.mapi (fun j i ->
        RelDecl.map_constr (reindex ~p:i ~named:m ~kept:j) decls.(i)) kept)) in
    let rest = reindex ~p:n ~named:m ~kept:(Array.length kept) rest in
    { ctx; rest = Term.it_mkLambda_or_LetIn rest kept_ctx; named; kept }

(* [statement_in_block env ctx ty]: [ty] under the named block [ctx], [env]
   the environment before the block.

   The statement abstracts the section variables but substitutes the
   section [Let]s ([Cooking.abstract_as_type]: [it_mkProd_wo_LetIn]), so
   each assumption of the block takes one product of [ty], in order, and
   the named block takes its first ones. [ty] is closed
   ([check_constant_declaration] typed it in an empty context), so what is
   left is under the named block.

   The stock check compares the type of the whole body with [ty] by
   [conv_leq], which compares the domains of two products with CONV
   ([Conversion.ccnv]), in the binders before them, where the type of the
   body has the [Let]s substituted ([Typeops.execute] of LetIn). Each
   domain of the named block is compared here with CONV with the type of
   its variable, which mentions no [Let] ([split]), in the variables
   before it; the stock check compares the others itself, with the
   statement under the named block. [prepare] typed the named block
   before, and the domains are compared in order, so each is well typed in
   the variables before it. *)
let statement_in_block env ctx ty =
  let rec walk env ty = function
    | [] -> ty
    | d :: ctx ->
      match kind ty with
      | Prod (_, dom, ty) ->
        let () = match Conversion.conv env (RelDecl.get_type d) dom with
          | Result.Ok () -> ()
          | Result.Error () -> raise Fallback
        in
        walk (push_rel d env) ty ctx
      | _ -> raise Fallback
  in
  walk env ty (List.rev ctx)

(* [subst ids n key ~spend ~size t]: [t], a term under the first [n]
   variables of the named block, in the named form ([prepare]): the Rel of
   the variable at position [i] (from 0, the outermost), Rel [k + n - i] at
   binder depth [k] in [t], becomes [Var ids.(i)], and a Rel free beyond
   those variables skips them; and a node [c] at depth [k] for which
   [key k c] is [Some (c', p)], an occurrence [c xs rest] of a key with [p]
   arguments, becomes [c' rest]. The other nodes are rebuilt by
   [map_with_binders], which goes under the binders of case branches,
   return clauses and fixpoint bodies. [spend ()] runs at each node that it
   computes. The memo starts with [size] slots: [prepare] gives few to the
   named block and to the value and type of a key, which are mostly small,
   and many to the body and the statement; a lost entry ([memoized])
   computes the same term again, and spends again, which can only make it
   fall back sooner.

   This map is injective: each variable has its own [Var], each key its own
   constant ([key_constant]), and [put_back] is its left inverse, which
   [put_back_check] tests under ROCQCHK_COOK_CROSS_CHECK. So equal images
   come from equal cooked terms, which is one direction only: two cooked
   terms that [Constr.equal] finds equal can still get different constants,
   since a key is told apart by its user name as well as its canonical one
   ([CheckDischargedKeys]). What [accepted_silently] rests on is not that
   equivalence but what this map leaves alone: it rewrites the block's Rels
   and the key occurrences alone, into leaves that no cooked term holds, and
   touches no sort and no universe instance, so where [leq_constr_univs]
   accepts two images it accepts the two cooked types. *)
let subst ids n key ~spend ~size =
  let memo = Memo.create ~size mkProp in
  let rec go k c = match kind c with
    | Rel r ->
      if r <= k then c
      else if r <= k + n then mkVar ids.(k + n - r)
      else mkRel (r - n)
    | _ when is_leaf c -> c
    | _ ->
      memoized memo k c (fun () ->
          spend ();
          match key k c with
          | Some (cst, p) ->
            let args = snd (destApp c) in
            let rest = Array.sub args p (Array.length args - p) in
            mkApp (mkConstU (cst, UVars.Instance.empty), Array.map (go k) rest)
          | None -> map_with_binders succ go k c)
  in
  go 0

(* Test only. [put_back index keys ~size n t]: [t], in the named form
   ([prepare]) under the first [n] variables of the named block, with each
   variable whose position in the named block [index] gives as [i < n] put
   back as the Rel of that variable, each constant of a key put back as the
   application of its key ([keys]), and its other free Rels moved past the
   [n] variables; its memo starts with [size] slots. It is written apart
   from [subst] on purpose, sharing none of its code but the memo,
   [memoized] and [is_leaf]: [put_back_check] uses it as the oracle that
   [subst]'s result is checked against. A lost entry computes the same
   term again. *)
let put_back index keys ~size n =
  let memo = Memo.create ~size mkProp in
  let rec go k c = match kind c with
    | Rel r -> if r <= k then c else mkRel (r + n)
    | Var id ->
      begin match Id.Map.find_opt id index with
      | Some i when i < n -> mkRel (k + n - i)
      | Some _ | None -> c
      end
    | Const (cst, _) ->
      begin match CstTbl.find_opt keys cst with
      | Some (cst, args) ->
        mkApp (mkConstU (cst, UVars.Instance.empty), Array.map (fun a -> mkRel (a + k)) args)
      | None -> c
      end
    | _ when is_leaf c -> c
    | _ -> memoized memo k c (fun () -> map_with_binders succ go k c)
  in
  go 0

(* Test only. [unsplit sp]: the cooked body from the named block and the
   body under it, by the positions of [sp] alone: a term at position [p]
   of the block mentions, as Rel [r] at depth 0 below [named] variables and
   [kept] other binders, the [kept - r]th other binder if [r <= kept], and
   else the [named - (r - kept)]th variable; it is written apart from the
   re-indexing of [split], as [put_back] is from [subst]. *)
let unsplit sp =
  let m = Array.length sp.named and h = Array.length sp.kept in
  let back ~p ~named ~kept t =
    subst_rels ~visit:ignore (fun k r ->
        let i = if r <= kept then sp.kept.(kept - r) else sp.named.(named - (r - kept)) in
        mkRel (k + p - i)) t
  in
  let decls = Array.make (m + h) (List.hd sp.ctx) in
  let () = List.iteri (fun j d ->
      let j = m - 1 - j in
      decls.(sp.named.(j)) <- RelDecl.map_constr (back ~p:sp.named.(j) ~named:j ~kept:0) d)
      sp.ctx
  in
  let rec peel_kept j c =
    if Int.equal j h then Some c
    else
      let i = sp.kept.(j) in
      let decl d c =
        decls.(i) <- RelDecl.map_constr (back ~p:i ~named:m ~kept:j) d;
        peel_kept (j + 1) c
      in
      match kind c with
      | Lambda (na, t, c) -> decl (RelDecl.LocalAssum (na, t)) c
      | LetIn (na, v, t, c) -> decl (RelDecl.LocalDef (na, v, t)) c
      | _ -> None
  in
  Option.map (fun rest ->
      Term.it_mkLambda_or_LetIn (back ~p:(m + h) ~named:m ~kept:h rest)
        (List.rev (Array.to_list decls)))
    (peel_kept 0 sp.rest)

(* The variable at position [i] (from 0, the outermost) of the named block. *)
let block_id i = Id.of_string ("rocqchk_block_" ^ string_of_int i)

(* [key_path]: the module path of the keys' constants,
   rocqchk_discharged_keys_ followed by 16 bytes of /dev/urandom in hex,
   read once per process (the header says why); [None] when the read
   fails or is short, and then [check] runs the stock check on every body.
   [names_key_path path c]: whether the user or the canonical name of [c]
   is in [path]. [key_constant path j]: the constant of the [j]th key. *)
let key_path = lazy (
  let bytes = 16 in
  match open_in_bin "/dev/urandom" with
  | exception Sys_error _ -> None
  | ic ->
    let read = try Some (really_input_string ic bytes) with End_of_file | Sys_error _ -> None in
    let () = close_in_noerr ic in
    Option.map (fun s ->
        let hex = Digest.to_hex s in
        ModPath.MPfile (DirPath.make [Id.of_string ("rocqchk_discharged_keys_" ^ hex)]))
      read)

let names_key_path path c =
  ModPath.equal (KerName.modpath (Constant.user c)) path
  || ModPath.equal (KerName.modpath (Constant.canonical c)) path

let key_constant path j =
  Constant.make1 (KerName.make path (Id.of_string ("key_" ^ string_of_int j)))

(* The leaf gate (the header says why it is there, and why what it reads
   is enough): [leaf_gate env ~budget ~in_key_path terms] raises
   [Leaf_clash] when, among the leaves of [terms] and of the declarations
   of the inductives that their matches read in [env] (the parameters, the
   arity contexts and the constructor contexts, which [HConstr.of_constr]
   enters at a match through [Inductive.expand_arity] and
   [expand_branch_contexts]), the inductive of each match counting as a
   leaf:
   - two constants have user names of one structure (the label and the
     module path, as [KerName.compare] compares them) but not the same
     user name and the same canonical name ([same_name]: the same
     structure and the same stored hash);
   - two inductives or constructors do so for their mutual inductives;
   - a constant names the module path of the keys' constants
     ([in_key_path]).
   [NameTbl] hashes a name by its structure and not by its stored hash
   ([KerName.hash]), so that two names whose stored hashes differ meet in
   one bucket, where [same_name] tells them apart. The gate enters each
   node, leaves included, once ([memoized], at depth 0: what it notes
   depends on no Rel), reads each mutual inductive once, as
   [Inductive.lookup_mind_specif] finds it, and spends one node of
   [budget] for each node it enters; past it, it falls back. It reads more
   of a declaration than [HConstr.of_constr] enters, which reads only the
   parameters and the matched packet's arity and constructor contexts:
   every packet of the mutual
   block, and each constructor's conclusion besides its context. Reading
   more can only make it fall back more often. A float leaf is entered
   and spent as a [Const], [Ind] or [Construct] is (an integer or a string
   is neither), and notes nothing: [of_constr] shares two NaNs, which the
   kernel cannot tell apart (the header). *)
module NameTbl = Hashtbl.Make (struct
    type t = KerName.t
    let equal a b = Int.equal (KerName.compare a b) 0
    let hash kn =
      Hashset.Combine.combine (ModPath.hash (KerName.modpath kn)) (Id.hash (KerName.label kn))
  end)

module MindTbl = Hashtbl.Make (MutInd.UserOrd)

let same_name a b = Int.equal (KerName.compare a b) 0 && Int.equal (KerName.hash a) (KerName.hash b)

let leaf_gate env ~budget ~in_key_path terms =
  let left = ref budget in
  let spend () = if !left <= 0 then raise Fallback else decr left in
  let constants = NameTbl.create 64 and minds = NameTbl.create 16 in
  let note names user canonical = match NameTbl.find_opt names user with
    | Some (u, c) -> if not (same_name u user && same_name c canonical) then raise Leaf_clash
    | None -> NameTbl.add names user (user, canonical)
  in
  let note_mind mind = note minds (MutInd.user mind) (MutInd.canonical mind) in
  let read = MindTbl.create 16 in
  let pending = ref [] in
  let meet_match (mind, _) =
    note_mind mind;
    if not (MindTbl.mem read mind) then begin
      MindTbl.add read mind ();
      pending := mind :: !pending
    end
  in
  let leaf c = match kind c with
    | Const (cst, _) ->
      if in_key_path cst then raise Leaf_clash;
      note constants (Constant.user cst) (Constant.canonical cst)
    | Ind ((mind, _), _) | Construct (((mind, _), _), _) -> note_mind mind
    | _ -> ()
  in
  (* a lost entry ([memoized]) walks the node again, and notes again what
     it has noted, spending again, which can only make it fall back
     sooner *)
  let memo = Memo.create () in
  let rec walk c = match kind c with
    | Rel _ | Var _ | Meta _ | Sort _ | Int _ | String _ -> ()
    | Const _ | Ind _ | Construct _ | Float _ -> memoized memo 0 c (fun () -> spend (); leaf c)
    | _ ->
      memoized memo 0 c (fun () ->
          spend ();
          let () = match kind c with
            | Case (ci, _, _, _, _, _, _) -> meet_match ci.ci_ind
            | _ -> ()
          in
          Constr.iter walk c)
  in
  let walk_decl d = RelDecl.iter_constr walk d in
  let rec drain () = match !pending with
    | [] -> ()
    | mind :: rest ->
      pending := rest;
      let mib = lookup_mind mind env in
      List.iter walk_decl mib.mind_params_ctxt;
      Array.iter (fun mip ->
          List.iter walk_decl mip.mind_arity_ctxt;
          Array.iter (fun (ctx, t) -> List.iter walk_decl ctx; walk t) mip.mind_nf_lc)
        mib.mind_packets;
      drain ()
  in
  List.iter walk terms;
  drain ()

type prepared = {
  body : constr; (* the cooked body *)
  split : split;
  env' : env; (* the named block, then the keys' constants *)
  rest' : constr; (* [split.rest], named, with the keys bound *)
  concl : types; (* the statement under the named block *)
  concl' : types; (* the same, named, with the keys bound *)
  ids : Id.t array; (* the variables of the named block, the outermost first *)
  constants : Constant.t array; (* the constants of the keys *)
  bindings : binding array;
}

(* [prepare env path ci n body ty]: the body and the statement under the
   named block, rewritten, and the environment in which [check] runs the
   stock check on them; [path] is the module path of the keys' constants
   ([key_path]).

   The named block's variable at position [i] (from 0, the outermost)
   becomes the assumption [block_id i] of the environment, with its
   relevance and its type in the named form ([subst]). The [j]th binding
   becomes the constant [key_constant path j]: its section hypotheses are the
   variables that its key applies [c] to, in the order of the named block,
   each the very declaration pushed; its value is the key's value and its
   type the key's type, both in the named form with the keys before it
   bound; its relevance is [c]'s; it has no universe, no code, and the
   typing flags of the body. The constants are added to the environment
   unchecked: their values are never typed ([find_keys]). They are outside
   every fixpoint of the body.

   That is the form in which coqc checks the body at Qed inside the
   section, where [c]'s section hypotheses are its own variables, and the
   stock check accepts the cooked body whenever it accepts it: [put_back],
   which puts back the named block's Rels for its variables and [c xs] for
   each [c'], and [unsplit] map each step of the rewritten check to a step
   of the stock check on the cooked body, each check typing its terms as
   they are (the leaf gate, the header says why), but one, which the
   rewritten check never takes: typing a native cast whose two types
   [leq_constr_univs] does not accept. [Nativeconv.native_conv] compares
   those closed over the whole rel context ([Environ.rel_context]), which
   in the stock check holds the named block too, and conversion compares
   the bodies of two Lambdas by CONV, so the stock check can compare by
   CONV two types that the rewritten check compares by CUMUL. [find_keys]
   falls back on every native cast of the body under the named block
   ([Native_cast]), and the rewritten check types only the rewritten body,
   so it types none. [find_keys] falls back on one of the statement under
   the named block too, by the same rule, which covers every root and which
   the verdict does not need there: neither check types the statement.
   [stock] only converts the type of the body with it, and
   [Mod_checking.check_constant_declaration] types the cooked statement
   once, whichever check runs. Typing [c'] checks that the
   environment holds its hypotheses ([Typeops.check_hyps_inclusion]), which
   it does: each is a declaration of the named block, which the environment
   holds as it is, so the lookup finds it and its type is compared with
   itself. A key's value and type mention, of the named block, only the
   variables of the key ([unfold], [find_keys]), and, of the keys' constants,
   only those of keys before it, whose variables are among the key's, as
   inside the section a constant's body and type mention only its own
   variables and constants declared before it. Typing [c'] gives the type
   that typing [c xs] gives ([find_keys] typed it); unfolding [c']
   gives the term that unfolding [c] reaches at [xs] ([unfold]); a variable
   of the named block has the type and the relevance of its Rel, and no
   value; the other binders of the block are binders of the rewritten body,
   as they were of the cooked one; and the guard checker unfolds [c'] as it
   unfolds [c], and treats a variable of the named block as the Rel of an
   assumption ([Inductive]: the [Const], [Var] and [Rel] cases of
   [check_one_fix] and [check_one_cofix], and [whd_all] in
   [subterm_specif]).

   No term that the check reads but the rewritten ones names these
   variables or constants. [find_keys] gives up on a [Var] in a term that
   it reads, and on a constant or an inductive whose section hypotheses
   typing would check against the named block. A library that rocqchk
   checks holds no [Var] (typing one in an empty named context fails). The
   keys' constants are in a module path of random bytes ([key_path]), which
   the leaf gate and [find_keys] refuse in the terms that they read. This
   gives up when the environment holds the user name of a key's constant
   ([mem_constant]: [Cmap_env] is keyed by user names, kernel/names.ml:605
   and kernel/environ.ml:232). A constant of the environment whose
   canonical name is that of a key's constant and whose user name is not
   has the same label, and that canonical name is the user name of a
   constant of the environment: rocqchk checks every such constant as an
   alias of that one ([Subtyping.check_constant_alias],
   kernel/subtyping.ml:507-528), so the same test covers it. [check] gives
   up on an environment with a named variable. A library that rocqchk
   admits without checking is trusted here as everywhere.

   Each key's constant has the default level in the oracle (else this
   gives up). Conversion asks the oracle which of two heads to unfold when
   both have a value ([Conversion.eqwhnf], [Conv_oracle.oracle_order]): a
   constant at its level, and a Rel bound to a local definition as [None],
   which [oracle_order] treats as [Expand] (projections are no such heads
   there). The rewritten check changes these heads in one way only: [c] at
   the default level ([key_values]) is [c'] at the default level, which
   [oracle_order] and [dep_order] order as [c] against every head: against
   a Rel by the levels, and against a constant [g], another key's constant
   included, by [l2r] at equal levels. The local definitions of the block
   are Rels of let-ins in both checks, and a variable of the named block
   has no value, as its Rel, so every other pair of heads is the stock
   check's. The verdict does not depend on the order anyway
   ([key_values]). *)
let prepare env path ci n body ty =
  let decls, rest = peel n body in
  let sp = split decls body rest in
  let m = Array.length sp.named in
  let in_key_path = names_key_path path in
  let ks = search env ci m in
  let () = if not (has_key ks sp.rest) then raise Fallback in
  (* The named block typed in one pass, as the product of its variables
     over Prop: [Typeops.infer_type] checks the universes of all their
     types at once, and its [execute] of Prod types each type in the
     variables before it with the [execute_is_type] and [check_assum_annot]
     that the stock check's [execute] of Lambda uses; the sort of a product
     ([sort_of_product]) and the type of Prop refuse nothing. That refuses
     what [Typeops.check_context] refuses, which types each variable apart,
     and whose [HConstr.of_constr] then enters every Rel before it, the
     square of the size of the block. The rest of the check reads the
     named block as it is, not as the judgment gives it: the leaf gate
     below falls back wherever the two could differ (the header). *)
  let _ : unsafe_type_judgment = Typeops.infer_type env (Term.it_mkProd_or_LetIn mkProp sp.ctx) in
  let env_block = push_rel_context sp.ctx env in
  let concl = statement_in_block env sp.ctx ty in
  let keys, bindings, spend, gate_budget = find_keys ks ~in_key_path env_block sp.ctx [sp.rest; concl] in
  (* With no key there is nothing to share, and the stock check runs. *)
  let () = if Array.is_empty bindings then raise Fallback in
  (* The leaf gate, after the chain gate of [find_keys] and within its own
     copy of the budget, on the cooked body (the named block included) and
     the statement. *)
  let () = leaf_gate env ~budget:gate_budget ~in_key_path [body; ty] in
  let ids = Array.init m block_id in
  let bind_none _ _ = None in
  let block = List.mapi (fun i d ->
      let na = Context.make_annot ids.(i) (RelDecl.get_relevance d) in
      NamedDecl.LocalAssum (na, subst ids i bind_none ~spend:ignore ~size:16 (RelDecl.get_type d)))
      (List.rev sp.ctx)
  in
  let env_named = List.fold_left (fun env d -> push_named d env) env block in
  let constants = Array.init (Array.length bindings) (key_constant path) in
  let fresh c' =
    not (mem_constant c' env)
    && Conv_oracle.is_transparent (Conv_oracle.get_strategy (oracle env) (Conv_oracle.EvalConstRef c'))
  in
  let () = if not (Array.for_all fresh constants) then raise Fallback in
  (* [bound j]: the [key] of [subst] that binds the first [j] keys *)
  let bound j k c = match key_of ks k c with
    | Some key ->
      begin match KeyTbl.find_opt keys key with
      | Some i when i < j -> Some (constants.(i), Array.length (snd key))
      | Some _ | None -> None
      end
    | None -> None
  in
  let flags = typing_flags env in
  let env' = Array.fold_left_i (fun j env b ->
      let sub = subst ids m (bound j) ~spend ~size:16 in
      (* the declarations of the key's variables, the innermost first as in
         a named context: Rel [r] at depth 0 is the variable at position
         [m - r] *)
      let own = Array.make m false in
      let () = Array.iter (fun r -> own.(m - r) <- true) (snd b.key) in
      let hyps = List.fold_left_i (fun i hyps d -> if own.(i) then d :: hyps else hyps) 0 [] block in
      let cb = {
        const_hyps = hyps;
        const_univ_hyps = UVars.Instance.empty;
        const_body = Def (sub b.value);
        const_type = sub b.typ;
        const_relevance = b.relevance;
        const_body_code = None;
        const_universes = Monomorphic;
        const_inline_code = false;
        const_typing_flags = flags;
      } in
      add_constant constants.(j) cb env)
      env_named bindings
  in
  let subst_root = subst ids m (bound (Array.length bindings)) ~spend:ignore ~size:1024 in
  { body; split = sp; env'; rest' = subst_root sp.rest; concl; concl' = subst_root concl;
    ids; constants; bindings }

(* Test only: [put_back] gives back from what [stock] checks in [check],
   and from what the environment holds for it, the body and the statement
   under the named block, the named block itself, and each key's value and
   type; [unsplit] gives back the cooked body from the named block and the
   body under it; and, the HConstr cross-check of what the leaf gate
   admitted, the stock check's own [HConstr.of_constr] of the cooked body
   in [env] must give back a term that [Constr.equal] finds equal to it
   (canonical names). *)
let put_back_check env p =
  let keys = CstTbl.create (Array.length p.constants) in
  let () = Array.iteri (fun j c' -> CstTbl.add keys c' p.bindings.(j).key) p.constants in
  let index = Array.fold_left_i (fun i m id -> Id.Map.add id i m) Id.Map.empty p.ids in
  let put_back = put_back index keys in
  let back = put_back ~size:1024 (Array.length p.ids) in
  let differs what =
    CErrors.anomaly Pp.(str "discharged check: " ++ str what ++ str " differs from the cooked one.")
  in
  let () = if not (Constr.equal (back p.rest') p.split.rest) then differs "the rewritten body" in
  let () = if not (Constr.equal (back p.concl') p.concl) then differs "the rewritten statement" in
  let () = List.iteri (fun i d ->
      let back = put_back ~size:16 i in
      let t = NamedDecl.get_type (lookup_named p.ids.(i) p.env') in
      if not (Constr.equal (back t) (RelDecl.get_type d)) then differs "a variable of the named block")
      (List.rev p.split.ctx)
  in
  let () = Array.iteri (fun j c' ->
      let cb = lookup_constant c' p.env' in
      let b = p.bindings.(j) in
      match cb.const_body with
      | Def v when Constr.equal (back v) b.value && Constr.equal (back cb.const_type) b.typ -> ()
      | _ -> differs "the value or the type of a key")
      p.constants
  in
  let () = match unsplit p.split with
    | Some body when Constr.equal body p.body -> ()
    | Some _ | None -> differs "the body under the named block"
  in
  (* The leaf gate admitted the body: the term that the stock check's own
     [HConstr.of_constr] of it, in its environment, gives back must be
     [Constr.equal] to the cooked body, which compares canonical names. *)
  if not (Constr.equal (HConstr.self (HConstr.of_constr env p.body)) p.body) then
    differs "the cooked body, as HConstr.of_constr shares it,"

let check env kn sub ci body ty ~stock =
  let n = List.fold_left (fun n info ->
      n + Id.Set.cardinal (Cooking.names_info info)) 0 ci
  in
  (* The early exits, for which the stock check runs on the cooked body at
     once:
     - without [share_reduction] the lazy machine keeps no value, a
       constant's no more than any other;
     - with rewrite rules allowed, the order of unfolding that a binding can
       change may change the verdict ([key_values], [prepare]);
     - a body with no block was not discharged;
     - a body under a module substitution, as one of a module that an
       [Include] copies, names its section constants otherwise than its
       cooking information does ([CheckLibrary.indirect_accessor]), so
       nothing would be bound;
     - an environment with a named variable is not one that the named block
       can extend ([prepare]);
     - without 16 bytes of /dev/urandom, there is no module path for the
       keys' constants ([key_path]);
     - an entry of the debug flags is on that this check does not vouch for,
       where a line the try held back could be the only one the run makes
       ([vouched_entry_only]);
     - a switch is on that writes a record of the try's own VM work past the
       formatter the capture swaps ([vm_writes_outside_capture]).
     Otherwise the stock check runs on the cooked body once, unless it
     accepted the rewritten one and the try wrote nothing
     ([accepted_silently]).
     [why] records, for the test-only trace, the suffix that names a leaf
     clash ([Leaf_clash]) or a native cast in the body or the statement
     under the named block ([Native_cast]) when one made it fall back. *)
  let why = ref "" in
  let shared () =
    (typing_flags env).share_reduction && not (rewrite_rules_allowed env) && n > 0
    && List.is_empty sub && List.is_empty (named_context env)
    && match Lazy.force key_path with
    | None -> false
    | Some path ->
      match prepare env path ci n body ty with
      | exception Leaf_clash -> why := " (the leaf gate)"; false
      | exception Native_cast -> why := " (a native cast)"; false
      | exception e when falls_back e -> false
      | p ->
        let () = if cross_check_on then put_back_check env p in
        (* The very same check as the stock check of the cooked body, run on
           the rewritten body and statement under the named block ([prepare]
           says why it accepts only what the stock check accepts). *)
        Option.has_some (attempt (fun () -> stock p.env' p.rest' p.concl'))
  in
  if Lazy.force vouched_entry_only && not vm_writes_outside_capture
     && accepted_silently shared then begin
    if trace_on then Printf.eprintf "rocqchk: the rewritten check accepted %s\n%!" (Constant.to_string kn)
  end
  else begin
    if trace_on then
      Printf.eprintf "rocqchk: the stock check ran for %s%s\n%!" (Constant.to_string kn) !why;
    stock env body ty
  end
