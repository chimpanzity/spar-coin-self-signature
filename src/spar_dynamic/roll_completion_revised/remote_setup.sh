#!/usr/bin/env bash
# GPU host setup for Experiment 44: Experiment 28's setup unchanged (pins, Qwen and Mistral downloads), after upgrading Brotli, whose
# image version 1.1.0 broke Hugging Face HTTP downloads on the Experiment 41-43 hosts (download plumbing only).
set -euo pipefail
pip install -q -U 'brotli>=1.2'
bash src/spar_dynamic/dice_logprob_crossmodel/remote_setup.sh
echo SETUP44_DONE
