#!/usr/bin/env bash
# The release-evidence validator's contract tests (misc/rocqchk_release/check.py and
# test_check.py) as one misc test. The misc rule of test-suite/Makefile runs this from
# test-suite/.
#
# CI versus private authority. The tests run on the public fixtures in
# misc/rocqchk_release/fixtures/ only. Their catalog data are three reviewed public
# projections (catalog/*.public.json) that test_check.py injects into its own fresh
# check.py module instance; the complete private catalog originals are never in this
# tree. This script stages no original, takes no credential and sets no variable that
# selects a source. A test that needs an original and finds none fails; nothing here
# skips it. The real check.py CLI keeps its original source pins and refuses absent,
# changed or projected originals.
set -eu
cd "$(dirname "$0")/.."
exec python3 -B -m unittest discover -s misc/rocqchk_release -p test_check.py
