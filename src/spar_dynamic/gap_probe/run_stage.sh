#!/usr/bin/env bash
# GPU host driver for Experiment 47 (Vast transport). Run from the deployed repo root after remote_setup.sh.
set -u
cd "$(dirname "$0")/../../.."
export PYTHONPATH=src SPAR_CODE_COMMIT=$(cat CODE_COMMIT) SPAR_HOURLY_USD=${SPAR_HOURLY_USD:-unknown}
python -m spar_dynamic.gap_probe validate > validate.log 2>&1 || { echo "validate FAIL" >> stage_status.txt; echo "ALL_DONE" >> stage_status.txt; exit 1; }
for m in qwen mistral; do
  python -m spar_dynamic.gap_probe.vast --model $m > run_$m.log 2>&1
  echo "run $m exit $? $(date -u +%FT%TZ)" >> stage_status.txt
done
echo "ALL_DONE" >> stage_status.txt
