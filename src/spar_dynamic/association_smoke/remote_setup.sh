#!/usr/bin/env bash
# GPU host setup for Experiment 41: Experiment 40's setup unchanged (Experiment 28 pins, Qwen and Mistral downloads, Llama 3.1 8B Instruct
# from the ungated mirror verified file by file against the official revision).
set -euo pipefail
bash src/spar_dynamic/corpus_pilot/remote_setup.sh
echo SETUP41_DONE
