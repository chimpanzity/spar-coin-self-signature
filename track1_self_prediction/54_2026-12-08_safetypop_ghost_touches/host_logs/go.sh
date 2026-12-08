#!/usr/bin/env bash
cd /root/spar
echo "setup start $(date -u +%FT%TZ)" >> stage_status.txt
if bash src/spar_dynamic/dice_logprob_crossmodel/remote_setup.sh > setup.log 2>&1; then
  echo "setup ok $(date -u +%FT%TZ)" >> stage_status.txt
  SPAR_START_EPOCH=1796752153 SPAR_HOURLY_USD=1.25 SPAR_FIXED_USD=3.0 bash src/spar_dynamic/safetypop/run_stage.sh
else
  echo "setup FAIL $(date -u +%FT%TZ)" >> stage_status.txt; echo ALL_DONE >> stage_status.txt
fi
