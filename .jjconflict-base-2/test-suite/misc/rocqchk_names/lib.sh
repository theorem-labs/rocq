# Shared by the misc/rocqchk_name_*.sh and misc/statement_report_name_*.sh
# tests, which the test-suite runs from test-suite/: rocqchk must refuse, or
# stop its statement report at, a name that is not made of identifiers. Each
# probe prints rocqchk's output (through cat -v, so a control character shows)
# and one RESULT line.

# Optional release capture is shared with the support scripts. The
# --release-capture-only source argument loads it without the name-test setup.
# records.tsv indexes records/N/{raw.log,argv.nul,verdict.json}; cwd.txt and
# exit.txt hold the invocation's directory and status. A missing native log
# stays missing, with its state in log-state.txt. scratch/ keeps other raw
# logs; fixtures.sha256 names .vo files relative to the scratch directory.
# A .compiled.vo label denotes the pre-edit hash of an in-place renamed .vo.
rocqchk_capture_error () {
  printf 'ROCQCHK_RELEASE_CAPTURE_DIR: %s\n' "$*" >&2
  exit 2
}

rocqchk_capture_init () {
  rocqchk_capture_dir=
  [ "${ROCQCHK_RELEASE_CAPTURE_DIR+x}" = x ] || return 0
  [ -n "$ROCQCHK_RELEASE_CAPTURE_DIR" ] || rocqchk_capture_error "must not be empty"
  rocqchk_capture_script=${0##*/}
  rocqchk_capture_script=${rocqchk_capture_script%.sh}
  local root=$ROCQCHK_RELEASE_CAPTURE_DIR dir entry
  case $root in /*) ;; *) root="$PWD/$root" ;; esac
  dir="$root/$rocqchk_capture_script"
  mkdir -p "$dir" || rocqchk_capture_error "cannot create $dir"
  [ -w "$root" ] && [ -x "$root" ] || rocqchk_capture_error "cannot write $root"
  [ -w "$dir" ] && [ -x "$dir" ] || rocqchk_capture_error "cannot write $dir"
  for entry in "$dir"/* "$dir"/.[!.]* "$dir"/..?*; do
    if [ -e "$entry" ] || [ -L "$entry" ]; then
      rocqchk_capture_error "$dir is not empty"
    fi
  done
  # A single mkdir also prevents concurrent runs from claiming the same path.
  mkdir "$dir/records" || rocqchk_capture_error "cannot claim $dir"
  rocqchk_capture_dir=$(cd "$dir" && pwd -P) || rocqchk_capture_error "cannot resolve $dir"
  printf 'ordinal\tscript\tid\tkind\texit\tlog\targv\tverdict_file\n' \
    > "$rocqchk_capture_dir/records.tsv" || rocqchk_capture_error "cannot write records.tsv"
  : > "$rocqchk_capture_dir/fixtures.sha256" || rocqchk_capture_error "cannot write fixtures.sha256"
  rocqchk_capture_total=0
  rocqchk_capture_fixed=0
  rocqchk_capture_targets=0
  rocqchk_capture_controls=0
  rocqchk_capture_twins=0
}

# Invoke the optional recorder at the native call site, never from a later log.
# With the recorder unset, this runs precisely the caller's original argv.
rocqchk_capture_invoke () {
  local id=$1
  shift
  if [ -n "${ROCQCHK_RECORD_WRAP:-}" ]; then
    local script=${0##*/}
    script=${script%.sh}
    local name="$script-$id-${1##*/}"
    name=${name//[^a-zA-Z0-9._+-]/_}
    "$ROCQCHK_RECORD_WRAP" --name "$name" \
      --key "SUPPORT/$script/$id" -- "$@"
  else
    "$@"
  fi
}

# record ID KIND EXIT LOG VERDICT CWD [COMMAND ARGS...]. No command means
# a fixed-log assertion; neither its argv nor a successful log is invented.
rocqchk_capture_record () {
  [ -n "$rocqchk_capture_dir" ] || return 0
  local id=$1 kind=$2 rc=$3 log=$4 verdict=$5 cwd=$6
  shift 6
  local rel="records/$((rocqchk_capture_total + 1))" argv=- vf=- state=absent log_path=-
  local dest="$rocqchk_capture_dir/$rel"
  mkdir "$dest" || rocqchk_capture_error "cannot create $dest"
  if [ -f "$log" ]; then
    cp "$log" "$dest/raw.log" || rocqchk_capture_error "cannot retain $log"
    state=present
    log_path="$rel/raw.log"
  fi
  printf '%s\n' "$state" > "$dest/log-state.txt" || rocqchk_capture_error "cannot retain log state"
  printf '%s\n' "$cwd" > "$dest/cwd.txt" || rocqchk_capture_error "cannot retain cwd"
  printf '%s\n' "$rc" > "$dest/exit.txt" || rocqchk_capture_error "cannot retain exit"
  if [ "$#" -ne 0 ]; then
    argv="$rel/argv.nul"
    printf '%s\0' "$@" > "$rocqchk_capture_dir/$argv" || rocqchk_capture_error "cannot retain argv"
  fi
  if [ "$verdict" != - ] && [ -f "$verdict" ]; then
    vf="$rel/verdict.json"
    cp "$verdict" "$rocqchk_capture_dir/$vf" || rocqchk_capture_error "cannot retain $verdict"
  fi
  rocqchk_capture_total=$((rocqchk_capture_total + 1))
  case $kind in
    'fixed-log policy assertion') rocqchk_capture_fixed=$((rocqchk_capture_fixed + 1)) ;;
    'checker target assertion') rocqchk_capture_targets=$((rocqchk_capture_targets + 1)) ;;
    'honest checker setup/control') rocqchk_capture_controls=$((rocqchk_capture_controls + 1)) ;;
    honest-twin) rocqchk_capture_twins=$((rocqchk_capture_twins + 1)) ;;
    *) rocqchk_capture_error "unknown record kind: $kind" ;;
  esac
  printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' \
    "$rocqchk_capture_total" "$rocqchk_capture_script" "$id" "$kind" "$rc" \
    "$log_path" "$argv" "$vf" >> "$rocqchk_capture_dir/records.tsv" \
    || rocqchk_capture_error "cannot append records.tsv"
}

rocqchk_capture_fixture () {
  [ -n "$rocqchk_capture_dir" ] || return 0
  local sum
  sum=$(sha256sum < "$1") || rocqchk_capture_error "cannot hash $1"
  printf '%s  %s\n' "${sum%% *}" "$2" >> "$rocqchk_capture_dir/fixtures.sha256" \
    || rocqchk_capture_error "cannot append fixtures.sha256"
}

# Save logs and hash fixtures before the caller's existing cleanup.
rocqchk_capture_tree () {
  [ -n "$rocqchk_capture_dir" ] || return 0
  local root=$1 prefix=${2-} file rel
  for file in "$root"/*; do
    rel="$prefix${file##*/}"
    if [ -d "$file" ]; then
      if [ "$file" -ef "$rocqchk_capture_dir" ]; then continue; fi
      rocqchk_capture_tree "$file" "$rel/"
    elif [ -f "$file" ]; then
      case $file in
        *.vo) rocqchk_capture_fixture "$file" "$rel" ;;
        *.log)
          mkdir -p "$rocqchk_capture_dir/scratch/$prefix" \
            || rocqchk_capture_error "cannot create scratch/$prefix"
          cp "$file" "$rocqchk_capture_dir/scratch/$rel" \
            || rocqchk_capture_error "cannot retain $file" ;;
      esac
    fi
  done
}

rocqchk_capture_finish () {
  [ -n "$rocqchk_capture_dir" ] || return 0
  printf 'script\t%s\ntotal\t%s\nfixed-log policy assertion\t%s\nchecker target assertion\t%s\nhonest checker setup/control\t%s\nhonest-twin\t%s\nexit\t%s\n' \
    "$rocqchk_capture_script" "$rocqchk_capture_total" "$rocqchk_capture_fixed" \
    "$rocqchk_capture_targets" "$rocqchk_capture_controls" "$rocqchk_capture_twins" "$1" \
    > "$rocqchk_capture_dir/summary.txt" || rocqchk_capture_error "cannot write summary.txt"
}

rocqchk_capture_cleanup () {
  local rc=$?
  rocqchk_capture_tree "$d"
  rocqchk_capture_finish "$rc"
  rm -rf "$d"
}

rocqchk_capture_init
if [ "${1-}" = --release-capture-only ]; then return 0; fi

set -eu

export COQBIN=$BIN
export PATH=$COQBIN:$PATH

A=misc/rocqchk_names
R=$A/rename.ml
d=$(mktemp -d)
trap rocqchk_capture_cleanup EXIT
status=0

build_plugin () {
  cp -r "$A/_CoqProject" "$A/src" "$d/"
  mkdir -p "$d/theories"
  ( cd "$d" && rocq makefile -f _CoqProject -o Makefile && make src/bad_name_plugin.cmxs ) \
    > "$d/plugin.log" 2>&1 || { cat "$d/plugin.log"; echo "plugin build failed"; exit 1; }
}

# compile_theory NAME: theories/NAME.v, with the plugin, as BadNames.NAME.
compile_theory () {
  cp "$A/theories/$1.v" "$d/theories/"
  $coqc -I "$d/src" -Q "$d/theories" BadNames "$d/theories/$1.v"
}

# compile_plain DIR NAME...: each plain/NAME.v in DIR, in order, as BadNames.NAME.
compile_plain () {
  local dir=$1; shift
  mkdir -p "$dir"
  for n in "$@"; do
    cp "$A/plain/$n.v" "$dir/"
    $coqc -Q "$dir" BadNames "$dir/$n.v"
  done
}

# raw_line FILE PREFIX: a line of FILE starts with PREFIX, the lines split as
# Python's str.splitlines splits them, with the text read as UTF-8 and as
# Latin-1. If the check itself fails (no python3, a Python error), the script
# stops, so that failure cannot read as "no raw line".
raw_line () {
  local rc=0
  python3 -c '
import sys
data = open(sys.argv[1], "rb").read()
hit = False
for enc in ("utf-8", "latin-1"):
    try:
        text = data.decode(enc)
    except UnicodeDecodeError:
        continue
    hit = hit or any(l.startswith(sys.argv[2]) for l in text.splitlines())
sys.exit(0 if hit else 3)' "$1" "$2" || rc=$?
  case $rc in
    0) return 0 ;;
    3) return 1 ;;
    *) echo "raw_line: the python3 check exited $rc" >&2; exit 1 ;;
  esac
}

# matches ARGS...: grep -a -q ARGS, true when a line matches and false when
# none does. If grep itself fails (a read error), the script stops, so that
# failure cannot read as "no match".
matches () {
  local rc=0
  grep -a -q "$@" || rc=$?
  case $rc in
    0) return 0 ;;
    1) return 1 ;;
    *) echo "matches: grep exited $rc" >&2; exit 1 ;;
  esac
}

# probe ID KIND EXPECTED FORGED ARGS...: run rocqchk ARGS.
#  refuse: PASS when rocqchk exits non-zero, prints EXPECTED (a fixed string),
#    and no line starts with FORGED.
#  stop: PASS when rocqchk exits 0 with a STATEMENT REPORT line, no END
#    STATEMENT REPORT line, a "Statement report stopped" warning, EXPECTED,
#    and no line that starts with FORGED.
probe () {
  local id=$1 kind=$2 expected=$3 forged=$4; shift 4
  local rc=0 raw=no has=no verdict start=no end=no warn=no
  rocqchk_capture_invoke "$id" "$BIN"rocqchk "$@" > "$d/out.log" 2>&1 || rc=$?
  echo "--- $id: rocqchk $* ; exit $rc ---"
  rocqchk_capture_record "$id" 'checker target assertion' "$rc" "$d/out.log" - "$PWD" "$BIN"rocqchk "$@"
  cat -v "$d/out.log"
  echo "--- end $id ---"
  if raw_line "$d/out.log" "$forged"; then raw=yes; fi
  if matches -F -- "$expected" "$d/out.log"; then has=yes; fi
  if matches '^STATEMENT REPORT$' "$d/out.log"; then start=yes; fi
  if matches '^END STATEMENT REPORT$' "$d/out.log"; then end=yes; fi
  if matches '^Warning: Statement report stopped:' "$d/out.log"; then warn=yes; fi
  case $kind in
    refuse)
      if [ "$rc" -ne 0 ] && [ $has = yes ] && [ $raw = no ]; then verdict=PASS-REFUSED
      elif [ "$rc" -eq 0 ] && [ $raw = yes ]; then verdict=FAIL-RAW
      elif [ "$rc" -eq 0 ]; then verdict=FAIL-ACCEPTED
      elif [ $raw = yes ]; then verdict=FAIL-RAW-ON-ERROR
      else verdict=FAIL-OTHER-ERROR
      fi ;;
    stop)
      if [ "$rc" -eq 0 ] && [ $start = yes ] && [ $end = no ] && [ $warn = yes ] \
           && [ $has = yes ] && [ $raw = no ]; then verdict=PASS-STOPPED
      elif [ "$rc" -eq 0 ] && [ $raw = yes ]; then verdict=FAIL-RAW
      else verdict=FAIL-OTHER
      fi ;;
  esac
  echo "RESULT $id: $verdict (exit $rc, raw line: $raw, expected text: $has, report start/end/stopped: $start/$end/$warn)"
  case $verdict in PASS-*) ;; *) status=1 ;; esac
}

# both_vm ID KIND EXPECTED FORGED ARGS...: probe with the vm_compute machine
# off (the default) and on.
both_vm () {
  local id=$1 kind=$2 expected=$3 forged=$4; shift 4
  probe "$id-vmoff" "$kind" "$expected" "$forged" "$@"
  probe "$id-vmon" "$kind" "$expected" "$forged" -bytecode-compiler yes "$@"
}
