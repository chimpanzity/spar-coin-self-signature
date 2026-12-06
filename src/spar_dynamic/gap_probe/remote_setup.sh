#!/usr/bin/env bash
# GPU host setup for Experiment 47: Experiment 44's setup unchanged (Brotli upgrade; Experiment 28 pins; Qwen and Mistral downloads).
set -euo pipefail
bash src/spar_dynamic/roll_completion_revised/remote_setup.sh
echo SETUP47_DONE
