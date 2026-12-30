open OUnit
open Utest

module S = Set.Make (Int)

type tree =
  | Leaf
  | Node of int * tree
  | Mixed of string * float * tree array
  | Numbers of { exact : int64; many : float array }

type library = { sets : S.t * S.t; objects : (string * S.t) list }

let write v = Marshal.to_string v []

let canonical v = write (MarshalCanon.canonical v)

(* A new block for each call, equal to the one of the call before. *)
let part () =
  Node (70_000, Mixed (String.make 40 'a', float_of_string "1.5", [| Leaf; Node (-5, Leaf) |]))

let around a b c = [
  a; b;
  Node (max_int, Node (min_int, Mixed (String.make 300 'b', nan, [||])));
  Mixed ("c", neg_infinity, [| c |]);
  Numbers { exact = Int64.min_int; many = [| 1.; 2. |] };
]

let shared = let p = part () in around p p p
let copied = around (part ()) (part ()) (part ())

let filled l = List.fold_left (fun s x -> S.add x s) S.empty l
let upwards = filled (List.init 40 Fun.id)
let downwards = filled (List.init 40 (fun i -> 39 - i))

let library set = { sets = set, S.add 100 set; objects = ["a", S.empty; "b", S.empty] }

let again s = S.fold S.add s S.empty

let with_sets_again l =
  let a, b = l.sets in
  MarshalCanon.canonical_with ~old:l.sets ~fresh:(again a, again b) l

let refused name v =
  mk_test name (TestCase (fun _ ->
      match MarshalCanon.canonical (Obj.repr v) with
      | _ -> assert_failure "it was copied"
      | exception MarshalCanon.Unsupported _ -> ()))

let tests = [
  mk_test "sharing does not show" (TestCase (fun _ ->
      assert_bool "it shows without the pass" (write shared <> write copied);
      assert_equal ~printer:String.escaped (canonical shared) (canonical copied)));
  mk_test "the copy equals the value" (TestCase (fun _ ->
      assert_bool "in memory" (compare (MarshalCanon.canonical copied) copied = 0);
      let read : tree list = Marshal.from_string (canonical copied) 0 in
      assert_bool "after a write" (compare read copied = 0);
      assert_equal (canonical copied) (canonical read)));
  mk_test "another value has other bytes" (TestCase (fun _ ->
      let changed = around (part ()) Leaf (part ()) in
      assert_bool "one part" (canonical changed <> canonical copied);
      assert_bool "the order" (canonical (List.rev copied) <> canonical copied)));
  mk_test "many blocks" (TestCase (fun _ ->
      (* Strings are compared 8 bytes at a time: this length leaves some over. *)
      let l = List.init 300_000 (fun i -> Printf.sprintf "%021d" (i / 2), i) in
      assert_bool "equal" (MarshalCanon.canonical l = l);
      assert_bool "shorter" (String.length (canonical l) < String.length (write l))));
  mk_test "an integer" (TestCase (fun _ ->
      List.iter (fun n -> assert_equal n (MarshalCanon.canonical n))
        [0; 64; -129; 70_000; max_int; min_int]));
  mk_test "a set in another tree" (TestCase (fun _ ->
      let up = library upwards and down = library downwards in
      assert_bool "the tree shows without the replacement" (canonical up <> canonical down);
      assert_equal (write (with_sets_again up)) (write (with_sets_again down));
      let read = with_sets_again down in
      assert_bool "the first set" (S.equal (fst read.sets) upwards);
      assert_bool "the second set" (S.equal (snd read.sets) (S.add 100 upwards));
      assert_equal down.objects read.objects));
  mk_test "nothing to replace" (TestCase (fun _ ->
      let old = upwards, downwards in
      List.iter (fun fresh ->
          match MarshalCanon.canonical_with ~old ~fresh (library upwards) with
          | _ -> assert_failure "it was copied"
          | exception MarshalCanon.Unsupported _ -> ())
        [old; downwards, upwards]));
  refused "a cycle" (let rec l = 1 :: l in l);
  refused "a lazy value"
    (let v = lazy (Sys.opaque_identity (float_of_string "2.5")) in ignore (Lazy.force v); v);
  refused "a custom block" 5n;
]

let _ = run_tests __FILE__ (open_log_out_ch __FILE__) tests
