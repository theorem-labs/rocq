(* Forge the .vo file of misc/rocqchk_report_names.sh: give
   one Const leaf of a term the user half of an earlier Const leaf of the
   same term, and keep its own canonical half. There, the leaf ax of the
   proof of thm in the implementation of the sealed module M (S:M/thm)
   gets the user half Top.Lib.p, which the leaf p before it holds, and
   keeps the canonical half Top.Lib.M.ax. The helpers, and the value
   layouts they rely on, are those of misc/rocqchk_forge_lib.ml; DECL and
   WHERE are read as misc/rocqchk-name-parts/forge.ml reads them
   (decl_of_string, decl_edits).

   Command:
     forge.ml user SRC OUT DECL WHERE LABEL N FROM
       in each term of WHERE of the declaration DECL of SRC, the Nth (from
       1) Const leaf whose name has a user half labelled LABEL, counted in
       that term in map_constr's order, gets the user half of the first
       Const leaf of the term labelled FROM, which must come before it,
       and keeps its own canonical half (nth_leaf_namer). OUT is written
       only when every term holds both leaves in that order. For each term
       it prints one line

         forging DECL WHERE (TERM): const leaf N of M labelled LABEL (const
           leaf I of the term), after const leaf J labelled FROM: BEFORE ->
           AFTER

       (on one line), where I and J count every Const leaf of the term, and
       BEFORE and AFTER are the leaf's name as user="U" canonical="C", its
       halves as rocqchk prints them (rocq_kn_to_string), quoted as
       CheckNames.quote quotes them. *)

#use "./misc/rocqchk_forge_lib.ml";;

(* In the Const leaves of [t], counted from 1 in map_constr's order: the
   position and the name of the first leaf labelled [from], the position
   of the [nth] leaf labelled [label], and the number of leaves labelled
   [label]. *)
let positions t ~from ~label ~nth =
  let pos = ref 0 and first = ref None and seen = ref 0 and at = ref None in
  ignore
    (map_leaves
       (fun k s ->
         if k = Const_leaf then begin
           incr pos;
           if Option.is_none !first && leaf_labelled Const_leaf from k s then
             first := Some (!pos, leaf_name k s);
           if leaf_labelled Const_leaf label k s then begin
             incr seen;
             if !seen = nth then at := Some !pos
           end
         end;
         s)
       t);
  (!first, !at, !seen)

let user_from ~src ~dst decl_s where label nth from =
  let lines = ref [] in
  let mk what t =
    match positions t ~from ~label ~nth with
    | None, _, _ -> fail "%s %s (%s): no const leaf labelled %s" decl_s where what from
    | _, None, seen ->
      fail "%s %s (%s): %d const leaves labelled %s, and no number %d" decl_s where what seen label nth
    | Some (j, _), Some i, _ when j >= i ->
      fail "%s %s (%s): const leaf %d labelled %s (const leaf %d of the term) is not after the first labelled %s (const leaf %d)"
        decl_s where what nth label i from j
    | Some (j, name), Some i, _ ->
      let user, _ = halves "the leaf's name" name in
      let edit, result =
        nth_leaf_namer Const_leaf label nth (fun n -> (user, snd (halves "the leaf's name" n)))
      in
      let t' = edit t in
      let before, after, m = result () in
      lines :=
        Printf.sprintf
          "forging %s %s (%s): const leaf %d of %d labelled %s (const leaf %d of the term), after const leaf %d labelled %s: %s -> %s"
          decl_s where what nth m label i j from
          (show_name (leaf_name Const_leaf before))
          (show_name (leaf_name Const_leaf after))
        :: !lines;
      t'
  in
  with_unchecked dst (fun unchecked ->
    edit_decl ~src ~dst:unchecked (decl_of_string decl_s) where mk;
    if !lines = [] then fail "%s %s: no term" decl_s where;
    List.iter (say "%s") (List.rev !lines))

let () =
  match List.tl (Array.to_list Sys.argv) with
  | [ "user"; src; dst; decl; where; label; nth; from ] ->
    user_from ~src ~dst decl where label (int_of_string nth) from
  | _ ->
    prerr_endline "usage: ocaml forge.ml user SRC OUT DECL WHERE LABEL N FROM";
    exit 2
