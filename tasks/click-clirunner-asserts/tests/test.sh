#!/bin/bash
# Harbor verifier: SWE-bench-style reward.
# reward = 0.0 if any pass_to_pass test fails;
# reward = 1.0 if all fail_to_pass tests pass; else fraction of passing feature tests.
set -u
cd /repo
mkdir -p /logs/verifier
cp /tests/test_feature.py /repo/tests/test_feature_generated.py

FEATURES=$(python3 -c "import json;print(' '.join(json.load(open('/tests/fail_to_pass.json'))))")
REG=$(python3 -c "import json;print(' '.join(json.load(open('/tests/pass_to_pass.json'))))")

# regression gate
python -m pytest $REG -q --tb=no -p no:cacheprovider > /tmp/reg.log 2>&1
if [ $? -ne 0 ]; then
  echo 0 > /logs/verifier/reward.txt
  echo "regression failure" >> /logs/verifier/detail.txt
  exit 0
fi

# feature tests, one by one for a fractional reward
TOTAL=0; PASS=0
for t in $FEATURES; do
  TOTAL=$((TOTAL+1))
  python -m pytest "$t" -q --tb=no -p no:cacheprovider > /tmp/feat.log 2>&1 && PASS=$((PASS+1))
done
if [ "$TOTAL" -eq 0 ]; then echo 0 > /logs/verifier/reward.txt; exit 0; fi
python3 -c "print($PASS / $TOTAL)" > /logs/verifier/reward.txt
