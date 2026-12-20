#!/usr/bin/env bash

# rocq compile -write-interface writes F.vos beside F.vo, the interface of
# the library: the summary, library and vm segments of the .vo byte for
# byte, and an opaque table of as many entries, all empty. Under the flag no
# object of the library stores a source position, and each fresh universe
# level is named by its declaration, so that an edit of an opaque proof
# leaves the interface as it was.
#
# T1: the interface's opaque entries are all empty, and its other segments
#     are the .vo's.
# T2: a comment and a layout shift above every line leave the .vo and the
#     interface byte-equal; an edit of a Qed proof that makes more fresh
#     universe levels and keeps the proof's constraints, in a file with
#     declarations after it, leaves the interface byte-equal and changes
#     the .vo; an edit that changes the proof's constraints, and an edit of
#     the statement, change the interface.
# T3: a file compiled against its import's interface, laid at the import's
#     .vo path with no other copy of the import, compiles, and rocqchk over
#     the import's real .vo and the file's .vo passes and names the axiom
#     that only the import's opaque proof uses.
# T4: the corpus of T2 (write_interface/Corpus.v) holds Ltac, Ltac2, Tactic
#     Notation, Notation, abbreviations, Inductive and Record, Instance, Hint
#     Extern, sections with and without Proof using, and functors.
# T5: without the flag, each .glob is byte-equal to the one that the build
#     installed at $ROCQ_BASE_PREFIX writes, the build of the branch this
#     change is on, and each .vo holds the same values but for the digests
#     of its dependencies (write_interface/same_but_deps.ml says why those
#     differ). T5 runs only where ROCQ_BASE_PREFIX is set.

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

# T2 and T4: the corpus, then a comment and a layout shift above each line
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

t1
t2_layout
t2_qed
t3
t5

exit $rc
