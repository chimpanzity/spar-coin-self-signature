#!/usr/bin/env bash
# GPU host driver for Experiment 41, from /root/spar after association_smoke/remote_setup.sh.
# validate -> two calls per checkpoint (six in total); stops at the first failure. Nothing else is run.
set -u
cd /root/spar
export PYTHONPATH=src SPAR_CODE_COMMIT=$(cat CODE_COMMIT) SPAR_HOURLY_USD=${SPAR_HOURLY_USD:-unknown}
S=stage_status.txt
step() { n=$1; shift; "$@" > "$n.log" 2>&1; rc=$?; echo "$n exit $rc $(date -u +%FT%TZ)" >> $S; [ $rc -eq 0 ] || { echo ALL_DONE_FAIL >> $S; exit 1; }; }
R="python -m spar_dynamic.association_smoke"
step validate $R validate
step run_llama $R.gpu run --model llama
step run_mistral $R.gpu run --model mistral
step run_qwen $R.gpu run --model qwen
echo ALL_DONE >> $S
