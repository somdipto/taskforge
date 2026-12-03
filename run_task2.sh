#!/bin/bash
# usage: run_task2.sh <index>  — ledger fixture
set -e
cd ~/taskforge
export GEMINI_API_KEY=$(cat /home/sandbox/.vault/gemini-api-key-danlab-dev-agi-ai-studio-b4c180/password)
i=$1
CATS=("overdraft rules and credit limits" "account statements and reporting" "recurring scheduled transfers" "transaction fees and charges" "multi-currency support" "interest tiers and bonus rates")
cat=${CATS[$((i % 6))]}
tdir=evidence/run2/task-$(printf '%02d' $i)
avoid=$(grep -h '"title"' evidence/run2/*/task.json 2>/dev/null | sed 's/.*"title": "//;s/",*//' | paste -sd'|' -)
python3 -m taskforge.stage_cli propose --repo fixtures/ledger --task-dir $tdir --category "$cat" --avoid "$avoid"
python3 -m taskforge.stage_cli solve --repo fixtures/ledger --task-dir $tdir
python3 -m taskforge.stage_cli tests --repo fixtures/ledger --task-dir $tdir
python3 -m taskforge.stage_cli validate --repo fixtures/ledger --task-dir $tdir
