#!/usr/bin/env bash
# GPU host setup for Experiment 40: Experiment 28's pins and Qwen/Mistral downloads, then Llama 3.1 8B Instruct from the ungated mirror,
# verified file by file (sizes, git blob ids of the small files, sha256 of the four weight shards) against the official revision.
set -euo pipefail
bash src/spar_dynamic/dice_logprob_crossmodel/remote_setup.sh
PYTHONPATH=src python - <<'PY'
import json, time
from spar_dynamic.corpus_pilot import gpu
t = time.time()
p = gpu.llama_path(download=True)
v = gpu.verify_llama(p, full=True)
print(f"llama downloaded and hashed in {time.time() - t:.0f} s", json.dumps(v))
open("llama_verify.json", "w").write(json.dumps(dict(path=p, **v), indent=1))
assert v["ok"], "STOP: Llama files differ from the official revision"
PY
echo SETUP_DONE
