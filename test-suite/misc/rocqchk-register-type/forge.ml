(* Forge the .vo files of rocqchk_register_type.sh: give a parameter the
   body Int 0, the int63 literal 0, and register a constant as the int63
   primitive type, which coqc does only for a parameter that Primitive
   declares. The typing of Int 0 uses the registered constant, so with a
   definition int : Set := Empty_set registered, Int 0 has a type that
   unfolds to Empty_set. Also print, rewrite, rename and repeat a stored
   registration of a primitive inductive type, for
   rocqchk_register_ind_canonical.sh and rocqchk_register_ind_label.sh.
   The helpers, and the value layouts they rely on, are those of
   misc/rocqchk_forge_lib.ml; this file also relies on these, from
   checker/values.ml:

   - compiled_library field 6: comp_retro, a list of retro_action, newest
     first (Safe_typing.add_retroknowledge prepends);
   - retro_action: Register_ind (tag 0) [prim_ind; inductive] |
     Register_type (tag 1) [prim_type; constant];
   - inductive: the tuple [mutual inductive; index];
   - prim_ind: an enum of immediate integers, PIT_bool = 0, PIT_carry 1,
     PIT_pair 2, PIT_cmp 3, PIT_f_cmp 4, PIT_f_class 5
     (kernel/cPrimitives.mli, checker/values.ml v_prim_ind); prim_type: an
     enum, PT_int63 = 0, PT_float64 1, PT_string 2, PT_array 3;
   - mutual inductive, and constant: Same (tag 0) [kn] | Dual (tag 1)
     [user kn; canonical kn];
   - constant_body field 2: Undef is tag 0 [inline], Def tag 1 [term];
   - term: Int is tag 17 [uint63], an immediate integer on a 64-bit
     platform.

   retro, ind-canonical, ind-name and ind-repeat read a constant_body only
   at its fields 2 and 3 (map_cb, cb_inductives), and compiled_library only
   at fields 1 and 6, so that they also read upstream's layout, whose
   constant_body has 10 fields.

   Commands (each but retro writes a new file; the input is left as it is):
     forge.ml int0 LIB.vo OUT.vo LABEL
       the parameter LABEL of the library gets the body Int 0;
     forge.ml register LIB.vo OUT.vo NAME [CANONICAL]
       the library's retroknowledge gets the registration of the constant
       NAME as the int63 type, named with the canonical name CANONICAL if it
       is given. NAME and CANONICAL are full names, such as RegType.Lib.M.int,
       of constants that a declaration of the library names;
     forge.ml client CLIENT.vo LIB.vo LIB_DIRPATH OUT.vo
     forge.ml retro LIB.vo
       print each stored action of the library, in stored order, on one
       line, then "actions: <n>", and nothing else on the standard output:
         Register_ind <k>/<n>: user=<kn> canonical=<kn> index=<i> prim=<prim_ind>
         Register_type <k>/<n>: constant=<kn> prim=<prim_type>
       A Same name prints the same name in both halves of an inductive; the
       constant of a Register_type prints its user half, and its canonical
       half after it, as canonical=<kn>, only when it is a Dual name;
     forge.ml ind-canonical LIB.vo OUT.vo USER CANONICAL
       the one stored Register_ind whose mutual inductive has the user half
       USER gets the mutual inductive Dual (that user half, CANONICAL), in a
       fresh action, also when CANONICAL is USER; every other action stays
       as it is;
     forge.ml ind-name LIB.vo OUT.vo USER NEWUSER CANONICAL
       as ind-canonical, but the fresh action's mutual inductive is Dual
       (NEWUSER, CANONICAL): the registration gets another user name too;
     forge.ml ind-repeat LIB.vo OUT.vo USER CANONICAL first|last
       a fresh copy of that one action, with the mutual inductive Dual (its
       user half, CANONICAL) and the same index and primitive, goes just
       before it (first) or just after it (last) in the stored list.
     forge.ml ind-prim LIB.vo OUT.vo USER PRIM
       a fresh copy of that one action, with the same inductive but the
       primitive PRIM (bool, carry, ...), goes just after it: two entries of
       the user name USER with different primitives.
     forge.ml ind-index LIB.vo OUT.vo USER INDEX
       a fresh copy of that one action, with the same primitive but the
       inductive's index set to INDEX, goes just after it: two entries of the
       same primitive with different inductives.
     USER, NEWUSER and CANONICAL are full names, such as RegInd.Lib.B.
     NEWUSER is the user half, and CANONICAL the canonical half, of an
     inductive that a constant of the library names, in its type or its
     body, in a module, a module type or a functor body too
     (struc_constants); its kernel name, hash included, is taken from
     there. Every command that copies a Register_ind -- ind-canonical,
     ind-name, ind-repeat, ind-prim and ind-index -- writes nothing and
     exits 1 when no stored Register_ind, or more than one, has the user
     half USER; ind-canonical, ind-name and ind-repeat also do when no
     constant of the library names an inductive with the user half NEWUSER
     or the canonical half CANONICAL.

   misc/rocqchk_repeated_label.sh runs int0 and register too,
   misc/rocqchk_register_ind_canonical.sh runs retro, ind-canonical,
   ind-name, ind-repeat and client, and misc/rocqchk_register_ind_label.sh
   runs ind-canonical and retro. *)

#use "./misc/rocqchk_forge_lib.ml";;

(* The kernel name, hash included, of [name] in the library: [project] of
   the first name that [names] (struc_constants) lists for a declaration of
   the library and whose [project] prints as [name]. It is taken from the
   file, never rebuilt. *)
let find_name ?names project disk name =
  List.find_map
    (fun m ->
      let kn = project m in
      if String.equal (kn_to_string kn) name then Some kn else None)
    (struc_constants ?names [] (root_struc disk))

(* The kernel name of the constant named [name] in the library. *)
let find_constant disk name =
  match find_name cst_user disk name with
  | Some kn -> kn
  | None -> fail "no declaration of the library names a constant %s" name

let int0 label disk =
  if Sys.word_size <> 64 then fail "Int 0 is written as a 64-bit immediate integer";
  let root = root_struc disk in
  let cb = constant_of root label in
  expect ~size:1 (label ^ "'s body (Undef)") 0 (field cb 2);
  let int0 = block 17 [| Obj.repr 0 |] in
  set_root_struc disk (struc_update root label (upd 0 (set 2 (block 1 [| int0 |]))));
  say "forging: %s's body becomes Def (Int 0)" label;
  disk

let register name canonical disk =
  let retro = retro_of disk in
  let user = find_constant disk name in
  let cst, named =
    match canonical with
    | None -> block 0 [| user |], ""
    | Some c ->
      let can = find_constant disk c in
      dual user can, " with the canonical name " ^ kn_to_string can
  in
  let action = block 1 [| Obj.repr 0; cst |] in
  say "forging: the library's retroknowledge (%d action(s)) gets Register_type (prim_type 0, %s%s)"
    (List.length (list_of retro)) (kn_to_string user) named;
  with_retro (block 0 [| action; retro |]) disk

(* {1 Registrations of primitive inductive types} *)

(* forge.ml ind-canonical, ind-name and ind-repeat refuse their arguments
   this way: a message on the standard error, exit status 1, and no file
   written. *)
let refuse fmt = Printf.ksprintf (fun s -> prerr_endline ("forge.ml: " ^ s); exit 1) fmt

let prim_ind_names = [| "bool"; "carry"; "pair"; "cmp"; "f_cmp"; "f_class" |]
let prim_type_names = [| "int63_type"; "float64_type"; "string_type"; "array_type" |]

let enum_name what names o =
  if is_block o then fail "%s: expected an immediate integer, found a block" what;
  let n = to_int o in
  if n < 0 || n >= Array.length names then fail "%s: no value %d" what n;
  names.(n)

(* The inductive (mutual inductive, index) of the Register_ind action [a],
   after a check of both layouts. *)
let ind_of_action what a =
  expect ~size:2 what 0 a;
  let ind = field a 1 in
  expect ~size:2 (what ^ "'s inductive") 0 ind;
  if is_block (field ind 1) then fail "%s: the index is not an immediate integer" what;
  ind

let retro file =
  let actions = list_of (retro_of (library_value file)) in
  let n = List.length actions in
  List.iteri
    (fun k a ->
      let what = Printf.sprintf "action %d/%d" (k + 1) n in
      if Obj.is_int a then fail "%s: expected a block, found the integer %d" what (to_int a);
      match tag a with
      | 0 ->
        let ind = ind_of_action what a in
        let user, canonical = halves (what ^ "'s mutual inductive") (field ind 0) in
        say "Register_ind %d/%d: user=%s canonical=%s index=%d prim=%s" (k + 1) n
          (kn_to_string user) (kn_to_string canonical) (to_int (field ind 1))
          (enum_name (what ^ "'s prim_ind") prim_ind_names (field a 0))
      | 1 ->
        expect ~size:2 what 1 a;
        let cst = field a 1 in
        let user, canonical = halves (what ^ "'s constant") cst in
        say "Register_type %d/%d: constant=%s%s prim=%s" (k + 1) n (kn_to_string user)
          (if tag cst = 1 then " canonical=" ^ kn_to_string canonical else "")
          (enum_name (what ^ "'s prim_type") prim_type_names (field a 0))
      | t -> fail "%s: retro_action tag %d" what t)
    actions;
  say "actions: %d" n

(* The one stored Register_ind action whose mutual inductive has the user
   half [user]. *)
let find_ind_action retro user =
  let named a =
    is_block a && tag a = 0
    && (let ind = ind_of_action "a Register_ind action" a in
        let u, _ = halves "a Register_ind action's mutual inductive" (field ind 0) in
        String.equal (kn_to_string u) user)
  in
  match List.filter named (list_of retro) with
  | [ a ] -> a
  | [] -> refuse "no stored Register_ind action has the user name %s" user
  | l -> refuse "%d stored Register_ind actions have the user name %s, not one" (List.length l) user

(* The kernel name, hash included, of the half [name] of a mutual inductive
   that a constant of the library names: the user half, [what] = "user",
   with [half] = fst, or the canonical half, "canonical", with snd. *)
let find_ind_half what half disk name =
  let project m = half (halves "an inductive a constant names" m) in
  match find_name ~names:cb_inductives project disk name with
  | Some kn -> kn
  | None -> refuse "no constant of the library names an inductive with the %s name %s" what name

(* A fresh Register_ind action: [a]'s primitive and index, and the mutual
   inductive Dual ([user], [can]), in fresh blocks. *)
let with_names a user can =
  block 0 [| field a 0; block 0 [| dual user can; field (field a 1) 1 |] |]

(* Where a copying command puts the fresh action: in place of the action it
   copies, or just before it, or just after it. ind-canonical and ind-name
   use Replace, ind-repeat Before or After, and ind-prim and ind-index After. *)
type placement = Replace | Before | After

(* [l] with [fresh] put as [placement] says at the cell that holds [a]; only
   the cells up to that one are copied. *)
let rec place a fresh placement l =
  if Obj.is_int l then fail "the Register_ind action is not in the action list"
  else if field l 0 == a then
    match placement with
    | Replace -> set 0 fresh l
    | Before -> block 0 [| fresh; l |]
    | After -> upd 1 (fun tl -> block 0 [| fresh; tl |]) l
  else upd 1 (place a fresh placement) l

(* forge.ml ind-canonical (Replace), ind-name (Replace, with [new_user]) and
   ind-repeat (Before, After): a fresh action, the one stored Register_ind
   of [user] with the mutual inductive Dual (the user half [new_user] if it
   is given, else its own user half, [canonical]), put as [placement]
   says. *)
let ind_action ?new_user placement user canonical disk =
  let retro = retro_of disk in
  let a = find_ind_action retro user in
  let new_user =
    match new_user with
    | None -> cst_user (field (field a 1) 0)
    | Some name -> find_ind_half "user" fst disk name
  in
  let can = find_ind_half "canonical" snd disk canonical in
  let fresh = with_names a new_user can in
  let named =
    Printf.sprintf "the mutual inductive Dual (%s, %s)" (kn_to_string new_user) (kn_to_string can)
  in
  let () =
    match placement with
    | Replace -> say "forging: the Register_ind of %s gets %s" user named
    | Before -> say "forging: a copy of the Register_ind of %s, with %s, goes just before it" user named
    | After -> say "forging: a copy of the Register_ind of %s, with %s, goes just after it" user named
  in
  with_retro (place a fresh placement retro) disk

(* The enum of a primitive inductive type name (prim_ind_names, the order of
   checker/values.ml v_prim_ind). *)
let prim_ind_index name =
  let rec go i =
    if i >= Array.length prim_ind_names then refuse "no primitive inductive type %s" name
    else if prim_ind_names.(i) = name then i else go (i + 1)
  in
  go 0

(* forge.ml ind-prim: a fresh copy of the one stored Register_ind of [user],
   with the same inductive but the primitive [prim] (another one, so that
   get_retroknowlege's check_prm refuses two entries of the same user name
   with different primitives), just after it. *)
let ind_prim prim user disk =
  let retro = retro_of disk in
  let a = find_ind_action retro user in
  let fresh = block 0 [| Obj.repr (prim_ind_index prim); field a 1 |] in
  say "forging: a copy of the Register_ind of %s, with the primitive %s, goes just after it" user prim;
  with_retro (place a fresh After retro) disk

(* forge.ml ind-index: a fresh copy of the one stored Register_ind of [user],
   with the same primitive but the index [index] (another one, so that
   Primred.check_same_inds refuses two entries of the same primitive with
   different inductives), just after it. *)
let ind_index index user disk =
  let retro = retro_of disk in
  let a = find_ind_action retro user in
  let fresh = block 0 [| field a 0; upd 1 (fun _ -> Obj.repr index) (field a 1) |] in
  say "forging: a copy of the Register_ind of %s, with the index %d, goes just after it" user index;
  with_retro (place a fresh After retro) disk

let () =
  match List.tl (Array.to_list Sys.argv) with
  | [ "int0"; src; dst; label ] -> rewrite_vo ~src ~dst [ "library", int0 label ]
  | [ "register"; src; dst; name ] -> rewrite_vo ~src ~dst [ "library", register name None ]
  | [ "register"; src; dst; name; canonical ] ->
    rewrite_vo ~src ~dst [ "library", register name (Some canonical) ]
  | [ "client"; src; lib; lib_dp; dst ] -> client ~src ~lib ~lib_dp ~dst
  | [ "retro"; src ] -> retro src
  | [ "ind-canonical"; src; dst; user; canonical ] ->
    rewrite_vo ~src ~dst [ "library", ind_action Replace user canonical ]
  | [ "ind-name"; src; dst; user; new_user; canonical ] ->
    rewrite_vo ~src ~dst [ "library", ind_action ~new_user Replace user canonical ]
  | [ "ind-repeat"; src; dst; user; canonical; ("first" | "last" as where) ] ->
    let placement = if where = "first" then Before else After in
    rewrite_vo ~src ~dst [ "library", ind_action placement user canonical ]
  | [ "ind-prim"; src; dst; user; prim ] ->
    rewrite_vo ~src ~dst [ "library", ind_prim prim user ]
  | [ "ind-index"; src; dst; user; index ] ->
    rewrite_vo ~src ~dst [ "library", ind_index (int_of_string index) user ]
  | _ ->
    prerr_endline
      "usage: ocaml forge.ml int0 LIB.vo OUT.vo LABEL\n\
      \       | register LIB.vo OUT.vo NAME [CANONICAL]\n\
      \       | client CLIENT.vo LIB.vo LIB_DIRPATH OUT.vo\n\
      \       | retro LIB.vo\n\
      \       | ind-canonical LIB.vo OUT.vo USER CANONICAL\n\
      \       | ind-name LIB.vo OUT.vo USER NEWUSER CANONICAL\n\
      \       | ind-repeat LIB.vo OUT.vo USER CANONICAL first|last\n\
      \       | ind-prim LIB.vo OUT.vo USER PRIM | ind-index LIB.vo OUT.vo USER INDEX";
    exit 2
