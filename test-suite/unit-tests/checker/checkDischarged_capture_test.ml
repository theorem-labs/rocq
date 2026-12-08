(* CheckDischarged.accepted_silently swaps the output functions of
   Format.err_formatter while the rewritten check runs, so that what the
   check writes is held back, and must restore the functions it found on
   every exit: a normal return, a return after the check wrote, and each
   exception. The functions it finds are not always the stock ones: the
   walk can run the capture under CheckWorkers.hold_on, which swaps the same
   formatter while the walk runs ahead of the intern, and a run of rocqchk
   does not show which functions came back there.

   Group H runs each row of [rows] nested in hold_on, and group B with the
   functions of a buffer installed; each checks that the same two closures
   are back ([==]). Group P raises at each point of the capture with the
   test-only switch ROCQCHK_CAPTURE_RAISE, nested in hold_on. CheckDischarged
   reads the switch once, when it loads, so each point runs in a child: this
   binary started again with the point as its one argument and the switch
   set to <point>:failure, which the parent waits for. The test kills no
   process and makes no process group. *)

open OUnit
open Utest
open Coq_checklib

let points = ["entry"; "try"; "tried"; "flush"; "exit"]

let err () = Format.pp_get_formatter_output_functions Format.err_formatter ()

let same (out, flush) (out', flush') = out == out' && flush == flush'

(* [in_hold_on k]: [k] nested in CheckWorkers.hold_on, given the pair of
   functions hold_on installed. *)
let in_hold_on k =
  CheckWorkers.start_holding ();
  CheckWorkers.hold_on ();
  Fun.protect ~finally:CheckWorkers.drop_held (fun () -> k (err ()))

(* A child of group P: the capture of a try that would accept, under
   hold_on, with the switch raising at [point]. Exits 0 when the switch's
   Failure came out and hold_on's functions are back. *)
let child point =
  let code =
    if Sys.getenv_opt "ROCQCHK_CAPTURE_RAISE" <> Some (point ^ ":failure") then 3
    else
      in_hold_on (fun held ->
          let raised = match CheckDischarged.accepted_silently (fun () -> true) with
            | _ -> false
            | exception Failure m -> String.equal m ("rocqchk capture test: " ^ point)
          in
          let back = same (err ()) held in
          Printf.printf "child %s: the switch's Failure raised: %b; hold_on's functions back: %b\n%!"
            point raised back;
          if raised && back then 0 else 1)
  in
  exit code

let () = match Sys.argv with
  | [| _; point |] -> child point
  | _ -> ()

let tests = ref []
let add_test name test = tests := mk_test name (TestCase test) :: !tests

type outcome = Value of bool | Raises of exn

let show = function
  | Value b -> string_of_bool b
  | Raises e -> "raises " ^ Printexc.to_string e

(* The try, and what [accepted_silently] gives for it. *)
let rows = [
  "U1 returns true and writes nothing", (fun () -> true), Value true;
  "U2 writes a line and returns true", (fun () -> Format.eprintf "x@."; true), Value false;
  "U3 writes with no flush and returns true", (fun () -> Format.eprintf "x"; true), Value false;
  "U4 raises Failure", (fun () -> failwith "u4"), Raises (Failure "u4");
  "U5 raises Sys.Break", (fun () -> raise Sys.Break), Raises Sys.Break;
  "U6 returns false", (fun () -> false), Value false;
]

let run_row f want =
  let got = match CheckDischarged.accepted_silently f with
    | v -> Value v
    | exception e -> Raises e
  in
  assert_equal ~printer:show want got

let switch_set = Sys.getenv_opt "ROCQCHK_CAPTURE_RAISE" <> None

let () = add_test "the parent runs with ROCQCHK_CAPTURE_RAISE unset" (fun () ->
    assert_bool "ROCQCHK_CAPTURE_RAISE is set, so every capture raises" (not switch_set))

let () = if not switch_set then begin
    List.iter (fun (name, f, want) ->
        add_test ("H " ^ name) (fun () ->
            in_hold_on (fun held ->
                run_row f want;
                assert_bool "hold_on's functions are back" (same (err ()) held))))
      rows;
    List.iter (fun (name, f, want) ->
        add_test ("B " ^ name) (fun () ->
            let stock = err () in
            let buf = Buffer.create 16 in
            Format.pp_print_flush Format.err_formatter ();
            Format.pp_set_formatter_output_functions Format.err_formatter
              (Buffer.add_substring buf) ignore;
            let mine = err () in
            Fun.protect
              ~finally:(fun () ->
                  let out, flush = stock in
                  Format.pp_set_formatter_output_functions Format.err_formatter out flush)
              (fun () ->
                 run_row f want;
                 assert_bool "the buffer's functions are back" (same (err ()) mine);
                 assert_equal ~printer:Fun.id "" (Buffer.contents buf);
                 Format.eprintf "after@.";
                 assert_equal ~printer:Fun.id "after\n" (Buffer.contents buf))))
      rows;
    List.iter (fun point ->
        add_test ("P " ^ point) (fun () ->
            let env =
              Array.append [| "ROCQCHK_CAPTURE_RAISE=" ^ point ^ ":failure" |] (Unix.environment ())
            in
            let pid =
              Unix.create_process_env Sys.executable_name [| Sys.executable_name; point |] env
                Unix.stdin Unix.stdout Unix.stderr
            in
            match snd (Unix.waitpid [] pid) with
            | Unix.WEXITED 0 -> ()
            | Unix.WEXITED n ->
              assert_failure (Printf.sprintf "the child for %s exited with code %d" point n)
            | Unix.WSIGNALED s | Unix.WSTOPPED s ->
              assert_failure (Printf.sprintf "the child for %s ended by signal %d" point s)))
      points
  end

let () = run_tests __FILE__ (open_log_out_ch __FILE__) (List.rev !tests)
