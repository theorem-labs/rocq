#!/usr/bin/env bash

# rocqchk must refuse a library that registers as a primitive type a
# constant that coqc does not register. The typing of a primitive literal
# uses the registered constant: with int : Set := Empty_set registered as
# the int63 type, the literal Int 0 has type int, which unfolds to
# Empty_set, and a match on it is a closed proof of False. coqc registers a
# primitive type only for a parameter that Primitive declares, in a library
# or in a module nested in it with no functor parameter, and names it as
# declared. forge.ml writes the forgeries:
# - donor: the definition int registered, and zero := Int 0;
# - sealed: in Module M : T, M.int is T's parameter and M's definition of
#   Empty_set; M.int registered, and the client's z := Int 0;
# - functor: R := F N, with Module M : T := P in F; R.M.int, declared only
#   by T's parameter in R's type, registered, and the client's z := Int 0;
# - dual: the parameter int registered with the canonical name of
#   N.int := Empty_set, and the client's z : N.int := Int 0;
# - other: a constant of an earlier library registered;
# - twice: the honest library's MI.int registered a second time;
# - genuine: a library that itself declares Primitive int := #int63_type,
#   with no forged .vo, which coqc accepts under -noinit, before any int63
#   registration.
# Each source but genuine, and the honest library, rocqchk must accept; the
# genuine library it must refuse when PrimInt63, checked first, has already
# registered the int63 type for a different int. The forged clients only
# complete the exploit for a checker without the check: this one refuses
# RegType.Lib before it reaches them.

set -e

. misc/rocqchk_forge_common.bash

D=misc/rocqchk-register-type
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT

# compile <case> <file>...: compile <case>/<file>.v in that order, bound to
# RegType, in a copy of the case under $d.
compile() {
  local c=$1 f
  shift
  mkdir "$d/$c"
  for f in "$@"; do
    cp "$D/$c/$f.v" "$d/$c/"
    $coqc -noinit -R "$d/$c" RegType "$d/$c/$f.v"
  done
}

compile honest Lib
compile donor Lib
compile sealed Lib Client
compile functor Lib Client
compile dual Lib Client
compile other Base Lib

# rocqchk prints "Fatal Error: " before every fatal message, and each
# registration refusal starts with its own "Error: ", on one line, while
# must_refuse greps unanchored, so every refusal pattern below is anchored
# with this prefix.
fatal_error='^Fatal Error: Error: '

# accept_case <dir> [<client>] and refuse_case <dir> <client or ""> <error>
# <forgery>: rocqchk must accept RegType.Lib and RegType.<client> in $d/<dir>,
# or refuse them with an error that the extended regular expression <error>
# matches, as a grader runs it and with the default options. <error> is the
# message after the $fatal_error prefix that refuse_case prepends to it, the
# quoted constant name included.
accept_case() {
  local mode
  for mode in grader default; do
    mode_args $mode "$d/$1" RegType ${2-}
    must_accept "$d/out.log" "rocqchk ($mode) refused the files of $1" "${mode_argv[@]}"
  done
}

refuse_case() {
  local mode
  for mode in grader default; do
    mode_args $mode "$d/$1" RegType $2
    must_refuse "$d/out.log" "$fatal_error$3" "rocqchk ($mode) accepted $4" \
      "unexpected rocqchk ($mode) failure for $4" "${mode_argv[@]}"
  done
}

accept_case honest
accept_case donor
accept_case sealed Client
accept_case functor Client
accept_case dual Client
accept_case other Base

forge() { ocaml "$D/forge.ml" "$@"; }

# forge_client <case>: the client of <case> with z := Int 0, recording the
# forged Lib.vo of f-<case> as its dependency.
forge_client() {
  forge int0 "$d/$1/Client.vo" "$d/$1-int0.vo" z
  forge client "$d/$1-int0.vo" "$d/f-$1/Lib.vo" RegType.Lib "$d/f-$1/Client.vo"
}

not_a_parameter="is registered as the primitive type int63_type, but it is not a parameter, in library \"RegType\.Lib\"\."

mkdir "$d/f-donor"
forge int0 "$d/donor/Lib.vo" "$d/donor-int0.vo" zero
forge register "$d/donor-int0.vo" "$d/f-donor/Lib.vo" RegType.Lib.int
refuse_case f-donor "" "\"RegType\.Lib\.int\" $not_a_parameter" \
  "the definition int registered as the int63 type and a closed proof of False"

mkdir "$d/f-sealed"
forge register "$d/sealed/Lib.vo" "$d/f-sealed/Lib.vo" RegType.Lib.M.int
forge_client sealed
refuse_case f-sealed Client "\"RegType\.Lib\.M\.int\" $not_a_parameter" \
  "the sealed definition M.int registered as the int63 type and a closed proof of False"

mkdir "$d/f-functor"
forge register "$d/functor/Lib.vo" "$d/f-functor/Lib.vo" RegType.Lib.R.M.int
forge_client functor
refuse_case f-functor Client \
  "Retroknowledge registration for unknown constant \"RegType\.Lib\.R\.M\.int\" \(canonical part \"[^\"]*\"\), in library \"RegType\.Lib\"\." \
  "R.M.int, a parameter of a functor application, registered as the int63 type and a closed proof of False"

mkdir "$d/f-dual"
forge register "$d/dual/Lib.vo" "$d/f-dual/Lib.vo" RegType.Lib.int RegType.Lib.N.int
forge_client dual
refuse_case f-dual Client \
  "\"RegType\.Lib\.int\" is registered as the primitive type int63_type, but the registration gives it another canonical name, \"RegType\.Lib\.N\.int\", in library \"RegType\.Lib\"\." \
  "int registered as the int63 type with the canonical name of N.int and a closed proof of False"

mkdir "$d/f-other"
cp "$d/other/Base.vo" "$d/f-other/"
forge register "$d/other/Lib.vo" "$d/f-other/Lib.vo" RegType.Base.int
refuse_case f-other Base \
  "\"RegType\.Base\.int\" is registered as the primitive type int63_type, but an earlier library declares it, in library \"RegType\.Lib\"\." \
  "the registration of a constant of an earlier library"

mkdir "$d/f-twice"
forge register "$d/honest/Lib.vo" "$d/f-twice/Lib.vo" RegType.Lib.MI.int
refuse_case f-twice "" "\"RegType\.Lib\.MI\.int\" is registered twice as a primitive type, in library \"RegType\.Lib\"\." \
  "a constant registered twice as a primitive type"

# The genuine case: a library that declares its own Primitive int :=
# #int63_type. Compiled with -noinit, before any int63 registration, coqc
# accepts it. Checked after Corelib.Numbers.Cyclic.Int63.PrimInt63, which
# registered the int63 type for its own int, rocqchk's
# Primred.add_retroknowledge meets two registrations of the int63 type for
# different constants and refuses the library with a
# Primred.IncompatibleDeclarations (IncompatTypes), naming RegType.Lib. The
# arm is reached only with PrimInt63 loaded before the library. rocqchk
# checks the libraries named on its command line in reverse, so PrimInt63 is
# named last to be checked first, leaving RegType.Lib the library refused.
primint63=Corelib.Numbers.Cyclic.Int63.PrimInt63
primint63_re=${primint63//./\\.}
compile genuine Lib
incompat="the registration of the primitive type int63_type gives it \"RegType\.Lib\.int\" \(canonical part \"RegType\.Lib\.int\"\), not \"$primint63_re\.int\" \(canonical part \"$primint63_re\.int\"\), in library \"RegType\.Lib\"\."
for mode in grader default; do
  mode_args_libs "$mode" "$d/genuine" RegType RegType.Lib "$primint63"
  must_refuse "$d/out.log" "$fatal_error$incompat" \
    "rocqchk ($mode) accepted a second registration of the int63 type" \
    "unexpected rocqchk ($mode) failure for a second registration of the int63 type" \
    "${mode_argv[@]}"
done
