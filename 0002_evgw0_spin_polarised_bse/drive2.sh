#!/bin/bash
# Second list (evGW and OH TDA), starts after drive.sh ended; 8 ranks, one after the other
while pgrep -f "drive.sh" > /dev/null; do sleep 30; done
for d in OH_LRold_evgw0_tdaonly_fix OH_RTRS_evgw0_tda O2_LRold_evgw_master O2_LRold_evgw_fix NO2_LRold_evgw_master NO2_LRold_evgw_fix CuCl4admm_LRold_evgw_master CuCl4admm_LRold_evgw_fix; do
  case $d in *_fix) RT=runtime_fix ;; *) RT=runtime_master ;; esac
  RT=$RT NP=8 ../run_login.sh $d; echo "$(date +%H:%M) $d done"
done
