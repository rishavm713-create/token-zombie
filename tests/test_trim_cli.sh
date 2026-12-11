#!/bin/bash
# tz trim: stdin in, trimmed text + recall id out; a failure line in the middle stays; recall returns it. Fake HOME, no network.
Z="$(cd "$(dirname "$0")/.." && pwd)"; T="$(mktemp -d)"; pass=0; fail=0
ok() { if eval "$2"; then pass=$((pass+1)); else fail=$((fail+1)); echo "FAIL: $1"; fi; }
tz() { HOME="$T" TZ_HOME="$T" "$Z/bin/tz" "$@"; }
{ for i in $(seq 1 750); do echo "tests/test_$((i % 9)).py::test_case_$i PASSED"; done
  echo "FAILED tests/test_x.py::test_login - AssertionError: ERROR expected 200 got 500"
  for i in $(seq 751 1500); do echo "tests/test_$((i % 9)).py::test_case_$i PASSED"; done
  echo "=========== 1 failed, 1500 passed in 9.1s ==========="; } > "$T/big.log"
out=$(tz trim < "$T/big.log")
ok "output is shorter" '[ ${#out} -lt $(wc -c < "$T/big.log") ]'
ok "ERROR line kept" '[[ $out == *"AssertionError: ERROR expected 200 got 500"* ]]'
id=$(echo "$out" | grep -o 'tz recall [0-9a-f]*' | head -1 | awk '{print $3}')
ok "recall id printed" '[ -n "$id" ]'
ok "recall --grep returns the ERROR line" '[[ $(tz recall "$id" --grep ERROR) == *"AssertionError: ERROR expected 200 got 500"* ]]'
printf 'hello\nworld\n' > "$T/small.txt"; ok "short input passes through unchanged" '[ "$(tz trim < "$T/small.txt")" = "$(cat "$T/small.txt")" ]'
rm -rf "$T"; echo "pass $pass fail $fail"; [ $fail = 0 ]
