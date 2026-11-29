#!/usr/bin/env bash
# GPU host setup for Experiment 43: Experiment 40's setup unchanged (pins, Qwen and Mistral downloads, verified Llama), after upgrading
# Brotli, whose image version 1.1.0 broke Hugging Face HTTP downloads on the Experiment 41/42 host (download plumbing only).
set -euo pipefail
pip install -q -U 'brotli>=1.2'
bash src/spar_dynamic/corpus_pilot/remote_setup.sh
echo SETUP43_DONE
