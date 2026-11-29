#!/usr/bin/env bash
# GPU host driver for Experiment 40, from /root/spar after corpus_pilot/remote_setup.sh.
# validate -> S (smoke) for each checkpoint -> select (frozen rule) -> C (corpus) for each checkpoint; stops at the first failure.
set -u
cd /root/spar
export PYTHONPATH=src SPAR_CODE_COMMIT=$(cat CODE_COMMIT) SPAR_HOURLY_USD=${SPAR_HOURLY_USD:-unknown}
S=stage_status.txt
step() { n=$1; shift; "$@" > "$n.log" 2>&1; rc=$?; echo "$n exit $rc $(date -u +%FT%TZ)" >> $S; [ $rc -eq 0 ] || { echo ALL_DONE_FAIL >> $S; exit 1; }; }
R="python -m spar_dynamic.corpus_pilot"
step validate $R validate
step S_llama $R.gpu S --model llama
step S_mistral $R.gpu S --model mistral
step S_qwen $R.gpu S --model qwen
step select $R.gpu select
step C_qwen $R.gpu C --model qwen
step C_mistral $R.gpu C --model mistral
step C_llama $R.gpu C --model llama
echo ALL_DONE >> $S
