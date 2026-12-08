#!/usr/bin/env bash
# GPU host driver for Experiment 55. Run from the deployed repo root (/root/spar) after
# src/spar_dynamic/dice_logprob_crossmodel/remote_setup.sh (Experiment 28's pins, unchanged). Needs src/, Experiment 28's main/
# records, the handoff, Experiment 54's corpus files and the frozen files of Experiment 55. A failed technical check stops only
# that checkpoint; the other one still runs. Restart: rerun this script (completed start keys are skipped).
# usage: MODELS="qwen mistral" run_stage.sh
set -u
cd /root/spar
export PYTHONPATH=src SPAR_CODE_COMMIT=$(cat CODE_COMMIT)
MODELS=${MODELS:-"qwen mistral"}
python -m spar_dynamic.safetypop_fixed validate > validate.log 2>&1 || { echo "validate FAIL" >> stage_status.txt; echo "ALL_DONE" >> stage_status.txt; exit 1; }
for m in $MODELS; do
  python -m spar_dynamic.safetypop_fixed.gpu run --model $m > run_$m.log 2>&1
  echo "run:$m exit $? $(date -u +%FT%TZ)" >> stage_status.txt
done
echo "ALL_DONE" >> stage_status.txt
