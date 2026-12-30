open OUnit
open Utest
open Names
open Ltac_plugin

(* The optional [?strip] of Tacentries.argument_extend and
   Redexpr.User.create: a value whose type was declared without a stripper is
   named, and is not taken for one that holds no location. *)

let tests = ref []
let add_test name f = tests := mk_test name (TestCase f) :: !tests

let lid = CAst.make ~loc:(Loc.create (Loc.InFile { dirpath = None; file = "/tmp/A.v" }) 3 0 10 11)
    (Id.of_string "x")

let pr _ _ _ _ _ _ = Pp.mt ()

let argument ?strip name : (lident, lident, lident) Genarg.genarg_type =
  fst (Tacentries.argument_extend ~plugin:"strip-test.plugin" ~name ~ignore_kw:false ?strip
         { Tacentries.arg_parsing = Vernacextend.Arg_alias Procq.Prim.identref;
           arg_tag = None;
           arg_intern = Tacentries.ArgInternFun (fun ist v -> (ist, v));
           arg_subst = Tacentries.ArgSubstFun (fun _ v -> v);
           arg_interp = Tacentries.ArgInterpRet;
           arg_printer = (pr, pr, pr) })

let strip wit v =
  Genarg.out_gen (Genarg.glbwit wit) (Genstrip.generic_strip (Genarg.in_gen (Genarg.glbwit wit) v))

let assert_unknown expected f = match f () with
  | _ -> assert_failure "no exception"
  | exception LocStrip.Unknown { what; _ } -> assert_equal ~printer:(fun s -> s) expected what

let () = add_test "argument: no stripper" (fun () ->
    let wit = argument "strip-test-default" in
    assert_unknown "the generic argument strip-test-default" (fun () -> strip wit lid))

let () = add_test "argument: a stripper given" (fun () ->
    let wit = argument ~strip:(Tacentries.ArgStripFun LocStrip.leaf) "strip-test-stripped" in
    assert_bool "location stripped" (Option.is_empty (strip wit lid).CAst.loc))

let reduction ?strip name : (lident, lident) Redexpr.User.user_red =
  Redexpr.User.create ?strip name
    { Redexpr.User.ured_intern = (fun _ v -> v);
      ured_subst = (fun _ v -> v);
      ured_eval = (fun _ -> assert_failure "not run");
      ured_rprint = (fun _ _ _ -> Pp.mt ());
      ured_gprint = (fun _ _ _ -> Pp.mt ()) }

let strip_reduction red =
  let never _ = assert_failure "not run" in
  let env = {
    Redexpr.Intern.strict_check = false;
    local_ref = never;
    global_ref = (fun ?short:_ _ -> never ());
    intern_constr = never;
    ltac_sign = Constrintern.empty_ltac_sign;
    intern_pattern = never;
    pattern_of_glob = never }
  in
  Redexpr.strip_glob_red_expr
    (Redexpr.Intern.intern_red_expr env (Genredexpr.UserRed (Redexpr.User.make red lid)))

let () = add_test "user reduction: no stripper" (fun () ->
    let red = reduction "strip-test-red-default" in
    assert_unknown "the user reduction strip-test-red-default" (fun () -> strip_reduction red))

let () = add_test "user reduction: a stripper given" (fun () ->
    let stripped = ref None in
    let strip id = let id = LocStrip.leaf id in stripped := Some id; id in
    let _ : Redexpr.glob_red_expr = strip_reduction (reduction ~strip "strip-test-red-stripped") in
    match !stripped with
    | Some id -> assert_bool "location stripped" (Option.is_empty id.CAst.loc)
    | None -> assert_failure "the stripper was not called")

let _ = run_tests __FILE__ (open_log_out_ch __FILE__) (List.rev !tests)
