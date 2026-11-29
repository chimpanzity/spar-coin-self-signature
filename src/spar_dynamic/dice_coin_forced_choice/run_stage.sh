#!/usr/bin/env bash
# GPU host driver for Experiment 43, from /root/spar after remote_setup.sh. validate -> J per checkpoint; stops at first failure.
set -u
cd /root/spar
export PYTHONPATH=src SPAR_CODE_COMMIT=$(cat CODE_COMMIT) SPAR_HOURLY_USD=${SPAR_HOURLY_USD:-unknown}
S=stage_status_43.txt
step() { n=$1; shift; "$@" > "x43_$n.log" 2>&1; rc=$?; echo "$n exit $rc $(date -u +%FT%TZ)" >> $S; [ $rc -eq 0 ] || { echo ALL_DONE_FAIL >> $S; exit 1; }; }
R="python -m spar_dynamic.dice_coin_forced_choice"
step validate $R validate
step J_qwen $R.gpu J --model qwen
step J_mistral $R.gpu J --model mistral
step J_llama $R.gpu J --model llama
echo ALL_DONE >> $S
