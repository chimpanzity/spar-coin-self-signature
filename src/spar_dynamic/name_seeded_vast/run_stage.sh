#!/usr/bin/env bash
# GPU host driver for Experiment 72. Run from the deployed repo root after remote_setup.sh.
# validate -> stage1 qwen -> stage1 mistral -> gate -> stage23 qwen -> stage23 mistral; each step logged, stopping at the first failure.
set -u
cd "$(dirname "$0")/../../.."
export PYTHONPATH=src SPAR_CODE_COMMIT=$(cat CODE_COMMIT) SPAR_HOURLY_USD=${SPAR_HOURLY_USD:-unknown}
step() { name=$1; shift; "$@" > "log_$name.txt" 2>&1; rc=$?; echo "$name exit $rc $(date -u +%FT%TZ)" >> stage_status.txt; [ $rc -eq 0 ] || { echo "ALL_DONE" >> stage_status.txt; exit 1; }; }
step validate python -m spar_dynamic.name_seeded_vast validate
step stage1_qwen python -m spar_dynamic.name_seeded_vast.gpu stage1 --model qwen
step stage1_mistral python -m spar_dynamic.name_seeded_vast.gpu stage1 --model mistral
step gate python -m spar_dynamic.name_seeded_vast.gpu gate
step stage23_qwen python -m spar_dynamic.name_seeded_vast.gpu stage23 --model qwen
step stage23_mistral python -m spar_dynamic.name_seeded_vast.gpu stage23 --model mistral
echo "ALL_DONE" >> stage_status.txt
