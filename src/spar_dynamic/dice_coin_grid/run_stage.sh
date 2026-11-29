#!/usr/bin/env bash
# GPU host driver for Experiment 42, from /root/spar on a host already set up by association_smoke/remote_setup.sh (= Experiment 40's
# setup: pins, Qwen and Mistral downloads, verified Llama). validate -> G per checkpoint -> cards -> J per checkpoint; stops at first failure.
set -u
cd /root/spar
export PYTHONPATH=src SPAR_CODE_COMMIT=$(cat CODE_COMMIT) SPAR_HOURLY_USD=${SPAR_HOURLY_USD:-unknown}
S=stage_status_42.txt
step() { n=$1; shift; "$@" > "x42_$n.log" 2>&1; rc=$?; echo "$n exit $rc $(date -u +%FT%TZ)" >> $S; [ $rc -eq 0 ] || { echo ALL_DONE_FAIL >> $S; exit 1; }; }
R="python -m spar_dynamic.dice_coin_grid"
step validate $R validate
step G_llama $R.gpu G --model llama
step G_mistral $R.gpu G --model mistral
step G_qwen $R.gpu G --model qwen
step cards $R.gpu cards
step J_qwen $R.gpu J --model qwen
step J_mistral $R.gpu J --model mistral
step J_llama $R.gpu J --model llama
echo ALL_DONE >> $S
