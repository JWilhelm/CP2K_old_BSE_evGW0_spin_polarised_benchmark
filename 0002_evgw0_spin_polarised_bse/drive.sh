#!/bin/bash
# Test of the evGW0 open-shell BSE screening fix: one folder after the other, 8 ranks; *_fix with runtime_fix, else runtime_master
R=../run_login.sh
for d in OH_RTRS_evgw0 \
         NO2_LRold_evgw0_master NO2_LRold_evgw0_fix NO2_RTRS_evgw0 O2_LRold_evgw0_master O2_LRold_evgw0_fix O2_RTRS_evgw0 \
         H2O_LRold_evgw0_master H2O_LRold_evgw0_fix H2O_RTRS_evgw0 \
         OH_LRold_g0w0_master OH_LRold_g0w0_fix NO2_LRold_g0w0_master NO2_LRold_g0w0_fix O2_LRold_g0w0_master O2_LRold_g0w0_fix \
         H2O_LRold_g0w0_master H2O_LRold_g0w0_fix CuCl4admm_LRold_g0w0_fix \
         CuCl4_LRold_evgw0_master CuCl4_LRold_evgw0_fix CuCl4_RTRS_evgw0 CuCl4_LRold_g0w0_master CuCl4_LRold_g0w0_fix; do
  case $d in *_fix) RT=runtime_fix ;; *) RT=runtime_master ;; esac
  RT=$RT NP=8 $R $d
  echo "$(date +%H:%M) $d done"
done
