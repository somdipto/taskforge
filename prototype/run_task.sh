#!/bin/bash
# usage: run_task.sh <index>
set -e
cd ~/taskforge
export GEMINI_API_KEY=$(cat /home/sandbox/.vault/gemini-api-key-danlab-dev-agi-ai-studio-b4c180/password)
i=$1
CATS=("discount and coupon pricing rules" "inventory and stock edge cases" "order lifecycle and cancellations" "cart behaviour and limits" "catalog search and filtering" "tax and invoice calculations" "shipping cost rules" "refund and return flows" "loyalty points" "bundles and multi-item offers")
cat=${CATS[$((i % 10))]}
tdir=evidence/run1/task-$(printf '%02d' $i)
avoid=$(grep -h '"title"' evidence/run1/*/task.json 2>/dev/null | sed 's/.*"title": "//;s/",*//' | paste -sd'|' -)
python3 -m taskforge.stage_cli propose --repo fixtures/shop --task-dir $tdir --category "$cat" --avoid "$avoid"
python3 -m taskforge.stage_cli solve --repo fixtures/shop --task-dir $tdir
python3 -m taskforge.stage_cli tests --repo fixtures/shop --task-dir $tdir
python3 -m taskforge.stage_cli validate --repo fixtures/shop --task-dir $tdir
