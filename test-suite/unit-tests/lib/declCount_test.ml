open OUnit
open Utest

(* An edit of an opaque proof changes how many numbers the proof takes. The
   number that comes after it must not depend on how many. *)

let () = DeclCount.enable ()

(* the number that follows [n] others and then [start], from the first of them *)
let after start n =
  let c = DeclCount.make () in
  DeclCount.start_part ();
  let first = DeclCount.next c in
  for _ = 1 to n do ignore (DeclCount.next c) done;
  start ();
  let next = DeclCount.next c in
  assert_bool "the numbers grow" (next > first + n);
  next - first

let same expected actual = assert_equal ~printer:string_of_int expected actual

let after_many start = List.iter (fun n -> same (after start 0) (after start n)) [1; 1_000; 5_000_000]

let ranges_then_part () =
  for _ = 1 to 999 do DeclCount.start_range () done;
  DeclCount.start_part ()

let tests = [
  mk_test "a part after many numbers" (TestCase (fun _ -> after_many DeclCount.start_part));
  mk_test "a range after many numbers" (TestCase (fun _ -> after_many DeclCount.start_range));
  mk_test "a part after many ranges" (TestCase (fun _ ->
      same (after DeclCount.start_part 0) (after ranges_then_part 0)));
]

let _ = run_tests __FILE__ (open_log_out_ch __FILE__) tests
