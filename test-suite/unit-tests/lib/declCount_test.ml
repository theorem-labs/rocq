open OUnit
open Utest

let () = DeclCount.enable ()

let same expected actual = assert_equal ~printer:string_of_int expected actual

(* An edit of a proof changes how many numbers the proof takes. *)
let edits = [0; 1; 1_000]

let take c n = for _ = 1 to n do ignore (DeclCount.next c) done

(* The number that [run] gives, from the first one of a new part, is the same
   for each edit. [run] takes [n] numbers where the proof does. *)
let not_moved run _ =
  let outcome n =
    let c = DeclCount.make () in
    DeclCount.start_part ();
    DeclCount.enter (DeclCount.new_place ());
    let first = DeclCount.next c in
    run c n - first
  in
  match List.map outcome edits with
  | expected :: others -> List.iter (same expected) others
  | [] -> ()

let after_new_place c n =
  let place = DeclCount.new_place () in
  take c n;
  DeclCount.enter place;
  DeclCount.next c

let after_late_place c n =
  let late = DeclCount.new_place () in
  DeclCount.enter (DeclCount.new_place ());
  take c n;
  DeclCount.enter late;
  DeclCount.next c

let after_second_run c n =
  let place = DeclCount.new_place () in
  DeclCount.enter place;
  take c n;
  DeclCount.enter place;
  DeclCount.next c

let after_start_range c n =
  take c n;
  DeclCount.start_range ();
  DeclCount.next c

let after_full_part c n =
  for _ = 1 to 1_200 do
    DeclCount.enter (DeclCount.new_place ());
    take c n
  done;
  DeclCount.start_part ();
  DeclCount.enter (DeclCount.new_place ());
  DeclCount.next c

let range_size = 100_000_000

(* Its own range is used up, and the next one belongs to a command that has not
   run yet. *)
let used_up _ =
  let c = DeclCount.make () in
  DeclCount.start_part ();
  let place = DeclCount.new_place () in
  let next_place = DeclCount.new_place () in
  DeclCount.enter place;
  let first = DeclCount.next c in
  take c (range_size - 2);
  same (first + range_size - 1) (DeclCount.next c);
  let over = DeclCount.next c in
  assert_bool "beyond the ranges of the places" (over > first + 500 * range_size - 1);
  DeclCount.enter next_place;
  same (first + range_size) (DeclCount.next c)

let given_once _ =
  let c = DeclCount.make () in
  let seen = Hashtbl.create 17 in
  let take () =
    let n = DeclCount.next c in
    assert_bool "given twice" (not (Hashtbl.mem seen n));
    Hashtbl.add seen n ()
  in
  DeclCount.start_part ();
  let places = List.init 700 (fun _ -> DeclCount.new_place ()) in
  let run place = DeclCount.enter place; take (); take () in
  List.iter run (List.rev places);
  List.iter run places;
  DeclCount.start_part ();
  run (DeclCount.new_place ())

let tests = [
  mk_test "a place" (TestCase (not_moved after_new_place));
  mk_test "a place before the counters" (TestCase (not_moved after_late_place));
  mk_test "a second run" (TestCase (not_moved after_second_run));
  mk_test "a range that is started" (TestCase (not_moved after_start_range));
  mk_test "a part after a full one" (TestCase (not_moved after_full_part));
  mk_test "a range that is used up" (TestCase used_up);
  mk_test "no number is given twice" (TestCase given_once);
]

let _ = run_tests __FILE__ (open_log_out_ch __FILE__) tests
