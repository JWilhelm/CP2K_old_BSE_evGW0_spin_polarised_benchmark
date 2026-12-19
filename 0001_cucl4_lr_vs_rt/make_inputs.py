#!/usr/bin/env python3
"""Inputs of test 0001: LR-BSE (PROPERTIES%BSE) vs linearized RT-BSE Liouvillian eigenvalues.

Fixed test set (chosen before the runs): H2O (closed shell), OH (doublet), NO2 (doublet),
O2 (triplet), CuCl4^2- (doublet, Cu d9 like the Cu site of plastocyanin).
Kernels: BSE (GW energies, screened W) and TDHF (SCF energies, bare V).
Methods: LR    = PROPERTIES%BSE on the RI-AO GW of PROPERTIES%BANDSTRUCTURE%GW
         RTAO  = linRTBSE, KERNEL_RI AO, same GW as LR
         RTRS  = linRTBSE, KERNEL_RI RS, GW with RI_RS
"""
import os

MOLECULES = {
    # name: (charge, multiplicity, [(element, x, y, z) in Angstrom])
    "H2O": (0, 1, [("O", 0.0, 0.0, 0.1173), ("H", 0.0, 0.7572, -0.4692), ("H", 0.0, -0.7572, -0.4692)]),
    "OH": (0, 2, [("O", 0.0, 0.0, 0.0), ("H", 0.0, 0.0, 0.9697)]),
    "NO2": (0, 2, [("N", 0.0, 0.0, 0.0), ("O", 1.1020, 0.0, -0.4677), ("O", -1.1020, 0.0, -0.4677)]),
    "O2": (0, 3, [("O", 0.0, 0.0, 0.0), ("O", 0.0, 0.0, 1.2075)]),
    "CuCl4": (-2, 2, [("Cu", 0.0, 0.0, 0.0), ("Cl", 2.26, 0.0, 0.0), ("Cl", -2.26, 0.0, 0.0),
                      ("Cl", 0.0, 2.26, 0.0), ("Cl", 0.0, -2.26, 0.0)]),
}
POTENTIAL = {"H": "GTH-PBE-q1", "N": "GTH-PBE-q5", "O": "GTH-PBE-q6", "Cl": "GTH-PBE-q7", "Cu": "GTH-PBE-q11"}
BASIS = {"H": "aug-DZVP-MOLOPT-GTH-tier-2", "N": "aug-DZVP-MOLOPT-GTH-tier-2", "O": "aug-DZVP-MOLOPT-GTH-tier-2",
         "Cl": "aug-DZVP-MOLOPT-GTH-tier-2", "Cu": "aug-TZVP-MOLOPT-GTH-tier-2"}


# RI basis sets of the same family as Andrea's runs (file BASIS_GTH_MOLOPT_AUG_RI of his LR-BSE folder)
RI_BASIS = {"H": "RI_aug-DZVP-MOLOPT-GTH-tier-2_N_RI_019_5_3_1_0_0_0_0_error_4.6e-07",
            "N": "RI_aug-DZVP-MOLOPT-GTH-tier-2_N_RI_076_7_5_3_3_2_0_0_error_2.9e-06",
            "O": "RI_aug-DZVP-MOLOPT-GTH-tier-2_N_RI_098_s_p_d_f_g_h_i_7_6_5_4_1_1_0_error_4.2e-06",
            "Cl": "RI_aug-DZVP-MOLOPT-GTH-tier-2_N_RI_079_s_p_d_f_g_h_i_7_5_4_4_1_0_0_error_2.6e-06",
            "Cu": "RI_aug-TZVP-MOLOPT-GTH-tier-2_N_RI_116_6_5_5_4_2_1_1_error_6.8e-04"}


def kinds(elements):
    return "".join(f"""    &KIND {e}
      BASIS_SET ORB {BASIS[e]}
      BASIS_SET RI_AUX {RI_BASIS[e]}
      POTENTIAL {POTENTIAL[e]}
    &END KIND
""" for e in elements)


def make(name, method, kernel):
    charge, mult, atoms = MOLECULES[name]
    elements = sorted({a[0] for a in atoms})
    coords = "".join(f"      {e} {x:.4f} {y:.4f} {z:.4f}\n" for e, x, y, z in atoms)
    ri_rs = method == "RTRS"
    gw_rirs = """        &RI_RS T
          &AUTO_RI
          &END AUTO_RI
        &END RI_RS
""" if ri_rs else ""
    if method == "LR":
        extra_dft = ""
        bse = f"""    &BSE
      BSE_DIAG_METHOD FULLDIAG
      TDA OFF
      NUM_PRINT_EXC 40
      ENERGY_CUTOFF_OCC 1000.0
      ENERGY_CUTOFF_EMPTY 1000.0
{"      USE_KS_ENERGIES T" + chr(10) + "      &SCREENING_IN_W TDHF" + chr(10) + "      &END SCREENING_IN_W" + chr(10) if kernel == "TDHF" else ""}    &END BSE
"""
        run_type = "ENERGY"
    else:
        bse = ""
        run_type = "RT_PROPAGATION"
        kern = "      &KERNEL TDHF\n      &END KERNEL\n" if kernel == "TDHF" else ""
        extra_dft = f"""    &REAL_TIME_PROPAGATION
      APPLY_DELTA_PULSE
      DELTA_PULSE_DIRECTION 1 0 0
      DELTA_PULSE_SCALE 1.0E-3
      INITIAL_WFN SCF_WFN
      PERIODIC .FALSE.
      &PRINT
        &RESTART OFF
        &END RESTART
      &END PRINT
      &RTBSE
        LRRTBSE T
        TDA F
        KERNEL_RI {"RS" if ri_rs else "AO"}
        DIAGNOSE_LIOUVILLIAN_EIG T
        ENERGY_CUTOFF_OCC 1000.0
        ENERGY_CUTOFF_EMPTY 1000.0
{kern}      &END RTBSE
    &END REAL_TIME_PROPAGATION
"""
    md = """&MOTION
  &MD
    STEPS 2
    TIMESTEP [fs] 0.001
  &END MD
&END MOTION
""" if method != "LR" else ""
    return f"""&GLOBAL
  PROJECT {name}_{method}_{kernel}
  RUN_TYPE {run_type}
  PRINT_LEVEL MEDIUM
&END GLOBAL
{md}&FORCE_EVAL
  METHOD QS
  &DFT
    BASIS_SET_FILE_NAME ../BASIS_GTH_MOLOPT_AUG_for_excited_states
    BASIS_SET_FILE_NAME ../BASIS_GTH_MOLOPT_AUG_RI
    POTENTIAL_FILE_NAME GTH_POTENTIALS
    CHARGE {charge}
    MULTIPLICITY {mult}
    LSD {"T" if mult > 1 else "F"}
    &MGRID
      CUTOFF 500
      REL_CUTOFF 50
    &END MGRID
    &QS
      METHOD GPW
      EPS_DEFAULT 1.0E-14
    &END QS
    &POISSON
      PERIODIC NONE
      PSOLVER MT
    &END POISSON
    &SCF
      SCF_GUESS ATOMIC
      EPS_SCF 1.0E-8
      MAX_SCF 300
      ADDED_MOS -1 -1
      &DIAGONALIZATION
      &END DIAGONALIZATION
      &MIXING
        METHOD BROYDEN_MIXING
        ALPHA 0.2
        BETA 0.5
      &END MIXING
      &PRINT
        &RESTART OFF
        &END RESTART
      &END PRINT
    &END SCF
    &XC
      &XC_FUNCTIONAL PBE0
      &END XC_FUNCTIONAL
    &END XC
{extra_dft}  &END DFT
  &PROPERTIES
    &BANDSTRUCTURE
      &GW
        NUM_TIME_FREQ_POINTS 20
        &PRINT
          &RESTART OFF
          &END RESTART
        &END PRINT
{gw_rirs}      &END GW
    &END BANDSTRUCTURE
{bse}  &END PROPERTIES
  &SUBSYS
    &CELL
      ABC 14.0 14.0 14.0
      PERIODIC NONE
    &END CELL
    &COORD
{coords}    &END COORD
    &TOPOLOGY
      &CENTER_COORDINATES
      &END CENTER_COORDINATES
    &END TOPOLOGY
{kinds(elements)}  &END SUBSYS
&END FORCE_EVAL
"""


for name in MOLECULES:
    for method in ("LR", "RTAO", "RTRS"):
        for kernel in ("BSE", "TDHF"):
            d = f"{name}_{method}_{kernel}"
            os.makedirs(d, exist_ok=True)
            with open(os.path.join(d, "run.inp"), "w") as f:
                f.write(make(name, method, kernel))
