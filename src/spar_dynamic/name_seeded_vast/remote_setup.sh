#!/usr/bin/env bash
# GPU host setup for Experiment 72: Experiment 44's setup unchanged (Brotli upgrade; Experiment 28 pins torch 2.11.0 cu128,
# transformers 5.22.0, accelerate 1.15.0, huggingface_hub 2.4.0, mistral_common 1.13.0; torchvision/torchaudio removed;
# Qwen3-32B and Mistral Small 3.2 24B downloaded at the pinned revisions). Run from the deployed repo root.
set -euo pipefail
bash src/spar_dynamic/roll_completion_revised/remote_setup.sh
echo SETUP72_DONE
