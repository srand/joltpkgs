#!/bin/sh
# Evaluates every task of the workspace with `jolt inspect` and fails if any
# doesn't evaluate, printing its error. Nothing is built.
# (gate RECIPES-EVALUATE)
#
#   scripts/check_recipes.sh          # with the jolt on PATH
#   JOLT=<path> scripts/check_recipes.sh
set -eu
cd "$(dirname "$0")/.."
jolt=${JOLT:-jolt}

tasks=$("$jolt" list)
[ -n "$tasks" ] || { echo "no tasks found" >&2; exit 1; }

failed=0
total=0
for task in $tasks; do
  total=$((total + 1))
  if ! out=$("$jolt" inspect "$task" 2>&1 </dev/null); then
    failed=$((failed + 1))
    printf '%s: %s\n' "$task" "$out" >&2
  fi
done
echo "$total tasks, $failed failed to evaluate"
[ "$failed" -eq 0 ]
