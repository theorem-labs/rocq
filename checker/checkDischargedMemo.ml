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
open Constr

(* The memoized passes that [CheckDischarged] and [CheckDischargedKeys]
   share. *)

(* A memo from a compound term at a binder depth to a value, the terms
   compared physically. The cooked body is a shared graph whose tree
   unfolding can be exponential (cooking keeps the sharing of the stored
   proof, [Cooking.abstract_as_body_shared]), and so can be the body of a
   section constant, so each pass visits a node once per depth.

   The same code as [Cooking.ShareMemo] (kernel/cooking.ml, which does not
   export it), whose caller's depth [-1] entries are not used here; [create]
   also takes a starting size, and the values are of any type. Exporting
   [ShareMemo] would change kernel/cooking.mli, which this change leaves
   as it is (the kernel, and so what rocq compile links, is P's), so the
   copy stays. The memo is lossy: a lookup probes a fixed number of slots,
   and an entry whose slots are all taken overwrites the first of them, so
   terms that share a hash cost a recomputation, never a long scan.
   [Constr.hash_bounded] gives one hash to every cell of a long uniform
   chain and to every sibling of a wide node, which a table with buckets
   would scan whole at each lookup. Losing an entry is safe in each use:
   [subst_rels] and the substitutions of checkDischarged.ml compute the
   same term again, [CheckDischargedKeys.holds_key], [cast_gate] and
   [type_heads] walk the node again, [CheckDischargedKeys.value_heads]
   makes the node a second vertex, whose paths from the root and those of
   the first are the paths to the node, [CheckDischarged.leaf_gate] walks
   the node again and notes again what it has noted, and
   [CheckDischargedKeys.find_keys] only scans the node again, where it
   notes again what it has noted and [bind] does nothing for a key it has
   met already. A pass that counts against the budget
   ([CheckDischargedKeys.budget_floor]) counts such a node again, which
   can only make it fall back sooner; the scan of the roots counts it again
   among the nodes of the roots ([incr root_nodes] in [find_keys]), which
   can raise the budget by [budget_factor] nodes, and so can only make it
   fall back later. Neither changes a verdict, and which entries are lost
   depends on the file only. *)
module Memo = struct
  type 'a t = {
    mutable keys : constr array;
    mutable depths : int array;
    mutable values : 'a array;
    mutable count : int;
    empty : 'a; (* the value of a free slot *)
  }

  (* never a key: no pass enters a Sort *)
  let no_key = mkProp
  let probes = 8
  let max_size = 1 lsl 22

  let make size empty =
    { keys = Array.make size no_key; depths = Array.make size 0;
      values = Array.make size empty; count = 0; empty }

  (* [size], a power of two, is the number of slots to start with; [add]
     doubles it as the memo fills. [empty] is any value of the type. *)
  let create ?(size = 1024) empty = make size empty

  (* [h] is [Constr.hash_bounded c] *)
  let find m h c k =
    let mask = Array.length m.keys - 1 in
    let h = Hashset.Combine.combine h k in
    let rec probe i =
      if Int.equal i probes then None
      else
        let j = (h + i) land mask in
        let key = Array.unsafe_get m.keys j in
        if key == no_key then None
        else if key == c && Int.equal (Array.unsafe_get m.depths j) k then
          Some (Array.unsafe_get m.values j)
        else probe (i + 1)
    in
    probe 0

  let insert m h c k v =
    let mask = Array.length m.keys - 1 in
    let h = Hashset.Combine.combine h k in
    let rec probe i =
      if Int.equal i probes then h land mask (* all taken: overwrite the first *)
      else
        let j = (h + i) land mask in
        if Array.unsafe_get m.keys j == no_key then (m.count <- m.count + 1; j)
        else probe (i + 1)
    in
    let j = probe 0 in
    Array.unsafe_set m.keys j c;
    Array.unsafe_set m.depths j k;
    Array.unsafe_set m.values j v

  let add m h c k v =
    let size = Array.length m.keys in
    if 2 * m.count >= size && size < max_size then begin
      let keys = m.keys and depths = m.depths and values = m.values in
      let m' = make (2 * size) m.empty in
      m.keys <- m'.keys; m.depths <- m'.depths; m.values <- m'.values; m.count <- 0;
      Array.iteri (fun j key ->
          if key != no_key then
            insert m (Constr.hash_bounded key) key depths.(j) values.(j)) keys
    end;
    insert m h c k v
end

(* [memoized m k c f]: what [m] holds for the term [c] at depth
   [k], or else [f ()], which [m] then holds. Every pass looks its memo up
   through it, so each gives [Memo] the hash it expects, and enters a node
   once [f] has gone through the node's subterms, as
   [Cooking.expand_constr_shared] enters a term once expanded: the entry
   made last is never lost, so a node that two neighbouring subterms share,
   as in [f x x], is found again even when its own subterms share its
   hash. A term has no cycle, so [f] never meets [c] again. *)
let memoized m k c f =
  let h = Constr.hash_bounded c in
  match Memo.find m h c k with
  | Some v -> v
  | None ->
    let v = f () in
    Memo.add m h c k v;
    v

let is_leaf c = match kind c with
  | Rel _ | Var _ | Meta _ | Sort _ | Const _ | Ind _ | Construct _
  | Int _ | Float _ | String _ -> true
  | Evar _ | Cast _ | Prod _ | Lambda _ | LetIn _ | App _ | Case _ | Fix _
  | CoFix _ | Proj _ | Array _ -> false

(* [subst_rels ~visit f t]: [t] with each Rel [r] that is free at binder
   depth [k] in it ([r > k]) replaced by [f k (r - k)], a term at depth
   [k]. This is [Vars.substl] with a memo, so it keeps the sharing of [t].
   [visit c] runs at each compound node [c] of [t] that it computes. Its
   memo starts with [subst_memo_size] slots, as that of
   [CheckDischargedKeys.value_heads], which so computes the same nodes. *)
let subst_memo_size = 16

let subst_rels ~visit f t =
  let memo = Memo.create ~size:subst_memo_size mkProp in
  let rec go k c = match kind c with
    | Rel r -> if r <= k then c else f k (r - k)
    | _ when is_leaf c -> c
    | _ -> memoized memo k c (fun () -> visit c; map_with_binders succ go k c)
  in
  go 0 t

(* Whether the kernel's constructors build [c] as it is ([Constr.of_kind]
   flattens an application whose function is an application, drops one with
   no argument, and collapses two stacked casts of the same kind, VM or
   native). The substitutions rebuild the nodes they change with those
   constructors, and [CheckDischarged.put_back_check] compares the result
   with [Constr.equal]. Rebuilding a stacked cast of one kind drops the
   inner cast, whose check the stock check makes, so this guards the
   verdict too. The scans of [CheckDischargedKeys.find_keys] check it on
   the terms they read, and [CheckDischarged.split] on those it
   re-indexes. coqc builds every term so, and a .vo file that holds
   another runs the stock check. *)
let canonical c = match kind c with
  | App (f, args) -> not (Array.is_empty args) && not (isApp f)
  | Cast (c, (VMcast | NATIVEcast as knd), _) ->
    (match kind c with Cast (_, knd', _) -> knd' != knd | _ -> true)
  | _ -> true
