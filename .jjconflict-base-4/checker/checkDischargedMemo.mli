(************************************************************************)
(*         *      The Rocq Prover / The Rocq Development Team           *)
(*  v      *         Copyright INRIA, CNRS and contributors             *)
(* <O___,, * (see version control and CREDITS file for authors & dates) *)
(*   \VV/  **************************************************************)
(*    //   *    This file is distributed under the terms of the         *)
(*         *     GNU Lesser General Public License Version 2.1          *)
(*         *     (see LICENSE file for the text of the license)         *)
(************************************************************************)

(** The memoized passes that [CheckDischarged] and [CheckDischargedKeys]
    share (checkDischargedMemo.ml). *)

module Memo : sig
  type 'a t
  val create : ?size:int -> 'a -> 'a t
  (** [create ?size empty]: a memo from a term at a depth to a value;
      [empty] is any value. The memo is lossy (see [memoized]). *)
end

val memoized : 'a Memo.t -> int -> Constr.t -> (unit -> 'a) -> 'a
(** [memoized m k c f]: what [m] holds for the term [c] at depth
    [k], or else [f ()], which [m] then holds. Lossy: [f] can run again
    for a term at a depth it has met; each caller's [f] must give the same
    value again, or one that changes no verdict. *)

val is_leaf : Constr.t -> bool

val subst_memo_size : int
(** The starting size of the memo of [subst_rels]. *)

val subst_rels : visit:(Constr.t -> unit) -> (int -> int -> Constr.t) -> Constr.t -> Constr.t
(** [subst_rels ~visit f t]: [t] with each Rel [r] free at depth [k]
    replaced by [f k (r - k)], keeping the sharing of [t]; [visit c] at
    each compound node [c] computed. *)

val canonical : Constr.t -> bool
(** Whether the kernel's constructors build the node as it is. *)
