(************************************************************************)
(*         *      The Rocq Prover / The Rocq Development Team           *)
(*  v      *         Copyright INRIA, CNRS and contributors             *)
(* <O___,, * (see version control and CREDITS file for authors & dates) *)
(*   \VV/  **************************************************************)
(*    //   *    This file is distributed under the terms of the         *)
(*         *     GNU Lesser General Public License Version 2.1          *)
(*         *     (see LICENSE file for the text of the license)         *)
(************************************************************************)

(* The buffers MarshalScan reuses: see the .mli for the rule every pool
   follows. *)

type 'a pool = {
  mutable kept : 'a;     (* the longest buffer given back, or [empty] *)
  empty : 'a;
  length : 'a -> int;
  create : int -> 'a;
}

let take pool n =
  let b = pool.kept in
  pool.kept <- pool.empty;
  if pool.length b >= n then b else pool.create n

let give pool b = if pool.length b > pool.length pool.kept then pool.kept <- b

let bytes_pool () =
  { kept = Bytes.empty; empty = Bytes.empty; length = Bytes.length; create = Bytes.create }

let state_pool = bytes_pool ()
let chunk_pool = bytes_pool ()
let snapshot_pool = bytes_pool ()

type frames = (int, Bigarray.int_elt, Bigarray.c_layout) Bigarray.Array1.t

let make_frames n : frames = Bigarray.Array1.create Bigarray.int Bigarray.c_layout n

let stack_pool =
  let empty = (make_frames 0, make_frames 0) in
  { kept = empty; empty; length = (fun (index, _) -> Bigarray.Array1.dim index);
    create = (fun n -> (make_frames n, make_frames n)) }

let grow_frames (a : frames) n =
  let b = make_frames (2 * n) in
  Bigarray.Array1.blit (Bigarray.Array1.sub a 0 n) (Bigarray.Array1.sub b 0 n);
  b
