(* The rules by which rocqchk refuses a crafted .vo file with a clean
   error. Each list below is one unit test, labelled with its
   id; each of its tests is one row of the rule's table, labelled with the
   row's name, so the log reads "TEST SUCCEEDED: <id>:<index>:<row>":

   - UT-namelen: the length of a name in the table of segments
     (ObjFile.check_name_length, ObjFile.name_length_reason);
   - UT-handler: what the reader of the table of segments does with each
     exception (ObjFile.with_table_reader);
   - UT-catch: which exceptions of the opaque accessor the statement report
     turns into an axiom (Check_closure.reported_as_axiom);
   - UT-cut: escaped, bounded texts (System.bounded_text,
     System.bounded_quote);
   - UT-refusal: the refusal's text (MarshalScan.refuse in the context
     CheckLibrary.library_context gives, CheckNames.text,
     CheckLibrary.cycle_reason, CheckLibrary.missing_table_reason);
   - UT-w1: an opaque proof index outside its table
     (CheckLibrary.outside_table_reason);
   - UT-w2: an opaque proof whose table no loaded library holds
     (CheckLibrary.missing_table_reason, refusal_library,
     refusal_file_from). *)

open OUnit

module MarshalScan = Coq_checklib.MarshalScan
module CheckNames = Coq_checklib.CheckNames
module CheckLibrary = Coq_checklib.CheckLibrary
module Check_closure = Coq_checklib.Check_closure

let assert_string ?(msg = "") expected actual =
  assert_equal ~msg ~printer:(Printf.sprintf "%S") expected actual

let a n = String.make n 'a'

let outcome f = match f () with v -> Ok v | exception e -> Error e

let printed e = Pp.string_of_ppcmds (CErrors.print e)

(* The exception [CErrors.anomaly] raises: cErrors.mli does not export
   [Anomaly]. *)
let anomaly = try CErrors.anomaly (Pp.str "x") with e -> e

(* Names. [dirpath "T.X"] is the library T.X; [kername "T.X.q"] the
   constant q of the library T.X. *)
let dirpath = Libnames.dirpath_of_string

let kername s =
  let dp, l = Libnames.split_dirpath (dirpath s) in
  Names.KerName.make (Names.ModPath.MPfile dp) l

(* A constant whose user name is its canonical name ([Same]). *)
let same s = Names.Constant.make1 (kername s)

(* A constant whose user name and canonical name differ ([Dual]). *)
let dual ~user ~canonical =
  let c = Names.Constant.make (kername user) (kername canonical) in
  if Names.KerName.equal (Names.Constant.user c) (Names.Constant.canonical c) then
    assert_failure "the fixture is not a constant of two names";
  c

let assert_dirpath expected actual =
  assert_equal ~cmp:Names.DirPath.equal ~printer:Names.DirPath.to_string expected actual

(* UT-namelen. The first rule that holds decides: negative, past the
   bytes left, longer than the runtime's longest string, else the length
   converted with [to_int]. *)

(* The conversion of a 32-bit runtime: the low 31 bits, the sign from
   bit 30. *)
let to_int32 x = Int64.to_int (Int64.shift_right (Int64.shift_left (Int64.of_int32 x) 33) 33)

let native = (max_int, Int32.to_int)
let bits32 = (16_777_211, to_int32)
let gib4 = 0x1_0000_0000L

let pr_length = function
  | `Name n -> Printf.sprintf "`Name %d" n
  | `Negative -> "`Negative"
  | `Past_end -> "`Past_end"
  | `Too_long -> "`Too_long"

let namelen (name, nlen, left, (max_len, to_int), expected) =
  name >:: fun () ->
    assert_equal ~printer:pr_length expected
      (ObjFile.check_name_length ~left ~max_len ~to_int nlen)

let ut_namelen = "UT-namelen" >::: List.map namelen [
    "zero", 0l, 4096L, native, `Name 0;
    "left-1", 4095l, 4096L, native, `Name 4095;
    "left", 4096l, 4096L, native, `Name 4096;
    "left+1", 4097l, 4096L, native, `Past_end;
    "max-past", 0x7FFFFFFFl, 4096L, native, `Past_end;
    "bit30-past", 0x40000000l, 4096L, native, `Past_end;
    "neg1", 0xFFFFFFFFl, 4096L, native, `Negative;
    "min", 0x80000000l, 4096L, native, `Negative;
    "below-max32", 16_777_210l, gib4, bits32, `Name 16777210;
    "at-max32", 16_777_211l, gib4, bits32, `Name 16777211;
    "over-max32", 16_777_212l, gib4, bits32, `Too_long;
    "bit30-32", 0x40000000l, gib4, bits32, `Too_long;
    "max-32", 0x7FFFFFFFl, gib4, bits32, `Too_long;
    "min-32", 0x80000000l, gib4, bits32, `Negative;
    (* A reader that converts first reads 16. *)
    "bit31-small-32", 0x80000010l, gib4, bits32, `Negative;
    "left-0", 1l, 0L, native, `Past_end;
  ] @ [
    "negative-text" >:: (fun () ->
        assert_string "entry 0 declares a name of -1 bytes"
          (ObjFile.name_length_reason ~entry:0 ~max_len:16777211 0xFFFFFFFFl));
    "too-long-text" >:: (fun () ->
        assert_string
          "entry 2 declares a name of 16777212 bytes, more than this runtime's longest string (16777211)"
          (ObjFile.name_length_reason ~entry:2 ~max_len:16777211 16777212l));
  ]

(* UT-handler. The reader of the table of segments of "F.vo" raises the
   row's exception. *)

let file = "F.vo"

let read_table e = outcome (fun () -> ObjFile.with_table_reader ~file (fun () -> raise e))

let handler_user_error name e text =
  name >:: fun () ->
    match read_table e with
    | Error (CErrors.UserError _ as u) ->
      assert_string ~msg:"the text CErrors.print gives" text (printed u)
    | Error u -> assert_failure ("raised " ^ Printexc.to_string u ^ ", expected a UserError")
    | Ok () -> assert_failure "returned, expected a UserError"

let handler_same name e =
  name >:: fun () ->
    match read_table e with
    | Error e' when e' == e || e' = e -> ()
    | Error e' ->
      assert_failure ("raised " ^ Printexc.to_string e' ^ ", expected " ^ Printexc.to_string e)
    | Ok () -> assert_failure ("returned, expected " ^ Printexc.to_string e)

let handler_bad_vo name e reason =
  name >:: fun () ->
    match read_table e with
    | Error (ObjFile.Bad_vo { bad_file; bad_segment; bad_reason } as b) ->
      assert_string ~msg:"bad_file" file bad_file;
      assert_string ~msg:"bad_segment" "table of segments" bad_segment;
      assert_string ~msg:"bad_reason" reason bad_reason;
      assert_string ~msg:"the text CErrors.print gives"
        (Printf.sprintf "Corrupted file \"F.vo\": segment table of segments: %s. Try to rebuild it." reason)
        (printed b)
    | Error u -> assert_failure ("raised " ^ Printexc.to_string u ^ ", expected Bad_vo")
    | Ok () -> assert_failure "returned, expected Bad_vo"

let magic = { System.filename = file; actual = 0x12345678l; expected = ObjFile.magic_number }
let version = { System.filename = file; actual = 1l; expected = 2l }

let ut_handler = "UT-handler" >::: [
    handler_user_error "eof" End_of_file "F.vo: premature end of file. Try to rebuild it.";
    handler_user_error "failure" (Failure "x") "F.vo: x. Try to rebuild it.";
    handler_user_error "sys-error" (Sys_error "Is a directory") "F.vo: Is a directory. Try to rebuild it.";
    handler_same "magic" (System.Bad_magic_number magic);
    handler_same "version" (System.Bad_version_number version);
    handler_same "bad-vo"
      (ObjFile.Bad_vo { bad_file = file; bad_segment = "table of segments";
                        bad_reason = "entry 0 declares a name of -1 bytes" });
    handler_bad_vo "other-invalid-arg" (Invalid_argument "x")
      "the table of segments does not read: Invalid_argument(\"x\")";
    handler_bad_vo "other-not-found" Not_found "the table of segments does not read: Not_found";
    handler_same "oom" Out_of_memory;
    handler_same "stack" Stack_overflow;
    handler_same "break" Sys.Break;
    handler_same "assert" (Assert_failure ("x", 1, 2));
    handler_same "match" (Match_failure ("x", 1, 2));
    handler_same "anomaly" anomaly;
    handler_same "timeout" Control.Timeout;
    handler_same "equal-functional" (Invalid_argument "equal: functional value");
    "value" >:: (fun () ->
        assert_equal ~printer:string_of_int 42 (ObjFile.with_table_reader ~file (fun () -> 42)));
  ]

(* UT-catch. A refusal passes the catch of the statement report's walk,
   as every critical exception does; a non-critical exception becomes a
   warning and an axiom. *)

let refusal = { MarshalScan.r_file = file; r_library = "T.X"; r_segment = "opaques"; r_reason = "r" }

let catch (name, e, expected) =
  name >:: fun () ->
    assert_equal ~msg:(Printexc.to_string e) ~printer:string_of_bool expected
      (Check_closure.reported_as_axiom e)

let ut_catch = "UT-catch" >::: List.map catch [
    "load-refused", MarshalScan.Load_refused refusal, false;
    "user-error", CErrors.UserError (Pp.str "Cannot access opaque delayed proof."), true;
    "not-found", Not_found, true;
    "failure", Failure "x", true;
    "assert-failure", Assert_failure ("x", 1, 2), false;
    "anomaly", anomaly, false;
    "match-failure", Match_failure ("x", 1, 2), false;
    "break", Sys.Break, false;
    "out-of-memory", Out_of_memory, false;
    "stack-overflow", Stack_overflow, false;
  ]

(* UT-cut. A text longer than the bound is cut, escaped and followed by
   its length; a quoted one is cut inside the quotes. *)

let cut (name, f, expected) = name >:: fun () -> assert_string expected (f ())
let text ~escape n s () = System.bounded_text ~escape n s
let quote n s () = System.bounded_quote n s

let ut_cut = "UT-cut" >::: List.map cut [
    "esc-under", text ~escape:true 4 "a\027b", "a\\027b";
    "esc-at", text ~escape:true 4 "abcd", "abcd";
    "esc-over", text ~escape:true 4 "abcde", "abcd [... 5 bytes]";
    (* The escape is of the first 4 bytes. *)
    "esc-over-ctl", text ~escape:true 4 "\027[31mX", "\\027[31 [... 6 bytes]";
    "raw-under", text ~escape:false 4 "\206\177b", "\206\177b";
    "raw-at", text ~escape:false 4 "abcd", "abcd";
    "raw-over", text ~escape:false 4 "\206\177bcd", "\\206\\177bc [... 5 bytes]";
    "empty", text ~escape:true 4 "", "";
    "v63", text ~escape:true 64 (a 63), a 63;
    "v64", text ~escape:true 64 (a 64), a 64;
    "v65", text ~escape:true 64 (a 65), a 64 ^ " [... 65 bytes]";
    "n1023", text ~escape:true 1024 (a 1023), a 1023;
    "n1024", text ~escape:true 1024 (a 1024), a 1024;
    "n1025", text ~escape:true 1024 (a 1025), a 1024 ^ " [... 1025 bytes]";
    "quote-under", quote 4 "a\"b", "\"a\\\"b\"";
    "quote-over", quote 4 "abcde", "\"abcd\" [... 5 bytes]";
    "bad8", text ~escape:true 4 "\255\254\255\254\255", "\\255\\254\\255\\254 [... 5 bytes]";
  ]

(* UT-refusal. Each reason goes through [MarshalScan.refuse], in the
   context that [CheckLibrary.library_context] gives the segment, which
   renders the library through [CheckNames.text] once; the reason is kept
   as given. *)

let refused ~library ~segment reason =
  let ctx = CheckLibrary.library_context ~route:MarshalScan.Rec ~file library segment in
  match MarshalScan.refuse ctx reason with
  | _ -> assert_failure "MarshalScan.refuse returned"
  | exception MarshalScan.Load_refused r -> r

(* The refusal of the library [library] (printed [shown]) and the segment
   [segment] for [reason]: it keeps the reason whole, and its text is
   [Corrupted file "F.vo": library <shown>, segment <segment>: <reason>.
   Try to rebuild it.] *)
let assert_refusal ~library ~shown ~segment reason =
  let r = refused ~library ~segment reason in
  assert_string ~msg:"the reason of the refusal" reason r.MarshalScan.r_reason;
  assert_string ~msg:"MarshalScan.refusal_text"
    (Printf.sprintf "Corrupted file \"F.vo\": library %s, segment %s: %s. Try to rebuild it."
       shown segment reason)
    (MarshalScan.refusal_text r)

(* A cycle [A; B; A] whose chain, the names joined with " -> ", is [n]
   bytes long: A is 500 bytes, B [n - 1008]. *)
let chain n =
  let a = dirpath ("T." ^ String.make 498 'a') in
  let b = dirpath ("T." ^ String.make (n - 1010) 'b') in
  [a; b; a]

let chain_row name n =
  name >:: fun () ->
    let c = chain n in
    let joined = String.concat " -> " (List.map Names.DirPath.to_string c) in
    assert_equal ~msg:"the length of the fixture's chain" ~printer:string_of_int n (String.length joined);
    let expected =
      "its dependencies form a cycle: "
      ^ (if n <= 1024 then joined else String.sub joined 0 1024 ^ Printf.sprintf " [... %d bytes]" n)
    in
    let reason = CheckLibrary.cycle_reason c in
    assert_string ~msg:"CheckLibrary.cycle_reason" expected reason;
    assert_refusal ~library:(dirpath "T.X") ~shown:"T.X" ~segment:"summary" reason

let long_table = dirpath ("T." ^ String.make 1998 't')
let long_constant = same ("T.X." ^ String.make 1996 'c')

let ut_refusal = "UT-refusal" >::: [
    "text" >:: (fun () ->
        let r = refused ~library:(dirpath "T.X") ~segment:"summary" "r" in
        assert_string "Corrupted file \"F.vo\": library T.X, segment summary: r. Try to rebuild it."
          (MarshalScan.refusal_text r));
    "library-escaped" >:: (fun () ->
        let r = refused ~library:(dirpath "T.\206\177") ~segment:"summary" "r" in
        assert_string "Corrupted file \"F.vo\": library T.\\206\\177, segment summary: r. Try to rebuild it."
          (MarshalScan.refusal_text r));
    chain_row "chain-1023" 1023;
    chain_row "chain-1024" 1024;
    chain_row "chain-1025" 1025;
    "table-library-long" >:: (fun () ->
        let table = Names.DirPath.to_string long_table in
        assert_equal ~msg:"the length of the fixture's library" ~printer:string_of_int 2000 (String.length table);
        let reason =
          CheckLibrary.missing_table_reason ~constant:(same "T.X.q") ~table:long_table ~index:0
        in
        assert_string ~msg:"CheckLibrary.missing_table_reason"
          ("the opaque proof of T.X.q names index 0 of the table of library "
           ^ String.sub table 0 1024 ^ " [... 2000 bytes], which no loaded library holds")
          reason;
        assert_refusal ~library:(dirpath "T.X") ~shown:"T.X" ~segment:"opaques" reason);
    "constant-long" >:: (fun () ->
        let constant = Names.Constant.to_string long_constant in
        assert_equal ~msg:"the length of the fixture's constant" ~printer:string_of_int 2000 (String.length constant);
        let reason =
          CheckLibrary.missing_table_reason ~constant:long_constant ~table:(dirpath "T.Nope") ~index:0
        in
        assert_string ~msg:"CheckLibrary.missing_table_reason"
          ("the opaque proof of " ^ String.sub constant 0 1024
           ^ " [... 2000 bytes] names index 0 of the table of library T.Nope, which no loaded library holds")
          reason;
        assert_refusal ~library:(dirpath "T.X") ~shown:"T.X" ~segment:"opaques" reason);
    "reason-escape-once" >:: (fun () ->
        let piece = CheckNames.text "a\\b\027c" in
        assert_string ~msg:"CheckNames.text" "a\\\\b\\027c" piece;
        assert_refusal ~library:(dirpath "T.X") ~shown:"T.X" ~segment:"summary" piece);
  ]

(* UT-w1: the reason of the refusal of an opaque proof index outside its
   table. *)

(* An index that is a block, as a crafted file read unvalidated can give a
   handle: a reason names it [(not an integer)], never by its address. *)
let block_index : int = Obj.magic (ref 7)

(* Libraries that are not lists of strings, as a crafted file read
   unvalidated can give a handle: an element that is an integer, which
   [DirPath.to_string] would read as a string's header, and one that is a
   block of tag 0, whose words it would copy. A reason names each
   [(not a library name)]. *)
let immediate_table : Names.DirPath.t = Obj.magic [Obj.magic 0]
let block_table : Names.DirPath.t = Obj.magic [Obj.magic (ref 7)]

let ut_w1 = "UT-w1" >::: [
    "w1-index-block" >:: (fun () ->
        assert_string "opaque proof index (not an integer) is outside the table of length 1"
          (CheckLibrary.outside_table_reason ~index:block_index ~length:1));
  ]

(* UT-w2. The library a refusal names is the root of the constant's user
   name, never of its canonical name. *)

let holder = lazy (dual ~user:"T.Holder.q" ~canonical:"T.Target.q")

let lib_x = dirpath "T.X"
let only lib file dp = if Names.DirPath.equal dp lib then Some file else None
let nowhere _ = None

let ut_w2 = "UT-w2" >::: [
    "w2-reason-same" >:: (fun () ->
        assert_string
          "the opaque proof of T.X.q names index 0 of the table of library T.Nope, which no loaded library holds"
          (CheckLibrary.missing_table_reason ~constant:(same "T.X.q")
             ~table:(dirpath "T.Nope") ~index:0));
    "w2-reason-dual" >:: (fun () ->
        assert_string
          "the opaque proof of T.Holder.q (canonical T.Target.q) names index 3 of the table of library T.Nope, which no loaded library holds"
          (CheckLibrary.missing_table_reason ~constant:(Lazy.force holder) ~table:(dirpath "T.Nope") ~index:3));
    "w2-library-same" >:: (fun () ->
        assert_dirpath lib_x (CheckLibrary.refusal_library (same "T.X.q")));
    "w2-library-dual" >:: (fun () ->
        assert_dirpath (dirpath "T.Holder") (CheckLibrary.refusal_library (Lazy.force holder)));
    "w2-file-recorded" >:: (fun () ->
        assert_string "/recorded/X.vo"
          (CheckLibrary.refusal_file_from ~recorded:(only lib_x "/recorded/X.vo")
             ~locate:(fun _ -> Some "/located/X.vo") lib_x));
    "w2-file-located" >:: (fun () ->
        assert_string "/located/X.vo"
          (CheckLibrary.refusal_file_from ~recorded:nowhere ~locate:(only lib_x "/located/X.vo") lib_x));
    "w2-file-none" >:: (fun () ->
        assert_string "no file of library T.X is loaded"
          (CheckLibrary.refusal_file_from ~recorded:nowhere ~locate:nowhere lib_x));
    "w2-index-block" >:: (fun () ->
        assert_string
          "the opaque proof of T.X.q names index (not an integer) of the table of library T.Nope, which no loaded library holds"
          (CheckLibrary.missing_table_reason ~constant:(same "T.X.q")
             ~table:(dirpath "T.Nope") ~index:block_index));
    "w2-table-imm" >:: (fun () ->
        assert_string
          "the opaque proof of T.X.q names index 0 of the table of library (not a library name), which no loaded library holds"
          (CheckLibrary.missing_table_reason ~constant:(same "T.X.q") ~table:immediate_table ~index:0));
    "w2-table-block" >:: (fun () ->
        assert_string
          "the opaque proof of T.X.q names index 0 of the table of library (not a library name), which no loaded library holds"
          (CheckLibrary.missing_table_reason ~constant:(same "T.X.q") ~table:block_table ~index:0));
  ]

let () =
  Utest.run_tests __FILE__ (Utest.open_log_out_ch __FILE__)
    [ut_namelen; ut_handler; ut_catch; ut_cut; ut_refusal; ut_w1; ut_w2]
