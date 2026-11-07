#!/usr/bin/env bash
set -euo pipefail

root=$(pwd)
test -f "$root/scripts/validation/isolated-state.sh"
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
wrapper="$root/scripts/validation/isolated-state.sh"
original_home="$HOME"
export EXPECTED_CWD="$root"
export EXPECTED_CARGO="${CARGO_HOME:-$HOME/.cargo}"
export EXPECTED_RUSTUP="${RUSTUP_HOME:-$HOME/.rustup}"
export ZWIFTPOWER_PROFILE_ID=synthetic ZWIFTPOWER_SESSION_ID=synthetic ZRF_ZP_DEBUG=1
export ZWIFT_SCORE=999 ZWIFT_CATEGORY=A ZWIFT_DEFAULT_DURATION=999
export ZWIFT_DEFAULT_TOLERANCE=999 ZWIFT_DEFAULT_DAYS=999 RUST_TEST_THREADS=8

bash "$wrapper" bash -c '
    set -euo pipefail
    test "$PWD" = "$EXPECTED_CWD"
    test "$CARGO_HOME" = "$EXPECTED_CARGO"
    test "$RUSTUP_HOME" = "$EXPECTED_RUSTUP"
    test "$RUST_TEST_THREADS" = 1
    test "$XDG_DATA_HOME" = "$HOME/data"
    test "$XDG_CONFIG_HOME" = "$HOME/config"
    test "$XDG_CACHE_HOME" = "$HOME/cache"
    for key in ZWIFTPOWER_PROFILE_ID ZWIFTPOWER_SESSION_ID ZRF_ZP_DEBUG ZWIFT_SCORE ZWIFT_CATEGORY ZWIFT_DEFAULT_DURATION ZWIFT_DEFAULT_TOLERANCE ZWIFT_DEFAULT_DAYS; do
        test ! -v "$key"
    done
    printf "%s\n" "$HOME" > "$1"
    test "$2" = "argument with spaces"
    mkdir -p "$XDG_DATA_HOME"
    printf synthetic > "$XDG_DATA_HOME/probe"
' bash "$work/success-home" 'argument with spaces'
first=$(cat "$work/success-home")
test "$first" != "$original_home"
test ! -e "$first"
test "$HOME" = "$original_home"
test "$ZWIFTPOWER_SESSION_ID" = synthetic

set +e
bash "$wrapper" bash -c 'printf "%s\n" "$HOME" > "$1"; exit 37' bash "$work/failure-home"
status=$?
set -e
test "$status" = 37
second=$(cat "$work/failure-home")
test "$first" != "$second"
test ! -e "$second"

set +e
bash "$wrapper" > "$work/no-args" 2>&1
status=$?
set -e
test "$status" = 64
grep -q Usage "$work/no-args"

CARGO_HOME="$work/custom cargo" RUSTUP_HOME="$work/custom rustup" \
    bash "$wrapper" bash -c 'set -euo pipefail; test "$CARGO_HOME" = "$1"; test "$RUSTUP_HOME" = "$2"' \
    bash "$work/custom cargo" "$work/custom rustup"

(
    unset CARGO_HOME RUSTUP_HOME
    bash "$wrapper" bash -c \
        'set -euo pipefail; test "$CARGO_HOME" = "$1/.cargo"; test "$RUSTUP_HOME" = "$1/.rustup"' \
        bash "$original_home"
)

printf 'Isolated-state checks passed: HOME/XDG, toolchains, cwd/argv, credentials, serialization, cleanup, exit status and usage.\n'
