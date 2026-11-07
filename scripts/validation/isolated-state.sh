#!/usr/bin/env bash
set -euo pipefail

if (( $# == 0 )); then
    printf 'Usage: bash scripts/validation/isolated-state.sh COMMAND [ARG ...]\n' >&2
    exit 64
fi

export CARGO_HOME="${CARGO_HOME:-$HOME/.cargo}"
export RUSTUP_HOME="${RUSTUP_HOME:-$HOME/.rustup}"
state=$(mktemp -d "${TMPDIR:-/tmp}/zrf-check.XXXXXXXX")
trap 'rm -rf -- "$state"' EXIT
export HOME="$state"
export XDG_DATA_HOME="$state/data"
export XDG_CONFIG_HOME="$state/config"
export XDG_CACHE_HOME="$state/cache"
export RUST_TEST_THREADS=1
unset ZWIFTPOWER_PROFILE_ID ZWIFTPOWER_SESSION_ID ZRF_ZP_DEBUG
unset ZWIFT_SCORE ZWIFT_CATEGORY ZWIFT_DEFAULT_DURATION
unset ZWIFT_DEFAULT_TOLERANCE ZWIFT_DEFAULT_DAYS
"$@"
