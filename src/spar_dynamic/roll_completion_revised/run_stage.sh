#!/usr/bin/env bash
# GPU host driver for Experiment 44. Run from the deployed repo root (/root/spar) after remote_setup.sh. The deployed tree must hold
# src/, the frozen files of Experiment 44 and the archived inputs listed in its inputs_sha256.json.
# usage: run_stage.sh <model...>     each model: validate -> gates -> cells, stopping on failure
set -u
cd /root/spar
export PYTHONPATH=src SPAR_CODE_COMMIT=$(cat CODE_COMMIT) SPAR_HOURLY_USD=${SPAR_HOURLY_USD:-unknown}
python -m spar_dynamic.roll_completion_revised validate > validate.log 2>&1 || { echo "validate FAIL" >> stage_status.txt; echo "ALL_DONE" >> stage_status.txt; exit 1; }
for m in "$@"; do
  python -m spar_dynamic.roll_completion_revised.gpu --model $m > run_$m.log 2>&1
  echo "run $m exit $? $(date -u +%FT%TZ)" >> stage_status.txt
done
echo "ALL_DONE" >> stage_status.txt
