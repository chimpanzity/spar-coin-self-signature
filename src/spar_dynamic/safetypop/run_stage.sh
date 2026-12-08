#!/usr/bin/env bash
# GPU host driver for Experiment 54. Run from the deployed repo root (/root/spar) after
# src/spar_dynamic/dice_logprob_crossmodel/remote_setup.sh (Experiment 28's pins, unchanged). Needs src/, Experiment 28's main/
# records, the handoff and the frozen files of Experiment 54. Stops at the first failed stage. Restart: rerun this script; stage 1
# refuses to overwrite a finished model (skip it by passing STAGES), stage 2 resumes from the completed start keys.
# usage: STAGES="stage1:qwen stage1:mistral gate1 stage2:qwen stage2:mistral" run_stage.sh
set -u
cd /root/spar
export PYTHONPATH=src SPAR_CODE_COMMIT=$(cat CODE_COMMIT)
STAGES=${STAGES:-"stage1:qwen stage1:mistral gate1 stage2:qwen stage2:mistral"}
python -m spar_dynamic.safetypop validate > validate.log 2>&1 || { echo "validate FAIL" >> stage_status.txt; echo "ALL_DONE" >> stage_status.txt; exit 1; }
for s in $STAGES; do
  st=${s%%:*}; m=${s#*:}
  if [ "$st" = gate1 ]; then
    python -m spar_dynamic.safetypop.gpu gate1 > gate1.log 2>&1
  else
    python -m spar_dynamic.safetypop.gpu $st --model $m > ${st}_$m.log 2>&1
  fi
  rc=$?
  echo "$s exit $rc $(date -u +%FT%TZ)" >> stage_status.txt
  [ $rc -eq 0 ] || { echo "ALL_DONE" >> stage_status.txt; exit 1; }
done
echo "ALL_DONE" >> stage_status.txt
