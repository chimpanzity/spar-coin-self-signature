#!/usr/bin/env bash
# GPU host driver for Experiment 46. Run from /root/spar after remote_setup.sh. Every phase is frozen; the pilot runs only if both gates pass.
set -u
cd /root/spar
export PYTHONPATH=src SPAR_CODE_COMMIT=$(cat CODE_COMMIT) SPAR_HOURLY_USD=${SPAR_HOURLY_USD:-unknown}
st() { echo "$1 $(date -u +%FT%TZ)" >> stage_status.txt; }
python -m spar_dynamic.mirrored_ab validate > validate.log 2>&1 || { st "validate FAIL"; st ALL_DONE; exit 1; }
for m in qwen mistral llama; do python -m spar_dynamic.mirrored_ab.gpu G --model $m > G_$m.log 2>&1; st "G $m exit $?"; done
for m in qwen mistral llama; do python -m spar_dynamic.mirrored_ab.gpu D --model $m > D_$m.log 2>&1; st "D $m exit $?"; done
python -m spar_dynamic.mirrored_ab.gates lock > gates.log 2>&1; st "lock exit $?"
for m in qwen mistral llama; do python -m spar_dynamic.mirrored_ab.gpu H --model $m > H_$m.log 2>&1; st "H $m exit $?"; done
for p in gate1 cards gate2 go; do python -m spar_dynamic.mirrored_ab.gates $p >> gates.log 2>&1; st "$p exit $?"; done
for m in qwen mistral llama; do python -m spar_dynamic.mirrored_ab.gpu P --model $m > P_$m.log 2>&1; st "P $m exit $?"; done
st ALL_DONE
