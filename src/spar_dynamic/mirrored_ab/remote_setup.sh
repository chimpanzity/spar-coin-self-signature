#!/usr/bin/env bash
# GPU host setup for Experiment 46: Experiment 43's setup unchanged (Brotli upgrade; Experiment 40 pins; Qwen, Mistral and verified Llama),
# plus scikit-learn for the Gate 2 matcher (CPU).
set -euo pipefail
pip install -q 'scikit-learn==1.7.2'
bash src/spar_dynamic/dice_coin_forced_choice/remote_setup.sh
python -c "import sklearn, numpy; print('sklearn', sklearn.__version__, 'numpy', numpy.__version__)"
echo SETUP46_DONE
