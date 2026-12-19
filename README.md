# CP2K old LR-BSE with spin-polarised evGW₀: benchmark

CP2K's linear-response BSE in `WF_CORRELATION%RI_RPA%GW%BSE` with `SELF_CONSISTENCY EVGW0` and a spin-polarised (UKS) ground state built the screened Coulomb interaction W from the polarisability of the beta spin only. W must contain the sum of both spins, as for G₀W₀ and evGW. The fix is in `fix.patch`.

Reference: RT-BSE of CP2K (`DFT%REAL_TIME_PROPAGATION%RTBSE`, Liouvillian eigenvalues in `run-LIOUVILLIAN_EIG-1_0.dat`) with the same evGW₀ quasiparticle energies. Binaries: the current CP2K master and the same code with the fix (Noctua 2, GCC 14, OpenBLAS). `_master` / `_fix` in a folder name says which binary was used; `RTRS` folders are the RT-BSE reference.

## Lowest BSE excitation energy (eV), ABBA unless noted

| System | Functional | GW | current CP2K master | with the fix | RT-BSE | Folders |
|---|---|---|---|---|---|---|
| CuCl₄²⁻ | PBE + 35 % HF, ADMM2 | evGW₀ | 0.404 | 2.186 | 2.166 | `0001_cucl4_lr_vs_rt/CuCl4_*_admm_evgw0`, `0002_*/CuCl4admm_*` |
| CuCl₄²⁻ | PBE0 | evGW₀ | 0.429 | 1.811 | 1.807 | `0002_*/CuCl4_*` |
| NO₂ | PBE | evGW₀ | 1.555 | 2.569 | 2.574 | `0002_*/NO2_*` |
| O₂ (triplet) | PBE | evGW₀ | 4.663 | 5.997 | 6.014 | `0002_*/O2_*` |
| OH (TDA) | PBE | evGW₀ | −1.776 | 0.054 | 0.060 | `0002_*/OH_*tda*` |

Consistency check without RT-BSE, CuCl₄²⁻ with PBE + 35 % HF: G₀W₀ 1.964 eV, evGW 2.729 eV (both unchanged by the fix). evGW₀ uses the W of G₀W₀ and quasiparticle gaps between those of G₀W₀ and evGW, so its excitation must lie between 1.96 and 2.73 eV: 0.404 eV with the current CP2K master, 2.186 eV with the fix.

Unchanged by the fix (current CP2K master = fix):
- G₀W₀: OH, NO₂, O₂, H₂O, CuCl₄²⁻ (both functionals); old LR-BSE = RT-BSE within 0.01 eV for the spin-polarised ones.
- evGW: O₂, NO₂, CuCl₄²⁻ (PBE + 35 % HF, ADMM2).
- Spin-restricted evGW₀: H₂O.

OH with ABBA stops with "(A-B) not positive definite" with the current CP2K master, with the fix and in RT-BSE (G₀W₀ and evGW₀): the UKS ground state splits the degenerate π level, an instability of the ground state, not of the BSE code. OH is therefore compared in the TDA.

Paths of the cluster runs are replaced by `<run_dir>`.
