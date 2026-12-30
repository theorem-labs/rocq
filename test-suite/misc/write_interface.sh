#!/usr/bin/env bash

# rocq compile -write-interface writes F.vos beside F.vo, the interface of
# the library: the summary, library and vm segments of the .vo byte for
# byte, and an opaque table of as many entries, all empty. Under the flag no
# object of the library stores a source position, the fresh universe levels are
# numbered by place, and the bytes of a segment depend on its value alone, so
# that an edit of an opaque proof leaves the interface as it was.
#
# T1: the interface's opaque entries are all empty, and its other segments
#     are the .vo's.
# T2: a comment and a layout shift above every line leave the .vo and the
#     interface byte-equal; an edit of an opaque proof that changes its universe
#     constraints, and an edit of the statement, change the interface.
# T3: a file compiled against its import's interface, laid at the import's
#     .vo path with no other copy of the import, compiles, and rocqchk over
#     the import's real .vo and the file's .vo passes and names the axiom
#     that only the import's opaque proof uses.
# T4: the objects of the corpus of T2 (write_interface/Corpus.v) and the same
#     objects stripped are equal but for the positions, none is left, and the
#     corpus holds a position in each kind of object that the test lists. The
#     library that is written equals the stripped one but for the trees of its
#     levels and constraints, which hold the same ones
#     (write_interface/stripped.ml). rocqchk passes on it.
# T5: without the flag, each .glob is byte-equal to the one that the build
#     installed at $ROCQ_BASE_PREFIX writes, the build of the branch this
#     change is on, and each .vo holds the same values but for the digests
#     of its dependencies (write_interface/same_but_deps.ml says why those
#     differ). T5 runs only where ROCQ_BASE_PREFIX is set.
# T6: the levels that the goals of par: make do not depend on the tactic
#     workers.
# T7: an edit of an opaque proof that keeps its constraints leaves the interface
#     byte-equal, whatever command follows the proof and whatever commands stand
#     in it, in a file and in one that Load reads; a query leaves both files as
#     they were.
# T8: a polymorphic constant whose levels come from two commands binds them in
#     the same order with the flag and without it.
# T9: an object that holds a value with no stripper is refused by name and
#     kind, and no file is written.
# T10: an interface of an earlier compilation is gone where the .vo cannot be
#     written.
# T11: -vos, -vok and -async-proofs are refused, and no file is written.
# T12: an opaque proof that uses names, terms and constraints of the file after
#     it, or makes levels that it does not keep, leaves the interface
#     byte-equal: neither what the library shares nor the order of its levels
#     and constraints shows them.
# T13: the numbers of the commands in a proof and after it do not depend on how
#     many numbers its tactics take, on a query or a failing command between
#     two of them, or on how many commands there are, and Undo and Reset leave
#     those after the proof as they were.
# T14: Print Universes names the constant that a constraint comes from in the
#     file itself, and the library in a file that imports it.

set -u

export PATH="$BIN:$PATH"

S=misc/write_interface
D=misc/tmp_write_interface
rm -rf "$D"
mkdir -p "$D"

rc=0
fail () { printf 'write_interface: %s\n' "$1"; rc=1; }

compile () { # compile DIR NAME [option...]: compile DIR/NAME.v as Lib.NAME
  local d=$1 n=$2; shift 2
  if ! rocq c -q -R "$d" Lib "$@" "$d/$n.v" > "$d/$n.out" 2>&1; then
    cat "$d/$n.out"
    return 1
  fi
}

segments () { # segments FILE: the lines of segments.ml for FILE, in FILE.seg
  ocaml "$S/segments.ml" "$1" > "$1.seg" 2>&1 || { cat "$1.seg"; return 1; }
}

seg () { # seg FILE NAME: the line of segment NAME in FILE.seg
  grep "^$2 " "$1.seg"
}

differ () { # differ A B: the segments in which A and B differ, for a message
  segments "$1" && segments "$2" && diff "$1.seg" "$2.seg" | sed -n 's/^[<>] //p' | tr '\n' ' '
}

first () { # first LABEL DIR NAME: compile DIR/NAME.v to DIR/first.vo and DIR/first.vos
  compile "$2" "$3" -write-interface || { fail "$1: $3.v does not compile with -write-interface"; return 1; }
  mv "$2/$3.vo" "$2/first.vo" && mv "$2/$3.vos" "$2/first.vos"
}

same_files () { # same_files LABEL DIR NAME WHAT [option...]: both files are the first ones
  local l=$1 d=$2 n=$3 what=$4 ext; shift 4
  compile "$d" "$n" -write-interface "$@" || { fail "$l: $n.v does not compile after $what"; return; }
  for ext in vo vos; do
    cmp -s "$d/first.$ext" "$d/$n.$ext" \
      || fail "$l: $what changes the .$ext: $(differ "$d/first.$ext" "$d/$n.$ext")"
  done
}

same_interface () { # same_interface LABEL DIR NAME WHAT: the .vos is the first one, and the .vo is not
  compile "$2" "$3" -write-interface || { fail "$1: $3.v does not compile after $4"; return; }
  cmp -s "$2/first.vo" "$2/$3.vo" && fail "$1: $4 leaves the .vo as it was"
  cmp -s "$2/first.vos" "$2/$3.vos" \
    || fail "$1: $4 changes the .vos: $(differ "$2/first.vos" "$2/$3.vos")"
}

other_interface () { # other_interface LABEL DIR NAME WHAT: the .vos is not the first one
  compile "$2" "$3" -write-interface || { fail "$1: $3.v does not compile after $4"; return; }
  cmp -s "$2/first.vos" "$2/$3.vos" && fail "$1: $4 leaves the .vos as it was"
}

# T1
t1 () {
  local d=$D/t1
  mkdir -p "$d" && cp "$S/A.v" "$d/"
  compile "$d" A -write-interface || { fail "T1: A.v does not compile with -write-interface"; return; }
  [ -f "$d/A.vos" ] || { fail "T1: -write-interface wrote no A.vos"; return; }
  segments "$d/A.vo" && segments "$d/A.vos" || { fail "T1: the segments cannot be read"; return; }
  local s a b vo_entries vo_filled vos_entries vos_filled
  [ "$(cut -d' ' -f1 "$d/A.vo.seg")" = "$(cut -d' ' -f1 "$d/A.vos.seg")" ] \
    || fail "T1: A.vos has the segments $(cut -d' ' -f1 "$d/A.vos.seg" | tr '\n' ' '), A.vo $(cut -d' ' -f1 "$d/A.vo.seg" | tr '\n' ' ')"
  for s in $(cut -d' ' -f1 "$d/A.vo.seg"); do
    case $s in opaques|opaque-entries) continue ;; esac
    a=$(seg "$d/A.vo" $s); b=$(seg "$d/A.vos" $s)
    [ "$a" = "$b" ] || fail "T1: segment $s: '$b' in A.vos, '$a' in A.vo"
  done
  read -r _ vo_entries vo_filled < <(seg "$d/A.vo" opaque-entries)
  read -r _ vos_entries vos_filled < <(seg "$d/A.vos" opaque-entries)
  [ "${vo_filled:-0}" -gt 0 ] || fail "T1: the opaque table of A.vo holds no proof"
  [ -n "${vo_entries:-}" ] && [ "${vos_entries:-}" = "$vo_entries" ] && [ "${vos_filled:-}" = 0 ] \
    || fail "T1: A.vos has ${vos_entries:-no} opaque entries, ${vos_filled:-none} filled; A.vo has ${vo_entries:-no}: the interface needs as many, none filled"
}

# T2
t2_layout () {
  local d=$D/t2
  mkdir -p "$d"
  cp "$S/Corpus.v" "$d/Corpus.v"
  first T2 "$d" Corpus || return
  awk '{ print "(* a comment above *)"; print "   " $0 }' "$S/Corpus.v" > "$d/Corpus.v"
  same_files T2 "$d" Corpus "a comment and layout shift"
}

qed_file () { # qed_file DIR STATEMENT TERM: DIR/Q.v
  cat > "$1/Q.v" <<EOF
Universe U1 U2.
Lemma edited : $2.
Proof. exact ($3). Qed.
EOF
}

t2_qed () {
  local d=$D/t2q
  mkdir -p "$d"
  qed_file "$d" True I
  first T2 "$d" Q || return
  qed_file "$d" True 'let f := fun (T : Type@{U1}) => (T : Type@{U2}) in I'
  other_interface T2 "$d" Q "a constraint that only the proof asks for"
  qed_file "$d" 'True /\ True' 'conj I I'
  other_interface T2 "$d" Q "a new statement"
}

# T3
t3 () {
  local d=$D/t3
  mkdir -p "$d/full" "$d/iface" "$d/check"
  cp "$S/A.v" "$d/full/"
  compile "$d/full" A -write-interface || { fail "T3: A.v does not compile with -write-interface"; return; }
  # the interface at A.vo's path, and no other copy of A
  cp "$d/full/A.vos" "$d/iface/A.vo" && cp "$S/Imp.v" "$d/iface/" || { fail "T3: no A.vos"; return; }
  compile "$d/iface" Imp || { fail "T3: Imp.v does not compile against the interface of A"; return; }
  cp "$d/full/A.vo" "$d/iface/Imp.vo" "$d/check/"
  if ! rocqchk -silent -o -R "$d/check" Lib Lib.Imp > "$d/rocqchk.out" 2>&1; then
    cat "$d/rocqchk.out"
    fail "T3: rocqchk refuses A.vo and the Imp.vo compiled against the interface"
    return
  fi
  sed -n '/^\* Axioms:/,/^\* Constants/ s/^    //p' "$d/rocqchk.out" > "$d/axioms"
  grep -qx 'Lib.A.secret' "$d/axioms" \
    || { cat "$d/rocqchk.out"; fail "T3: rocqchk names no axiom Lib.A.secret, which a_lemma's proof uses"; }
}

# T4
t4 () {
  local d=$D/t4 kind n
  mkdir -p "$d"
  cp "$S/Corpus.v" "$S/stripped.ml" "$d/"
  compile "$d" Corpus || { fail "T4: Corpus.v does not compile"; return; }
  local ocamlfind flags p=rocq-runtime.plugins
  ocamlfind=$(rocq -config | sed -n 's/^OCAMLFIND=//p')
  flags=$(rocq -config | sed -n 's/^CAMLFLAGS=//p')
  # shellcheck disable=SC2086
  "${ocamlfind:-ocamlfind}" opt $flags -rectypes -w -a -linkall -linkpkg \
      -package rocq-runtime.toplevel,$p.firstorder,$p.ltac,$p.ltac2,$p.ltac2_ltac1,$p.ssreflect \
      "$d/stripped.ml" -o "$d/stripped.exe" > "$d/build.out" 2>&1 \
    || { cat "$d/build.out"; fail "T4: stripped.ml does not build"; return; }
  "$d/stripped.exe" "$d/Corpus.vo" > "$d/stripped.out" 2>&1 \
    || { cat "$d/stripped.out"; fail "T4: what is written for Corpus.vo differs from it in more than its positions, or keeps one"; }
  compile "$d" Corpus -write-interface || { fail "T4: Corpus.v does not compile with -write-interface"; return; }
  rocqchk -silent -o -R "$d" Lib Lib.Corpus > "$d/rocqchk.out" 2>&1 \
    || { cat "$d/rocqchk.out"; fail "T4: rocqchk refuses the Corpus.vo of -write-interface"; }
  while read -r kind; do
    n=$(awk -F '\t' -v k="$kind" '$1 == k { print $2 }' "$d/stripped.out")
    [ "${n:-0}" -gt 0 ] || fail "T4: Corpus.v holds no position in an object of kind $kind"
  done <<'EOF'
ABBREVIATION
AUTOHINT
CONSTANT
Firstorder default solver
GENERALIZED-IDENT
HINT_REWRITE_GLOBAL
INDUCTIVE
NOTATION
NOTATION-TOGGLE
PRIM-TOKEN-INTERP
Program tactic
TAC-DEFINITION
TAC-REDEFINITION
TAC2-ABBREVIATION
TAC2-DEFINITION
TAC2-NOTATION
TAC2-NOTATION-INTERP
TAC2-REDEFINITION
TacticGrammar
TacticSyntax
VIEW_ADAPTOR_DB
EOF
}

# T5
t5 () {
  if [ -z "${ROCQ_BASE_PREFIX:-}" ]; then
    echo "write_interface: T5 not run: ROCQ_BASE_PREFIX is not set"
    return
  fi
  local d=$D/t5 n f
  mkdir -p "$d/base"
  cp "$S/A.v" "$S/Corpus.v" "$d/"
  for n in A Corpus; do
    if ! env -u ROCQLIB -u COQLIB -u ROCQRUNTIMELIB OCAMLPATH="$ROCQ_BASE_PREFIX/lib" \
         CAML_LD_LIBRARY_PATH="$ROCQ_BASE_PREFIX/lib/stublibs" \
         "$ROCQ_BASE_PREFIX/bin/rocq" c -q -R "$d" Lib "$d/$n.v" > "$d/base/$n.out" 2>&1; then
      cat "$d/base/$n.out"
      fail "T5: the base build does not compile $n.v"
      return
    fi
    mv "$d/$n.vo" "$d/$n.glob" "$d/base/"
  done
  for n in A Corpus; do
    compile "$d" $n || { fail "T5: $n.v does not compile without the flag"; return; }
    if ! ocaml "$S/same_but_deps.ml" "$d/base/$n.vo" "$d/$n.vo" > "$d/$n.same" 2>&1; then
      fail "T5: $n.vo differs from the base build's, but for the digests of its dependencies, in: $(cat "$d/$n.same")"
    fi
    cmp -s "$d/base/$n.glob" "$d/$n.glob" || fail "T5: $n.glob differs from the base build's"
    [ -e "$d/$n.vos" ] && fail "T5: a compilation without the flag wrote $n.vos"
  done
  echo "write_interface: T5: the .vo and .glob of A.v and Corpus.v compared with those of $ROCQ_BASE_PREFIX"
}

refused () { # refused LABEL DIR NAME TEXT [option...]: no file, and an error that says TEXT
  local l=$1 d=$2 n=$3 text=$4 f; shift 4
  if rocq c -q -R "$d" Lib -write-interface "$@" "$d/$n.v" > "$d/$n.out" 2>&1; then
    fail "$l: $n.v compiles with -write-interface $*"
  elif ! tr -s ' \n' '  ' < "$d/$n.out" | grep -qF -e "$text"; then
    cat "$d/$n.out"; fail "$l: the error of $n.v with -write-interface $* does not say: $text"
  fi
  for f in "$d/$n.vo" "$d/$n.vos" "$d/$n.vok"; do
    [ ! -e "$f" ] || { fail "$l: a refused compilation wrote $f"; rm -f "$f"; }
  done
}

# T6
t6 () {
  local d=$D/t6 options
  mkdir -p "$d"
  cat > "$d/P.v" <<'EOF'
Definition p : (Type * Type) * (Type * Type).
Proof.
  split; split.
  par: exact (Type -> Type).
Defined.

Definition after := Type.
EOF
  first T6 "$d" P || return
  for options in '' '-async-proofs-tac-j 0' '-async-proofs-tac-j 4'; do
    # shellcheck disable=SC2086
    same_files T6 "$d" P "a second compilation with par: ($options)" $options
  done
}

# T7
crossing_file () { # crossing_file FILE PROOF: the lemma with this proof, directly before each kind of command
  local follower n=0
  {
    printf '%s\n' 'Set Nested Proofs Allowed.' 'Create HintDb crossing.' 'Lemma by_name : True.' 'Proof. exact I. Qed.'
    while IFS= read -r follower; do
      n=$((n + 1))
      echo "Module M$n."
      [ "$follower" != 'End S.' ] || echo 'Section S.'
      printf '%s\n' 'Lemma edited : (True -> True) -> True.' "$2" "$follower" "End M$n."
    done <<'EOF'
Definition after := Type.
Hint Extern 0 True => exact I : crossing.
Hint Resolve by_name : crossing.
Lemma after : forall A : Type, A -> A. Proof. intros A x; exact x. Qed.
End S.

EOF
    echo 'Definition last := Type.'
  } > "$1"
}

t7_in () { # t7_in DIR FILE WHERE [EDITS]: DIR/X.v is FILE, or loads it
  local d=$1 file=$2 where=$3 what proof
  local levels='try (pose (f := fun A B C : Type => A); fail).' keys='assert (T : True) by auto.'
  local base='Proof. intros H. exact (let n := 0 in I). Qed.'
  local kept='Hint Resolve by_name : crossing.
    Lemma nested : forall A : Type, A -> A. Proof. intros A x; exact x. Qed.
    Definition kept := Type.'
  crossing_file "$file" "$base"
  first T7 "$d" X || return
  while IFS='|' read -r what proof; do
    [ -n "$what" ] || continue
    crossing_file "$file" "$proof"
    same_interface T7 "$d" X "$what $where"
  done <<EOF
Proof term for a script|Proof (fun _ => I).
Proof term with more levels and hint keys|Proof (fun H => ltac:(${levels%.}; auto using I)).
a script with more levels|Proof. intros H. $levels exact I. Qed.
a script with more hint keys|Proof. intros H. $keys exact I. Qed.
a script with a nested proof and its Abort|Proof. intros H. Lemma inner : Type. Proof. exact (Type -> Type). Abort. exact I. Qed.
${4-}
EOF
  crossing_file "$file" "$base Check (Type -> Type). Print Assumptions edited."
  same_files T7 "$d" X "a query $where"
  crossing_file "$file" "Proof. intros H. $kept exact (let n := 0 in I). Qed."
  first T7 "$d" X || return
  crossing_file "$file" "Proof. intros H. $levels $keys $kept exact I. Qed."
  same_interface T7 "$d" X "a script with more levels and hint keys around other commands $where"
  crossing_file "$file" "Proof. intros H. $kept Admitted."
  first T7 "$d" X || return
  crossing_file "$file" "Proof. intros H. $levels $keys $kept Admitted."
  same_files T7 "$d" X "an admitted script with more levels and hint keys around other commands $where"
}

t7 () {
  local d=$D/t7
  mkdir -p "$d/file" "$d/load"
  # Through Load, abstract leaves its lemma in the library, and Fail takes the file back to the start of Load.
  t7_in "$d/file" "$d/file/X.v" "in a file" 'a script with abstract|Proof. intros H. abstract (exact I). Qed.
a script with Set and Fail|Proof. Local Set Printing All. Fail Definition none := (0 : Type). intros H. exact I. Qed.'
  printf '%s\n' 'Load Loaded.' 'Definition after_load := Type.' > "$d/load/X.v"
  t7_in "$d/load" "$d/load/Loaded.v" "in a loaded file"
}

# T8
t8 () {
  local d=$D/t8
  mkdir -p "$d"
  cat > "$d/O.v" <<'EOF'
Set Universe Polymorphism.

Program Definition p (A B : Type) : Type := _.
Next Obligation. try intros A B; exact (A -> B -> Type). Defined.

Set Printing Universes.
Print p.
EOF
  compile "$d" O || { fail "T8: O.v does not compile"; return; }
  mv "$d/O.out" "$d/without.out"
  compile "$d" O -write-interface || { fail "T8: O.v does not compile with -write-interface"; return; }
  grep -q '^p@{' "$d/without.out" || { cat "$d/without.out"; fail "T8: Print shows no universe instance"; }
  cmp -s "$d/without.out" "$d/O.out" \
    || { diff "$d/without.out" "$d/O.out"; fail "T8: the levels of a polymorphic constant are bound in another order"; }
}

# T9
t9 () {
  local d=$D/t9
  mkdir -p "$d"
  # the raw value of an ssreflect argument has no stripper
  cat > "$d/R.v" <<'EOF'
From Corelib Require Import ssreflect.
Ltac kept := move=> /ltac:(move=> x).
EOF
  compile "$d" R || { fail "T9: R.v does not compile without the flag"; return; }
  rm -f "$d/R.vo" "$d/R.vos" "$d/R.vok"
  refused T9 "$d" R 'the object "kept" of kind TAC-DEFINITION'
  grep -q 'line 2, characters' "$d/R.out" || { cat "$d/R.out"; fail "T9: the error does not say where the object is"; }
}

# T10
t10 () {
  local d=$D/t10
  mkdir -p "$d/A.vo"   # a directory, so that the .vo cannot be written
  cp "$S/A.v" "$d/"
  echo old > "$d/A.vos"
  rocq c -q -R "$d" Lib -write-interface "$d/A.v" > "$d/A.out" 2>&1 \
    && fail "T10: a .vo was written over a directory"
  [ ! -e "$d/A.vos" ] || fail "T10: the interface of an earlier compilation is left where the .vo is not written"
}

# T11
t11 () {
  local d=$D/t11
  mkdir -p "$d"
  cp "$S/A.v" "$d/"
  refused T11 "$d" A '-write-interface is incompatible with -vos and -vok' -vos
  refused T11 "$d" A '-write-interface is incompatible with -vos and -vok' -vok
  refused T11 "$d" A '-write-interface is incompatible with -async-proofs' -async-proofs on
}

# T12
noise_file () { # noise_file FILE PROOF: a lemma with this proof, and the corpus after it
  {
    printf '%s\n' 'Universes V1 V2 V3 V4.' 'Lemma edited : True.' 'Proof.' "$2" 'Qed.'
    cat "$S/Corpus.v"
    cat <<'EOF'
Notation pno := plus_n_O.
Definition uses_pno := plus_n_O.
#[export] Hint Resolve plus_n_O eq_sym : corpus_db.
Definition by_match (n : nat) := match n with 0 => 0 | S m => m end.
Definition on_bool (b : bool) := match b with true => false | false => true end.
Definition up := fun T : Type@{V1} => (T : Type@{V2}).
Definition up2 := fun T : Type@{V3} => (T : Type@{V4}).
Lemma later : forall n, n = n + 0. Proof. auto with corpus_db. Qed.
EOF
  } > "$1"
}

order_file () { # order_file FILE PROOF: a lemma with this proof, and one lemma for each constraint
  local i j
  {
    printf '%s\n' 'Universes W1 W2 W3 W4 W5 W6 W7 W8.' 'Lemma edited : True.' 'Proof.' "$2" 'Qed.'
    for i in 1 2 3 4 5 6 7; do
      for j in $(seq $((i + 1)) 8); do
        echo "Lemma l$i$j : True. Proof. exact (let _ := fun T : Type@{W$i} => (T : Type@{W$j}) in I). Qed."
      done
    done
  } > "$1"
}

t12 () {
  local d=$D/t12 p
  mkdir -p "$d"
  noise_file "$d/N.v" 'exact I.'
  first T12 "$d" N || return
  noise_file "$d/N.v" '
  pose (f := fun n : nat => match n with 0 => n | S m => m + n end).
  pose (h := fun b : bool => match b with true => 0 | false => 1 end).
  pose (color := plus_n_O); pose (origin := eq_sym); pose (color_to_nat := Nat.add 0 0).
  pose (l1 := fun T : Type@{V3} => (T : Type@{V4})); pose (l2 := fun T : Type@{V1} => (T : Type@{V2})).
  assert (plus_zero : forall n, n = n + 0)
    by (intros n; induction n as [|n IHn]; simpl; [reflexivity | rewrite <- IHn; reflexivity]).
  assert (swap : forall a b : nat, a = b -> b = a) by (intros a b E; symmetry; assumption).
  exact I.'
  same_interface T12 "$d" N "a proof that uses what the file uses after it"
  order_file "$d/O.v" 'exact I.'
  first T12 "$d" O || return
  for p in '7 8 5 8 1 8 3 4' '1 8 1 7 2 3' '4 5 4 6 4 7 3 8 2 8'; do
    # shellcheck disable=SC2086
    order_file "$d/O.v" "exact ($(printf 'let _ := fun T : Type@{W%s} => (T : Type@{W%s}) in ' $p)I)."
    same_interface T12 "$d" O "a proof that asks first for the constraints $p"
  done
  local arrows; arrows=$(printf 'Type -> %.0s' $(seq 8))
  local kept="refine (let a := ${arrows}Type in _)."
  local dropped="let t := constr:(${arrows}Type) in idtac."
  order_file "$d/L.v" "$kept exact I."
  first T12 "$d" L || return
  order_file "$d/L.v" "$kept $dropped exact (let n := 0 in I)."
  same_interface T12 "$d" L "a proof that makes levels which it does not keep, beside those it keeps"
  order_file "$d/A.v" "$kept exact (let b := ${arrows}Type in I)."
  first T12 "$d" A || return
  order_file "$d/A.v" "$kept abstract (exact (let b := ${arrows}Type in I))."
  same_interface T12 "$d" A "a proof that keeps some of its levels in an abstract lemma"
  # The level of [_] turns the tree of the 12 others, and stays out of the set when Rocq replaces it.
  local twelve; twelve="Lemma edited : True. Proof. assert (forall $(printf 'T%s ' $(seq 12)): Type, True) as _ by (intros; exact I)."
  echo "$twelve exact I. Qed." > "$d/K.v"
  first T12 "$d" K || return
  echo "$twelve pose (x := fun y : _ => S y); clear x. exact I. Qed." > "$d/K.v"
  same_interface T12 "$d" K "a proof that makes one more level, which Rocq replaces"
}

# T13
effects_file () { # effects_file FILE BEFORE BETWEEN AFTER: tactics or queries around the commands of a proof
  local hint='#[export] Hint Extern 0 True => exact I : effects.'
  cat > "$1" <<EOF
Set Nested Proofs Allowed.
Create HintDb effects.
Lemma edited : True.
Proof.
$2
$hint
$3
$hint
Lemma inner : True. Proof. $3 $hint exact I. Qed.
$4
Qed.
$hint
Definition after := Type.
EOF
}

undo_file () { # undo_file FILE AFTER END: a proof with a hint, a tactic or an Undo after it, and a hint after the proof
  local hint='#[export] Hint Extern 0 True => exact I : effects.'
  printf '%s\n' 'Create HintDb effects.' "Lemma edited : True. Proof. $hint $2 exact I. Qed." "$hint" \
    'Definition after := Type.' "$3" > "$1"
}

t13 () {
  local d=$D/t13 what before between after many
  local levels='try (pose (f := fun A B C : Type => A); fail). assert (T : True) by auto. clear T.'
  local failing='Fail Definition none := (0 : Type).'
  mkdir -p "$d"
  effects_file "$d/E.v" '' '' 'exact I.'
  first T13 "$d" E || return
  while IFS='|' read -r what before between after; do
    effects_file "$d/E.v" "$before" "$between" "$after exact (let n := 0 in I)."
    same_interface T13 "$d" E "$what"
  done <<EOF
tactics with more numbers before the commands|$levels||
tactics with more numbers between the commands||$levels|
tactics with more numbers after the commands|||$levels
a failing command between the commands||$failing|
failing commands and tactics with more numbers|$levels $failing|$levels $failing $levels|$failing $levels
a failing hint between the commands||Fail Hint Resolve none : effects.|
a hint under Succeed between the commands||Succeed Hint Resolve I : effects.|
a query between the commands||Check (Type -> Type).|
EOF

  many=$(for _ in $(seq 600); do echo 'Local Set Printing All.'; done)
  effects_file "$d/M.v" "$many" '' 'exact I.'
  first T13 "$d" M || return
  effects_file "$d/M.v" "$levels $many" "$levels" "$levels exact (let n := 0 in I)."
  same_interface T13 "$d" M "tactics with more numbers in a proof with 600 commands"

  local instance='Create HintDb effects. Class C : Prop := c : True. #[export] Instance edited : C.'
  local after='#[export] Hint Extern 0 True => exact I : effects. Definition after := Type.'
  echo "$instance Proof. exact I. Qed. $after" > "$d/I.v"
  first T13 "$d" I || return
  echo "$instance Proof (ltac:(${levels//./;} exact (let n := 0 in I))). $after" > "$d/I.v"
  same_interface T13 "$d" I "a Proof term with more numbers in place of a script for an Instance"

  local back='Definition gone := Type. Reset gone. Definition later := Type.'
  echo "Lemma edited : True. Proof. exact I. Qed. $back" > "$d/R.v"
  first T13 "$d" R || return
  echo "Lemma edited : True. Proof. idtac. Undo. $levels exact (let n := 0 in I). Qed. $back" > "$d/R.v"
  same_interface T13 "$d" R "a proof with Undo and more numbers before a Reset"
  back="$back Set Printing Universes. Print after. Print later."
  undo_file "$d/U.v" '' "$back"
  local options='-write-interface -w -undo-batch-mode'
  # shellcheck disable=SC2086
  compile "$d" U $options || { fail "T13: U.v does not compile"; return; }
  mv "$d/U.out" "$d/first.out"
  undo_file "$d/U.v" "$levels idtac. Undo." "$back"
  # shellcheck disable=SC2086
  compile "$d" U $options || { fail "T13: U.v does not compile with Undo in the proof"; return; }
  grep -q 'Type@{.*[0-9]}' "$d/first.out" || { cat "$d/first.out"; fail "T13: Print shows no level"; }
  cmp -s "$d/first.out" "$d/U.out" \
    || { diff "$d/first.out" "$d/U.out"; fail "T13: Undo in a proof with commands moves the levels after the proof"; }
}

# T14
t14 () {
  local d=$D/t14 option
  mkdir -p "$d"
  cat > "$d/S.v" <<'EOF'
Universes U1 U2.
Definition up := fun T : Type@{U1} => (T : Type@{U2}).
Print Universes Subgraph (U1 U2).
EOF
  printf '%s\n' 'From Lib Require Import S.' 'Print Universes Subgraph (U1 U2).' > "$d/I.v"
  for option in '' -write-interface; do
    # shellcheck disable=SC2086
    compile "$d" S $option && compile "$d" I $option || { fail "T14: S.v or I.v does not compile ($option)"; return; }
    grep -q 'from up' "$d/S.out" || { cat "$d/S.out"; fail "T14: Print Universes does not name up in its file ($option)"; }
    mv "$d/I.out" "$d/I.printed$option"
  done
  grep -q 'from up' "$d/I.printed" || { cat "$d/I.printed"; fail "T14: without the flag, Print Universes does not name up"; }
  grep -q 'from library S' "$d/I.printed-write-interface" \
    || { cat "$d/I.printed-write-interface"; fail "T14: with the flag, Print Universes does not name the library"; }
}

t1
t2_layout
t2_qed
t3
t4
t5
t6
t7
t8
t9
t10
t11
t12
t13
t14

exit $rc
