#!/usr/bin/env bash

# rocq compile -write-interface writes F.vos beside F.vo, the interface of
# the library: the summary, library and vm segments of the .vo byte for
# byte, and an opaque table of as many entries, all empty. Under the flag no
# object of the library stores a source position, and the fresh universe
# levels are numbered by place, so that an edit of an opaque proof leaves the
# interface as it was.
#
# T1: the interface's opaque entries are all empty, and its other segments
#     are the .vo's.
# T2: a comment and a layout shift above every line leave the .vo and the
#     interface byte-equal; an edit of a Qed proof that makes more fresh
#     universe levels and keeps the proof's constraints, in a file with
#     declarations after it, leaves the interface byte-equal and changes
#     the .vo, and so does one that adds commands that declare nothing; an
#     edit that changes the proof's constraints, and an edit of the statement,
#     change the interface.
# T3: a file compiled against its import's interface, laid at the import's
#     .vo path with no other copy of the import, compiles, and rocqchk over
#     the import's real .vo and the file's .vo passes and names the axiom
#     that only the import's opaque proof uses.
# T4: the objects of the corpus of T2 (write_interface/Corpus.v) and the same
#     objects stripped are equal but for the positions, none is left, and the
#     corpus holds a position in each kind of object that the test lists
#     (write_interface/stripped.ml).
# T5: without the flag, each .glob is byte-equal to the one that the build
#     installed at $ROCQ_BASE_PREFIX writes, the build of the branch this
#     change is on, and each .vo holds the same values but for the digests
#     of its dependencies (write_interface/same_but_deps.ml says why those
#     differ). T5 runs only where ROCQ_BASE_PREFIX is set.
# T6: the levels that the goals of par: make do not depend on the tactic
#     workers.
# T7: an edit of an opaque proof in a file that Load reads leaves the interface
#     byte-equal.
# T8: a polymorphic constant whose levels come from two commands binds them in
#     the same order with the flag and without it.
# T9: an object that holds a value with no stripper is refused by name and
#     kind, and no file is written.
# T10: an interface of an earlier compilation is gone where the .vo cannot be
#     written.
# T11: -vos, -vok and -async-proofs are refused, and no file is written.
# T12: an edit of the term of a "Proof term." command that makes more levels and
#     hint keys leaves the interface byte-equal.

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

# T2: the corpus, then a comment and a layout shift above each line
t2_layout () {
  local d=$D/t2
  mkdir -p "$d"
  cp "$S/Corpus.v" "$d/Corpus.v"
  compile "$d" Corpus -write-interface || { fail "T2: Corpus.v does not compile with -write-interface"; return; }
  mv "$d/Corpus.vo" "$d/first.vo" && mv "$d/Corpus.vos" "$d/first.vos" || { fail "T2: no Corpus.vo and Corpus.vos"; return; }
  awk '{ print "(* a comment above *)"; print "   " $0 }' "$S/Corpus.v" > "$d/Corpus.v"
  compile "$d" Corpus -write-interface || { fail "T2: the shifted Corpus.v does not compile"; return; }
  cmp -s "$d/first.vo" "$d/Corpus.vo" \
    || fail "T2: a comment and layout shift changes the .vo: $(differ "$d/first.vo" "$d/Corpus.vo")"
  cmp -s "$d/first.vos" "$d/Corpus.vos" \
    || fail "T2: a comment and layout shift changes the interface: $(differ "$d/first.vos" "$d/Corpus.vos")"
}

# T2: edits of the proof of [edited]; the declarations after it name fresh
# universe levels
qed_file () { # qed_file DIR STATEMENT BODY: DIR/Q.v
  cat > "$1/Q.v" <<EOF
Universe U1 U2.

Lemma before : True.
Proof. exact I. Qed.

Lemma edited : $2.
Proof.
$3
Qed.

Definition after := Type.

Lemma after_lemma : forall A : Type, A -> A.
Proof. intros A x; exact x. Qed.
EOF
}

t2_qed () {
  local d=$D/t2q v
  mkdir -p "$d"
  qed_file "$d" True 'exact I.'
  compile "$d" Q -write-interface || { fail "T2: Q.v does not compile"; return; }
  mv "$d/Q.vo" "$d/v0.vo" && mv "$d/Q.vos" "$d/v0.vos"
  # more fresh levels, which the failed pose makes and drops, and the same
  # constraints
  qed_file "$d" True 'try (pose (f := fun (A B C : Type) (x : A) => x); fail). exact (let n := 0 in I).'
  compile "$d" Q -write-interface || { fail "T2: Q.v with more fresh levels does not compile"; return; }
  cmp -s "$d/v0.vos" "$d/Q.vos" \
    || fail "T2: a Qed edit that makes more fresh levels and keeps the constraints changes the interface: $(differ "$d/v0.vos" "$d/Q.vos")"
  cmp -s "$d/v0.vo" "$d/Q.vo" && fail "T2: a Qed edit that changes the proof leaves the .vo as it was"
  # commands that declare nothing
  qed_file "$d" True 'Local Set Printing All. Fail Definition none := (0 : Type). exact I.'
  compile "$d" Q -write-interface || { fail "T2: Q.v with more commands in the proof does not compile"; return; }
  cmp -s "$d/v0.vos" "$d/Q.vos" \
    || fail "T2: a Qed edit that adds commands that declare nothing changes the interface: $(differ "$d/v0.vos" "$d/Q.vos")"
  # the constraint U1 <= U2, which only the proof asks for
  qed_file "$d" True 'exact (let f := fun (T : Type@{U1}) => (T : Type@{U2}) in I).'
  compile "$d" Q -write-interface || { fail "T2: Q.v with a new constraint does not compile"; return; }
  cmp -s "$d/v0.vos" "$d/Q.vos" && fail "T2: a Qed edit that adds a constraint leaves the interface as it was"
  # a statement edit
  qed_file "$d" 'True /\ True' 'split; exact I.'
  compile "$d" Q -write-interface || { fail "T2: Q.v with a new statement does not compile"; return; }
  cmp -s "$d/v0.vos" "$d/Q.vos" && fail "T2: a statement edit leaves the interface as it was"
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
    || { cat "$d/stripped.out"; fail "T4: the stripped objects of Corpus.vo differ in more than their positions, or keep one"; }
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

first () { # first LABEL DIR NAME: compile DIR/NAME.v to DIR/first.vo and DIR/first.vos
  compile "$2" "$3" -write-interface || { fail "$1: $3.v does not compile"; return 1; }
  mv "$2/$3.vo" "$2/first.vo" && mv "$2/$3.vos" "$2/first.vos"
}

same_interface () { # same_interface LABEL DIR NAME WHAT: after an edit
  compile "$2" "$3" -write-interface || { fail "$1: the edited $3.v does not compile"; return; }
  cmp -s "$2/first.vo" "$2/$3.vo" && fail "$1: $4 leaves the .vo as it was"
  cmp -s "$2/first.vos" "$2/$3.vos" \
    || fail "$1: $4 changes the interface: $(differ "$2/first.vos" "$2/$3.vos")"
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
    compile "$d" P -write-interface $options || { fail "T6: P.v does not compile with $options"; return; }
    cmp -s "$d/first.vo" "$d/P.vo" && cmp -s "$d/first.vos" "$d/P.vos" \
      || fail "T6: a second compilation of a file with par: ($options) changes its files: $(differ "$d/first.vo" "$d/P.vo")"
  done
}

# T7
loaded_file () { # loaded_file DIR BODY: DIR/Loaded.v
  cat > "$1/Loaded.v" <<EOF
Lemma in_loaded : True.
Proof.
$2
Qed.

Definition after_in_loaded := Type.

Lemma lemma_in_loaded : forall A : Type, A -> A.
Proof. intros A x; exact x. Qed.
EOF
}

t7 () {
  local d=$D/t7
  mkdir -p "$d"
  printf '%s\n' 'Load Loaded.' '' 'Definition after_load := Type.' > "$d/L.v"
  loaded_file "$d" 'exact I.'
  first T7 "$d" L || return
  loaded_file "$d" 'try (pose (f := fun (A B C : Type) (x : A) => x); fail). exact (let n := 0 in I).'
  same_interface T7 "$d" L "an edit of an opaque proof in a loaded file"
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
exact_file () { # exact_file DIR TERM: DIR/E.v
  cat > "$1/E.v" <<EOF
Create HintDb exact_db.

Lemma by_term : True.
Proof ($2).

#[export] Hint Extern 0 True => exact I : exact_db.

Definition after := Type.
EOF
}

t12 () {
  local d=$D/t12
  mkdir -p "$d"
  exact_file "$d" I
  first T12 "$d" E || return
  exact_file "$d" 'let n := 0 in ltac:(try (pose (f := fun A B C : Type => A); fail); auto using I)'
  same_interface T12 "$d" E "an edit of the term of a Proof command"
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

exit $rc
