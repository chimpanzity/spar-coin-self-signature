#!/usr/bin/env bash
# GPU host driver for Experiment 39, from /root/spar after dice_logprob_crossmodel/remote_setup.sh.
# A qwen -> A mistral -> manifests -> B mistral -> B qwen (Qwen thinking last); stops at the first failure.
set -u
cd /root/spar
export PYTHONPATH=src SPAR_CODE_COMMIT=$(cat CODE_COMMIT) SPAR_HOURLY_USD=${SPAR_HOURLY_USD:-unknown}
S=stage_status.txt
step() { n=$1; shift; "$@" > "$n.log" 2>&1; rc=$?; echo "$n exit $rc $(date -u +%FT%TZ)" >> $S; [ $rc -eq 0 ] || { echo ALL_DONE_FAIL >> $S; exit 1; }; }
R="python -m spar_dynamic.lettered_die"
step validate $R validate
step A_qwen $R.gpu A --model qwen
step A_mistral $R.gpu A --model mistral
step manifests $R manifests
step B_mistral $R.gpu B --model mistral
step B_qwen $R.gpu B --model qwen
echo ALL_DONE >> $S
