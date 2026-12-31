(* stripped.exe F.vo

   F.vo is compiled without -write-interface, so its objects hold their
   source positions. Compares each of them with the object that the option
   stores in its place, value by value. They may differ only where the first
   holds a [Loc.t option] and the second [None], or a [Loc.t] and the fixed
   location. Then checks that no stripped object holds the file name of a
   position that was removed from any of them, and that the canonical form of
   the library is the library but for the trees of its levels and constraints.
   Prints a line "KIND<tab>POSITIONS REMOVED" for each kind of object, and exits
   1 after a line that starts with DIFFER or KEPT. *)

open Libobject

let bad = ref false
let removed : (string, int) Hashtbl.t = Hashtbl.create 17
let sources : (string, unit) Hashtbl.t = Hashtbl.create 1

let say fmt = Printf.ksprintf (fun s -> bad := true; print_endline s) fmt

let is_loc v =
  Obj.is_block v && Obj.tag v = 0 && Obj.size v = 7
  && (let file = Obj.field v 0 in
      Obj.is_int file || (Obj.tag file = 0 && Obj.size file = 2))
  && List.for_all (fun i -> Obj.is_int (Obj.field v i)) [1; 2; 3; 4; 5; 6]

let is_some_loc v =
  Obj.is_block v && Obj.tag v = 0 && Obj.size v = 1 && is_loc (Obj.field v 0)

let fixed = Obj.repr LocStrip.fixed

let remove kind loc =
  Hashtbl.replace removed kind (Hashtbl.find removed kind + 1);
  match (Obj.obj loc : Loc.t).fname with
  | Loc.InFile { file; _ } -> Hashtbl.replace sources file ()
  | Loc.ToplevelInput -> ()

let compare_values kind a b =
  let rec go a b =
    if a == b then ()
    else if is_loc a && b == fixed then remove kind a
    else if is_some_loc a && b == Obj.repr None then remove kind (Obj.field a 0)
    else if Obj.is_int a || Obj.is_int b || Obj.tag a <> Obj.tag b then
      say "DIFFER %s: the shape of a value" kind
    else if Obj.tag a >= Obj.no_scan_tag then
      (if compare a b <> 0 then say "DIFFER %s: a string or a number" kind)
    else if Obj.size a <> Obj.size b then say "DIFFER %s: the size of a block" kind
    else for i = 0 to Obj.size a - 1 do go (Obj.field a i) (Obj.field b i) done
  in
  go a b

let compare_objects (a : obj) (b : obj) =
  let kind = object_name a in
  if not (Hashtbl.mem removed kind) then Hashtbl.add removed kind 0;
  compare_values kind (Obj.repr a) (Obj.repr b)

let check_none_kept (b : obj) =
  let where = Marshal.to_string b [] in
  Hashtbl.iter (fun what () ->
      if CString.string_contains ~where ~what then
        say "KEPT %s: a position in %s" (object_name b) what)
    sources

let rec atoms o acc = match o with
  | AtomicObject o -> o :: acc
  | ModuleObject (_, (_, alg)) | ModuleTypeObject (_, (_, alg)) | IncludeObject alg ->
    (match alg with Objs l -> List.fold_right atoms l acc | Ref _ -> acc)
  | KeepObject (_, { keep_objects = l }) | EscapeObject (_, { escape_objects = l }) ->
    List.fold_right atoms l acc
  | ExportObject _ -> acc

(* [Declaremods.library_objects] is abstract. *)
let library_atoms (objs : Declaremods.library_objects) =
  let (l, { keep_objects }, { escape_objects }) :
    Libobject.t list * keep_objects * escape_objects = Obj.magic objs in
  List.fold_right atoms (l @ keep_objects @ escape_objects) []

let check_canonical lib =
  let constraints lib = snd (Safe_typing.univs_of_library (Obj.obj (Obj.field lib 0))) in
  let old = constraints lib in
  let written = MarshalCanon.canonical_with ~old ~fresh:(Library.sorted_context_set old) lib in
  let stored = constraints written in
  if not (Univ.ContextSet.equal old stored) then say "DIFFER constraints";
  if compare (MarshalCanon.canonical_with ~old:stored ~fresh:old written) lib <> 0 then
    say "DIFFER library: its canonical form"

let () =
  let file = ObjFile.open_in ~file:Sys.argv.(1) in
  let lib, _ = ObjFile.marshal_in_segment file ~segment:(ObjFile.make_id "library") in
  ObjFile.close_in file;
  (* Library.library_disk: the compiled library, then the objects of the
     syntactic phase and those of the interpretation phase. *)
  let after = List.concat_map (fun i ->
      let objs = Obj.obj (Obj.field lib i) in
      let after = library_atoms (Declaremods.strip_locations objs) in
      List.iter2 compare_objects (library_atoms objs) after;
      after)
      [1; 2]
  in
  List.iter check_none_kept after;
  check_canonical lib;
  Hashtbl.iter (Printf.printf "%s\t%d\n") removed;
  if !bad then exit 1
