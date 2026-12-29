# Clocks and Exposure Events of the Chinese Historical Plate Archive: 10,733 Mislabelled START_O Epochs Across 5 Observatories (1901-1998) (v1.0.0)

**Author:** David Jimenez Alba (`@noemascope`, ORCID: `0009-0007-2264-3540`)  
**SkyDex Bounty Hunt:** `/hunt: misdated-historical-images`  
**Calibrated Classification (`DISCOVERY_CLASSIFICATION_SCALE.md` v1.0; independently audited across 4 rounds & certified by `GPT-6.3 Astra max` R4, `VERDICT: ASTRA_CERTIFIED_P2_EUREKA`):**
- **Certified Grade:** **`S · E2 · [INFRA]`** *(Shared public timing reference audit covering China-VO / NADC `DOI 10.12149/100742` [15,696 scanned plates, 1901-1998] and its downstream photometric release `DOI 10.12149/103032` [15,680 tables, 10,718 exact-stem / 10,719 exposure-level affected])*

## Prior Work & Complete Attribution
- **Archive, Observatories & Digitization Team:** Shanghai Astronomical Observatory (SHAO), Sheshan Plate Archive, National Astronomical Data Center (China-VO / NADC), Purple Mountain Observatory, Beijing Astronomical Observatory (NAOC), Yunnan Observatory, Qingdao Observatory, and the digitization/calibration papers Shang et al. (2024, RAA 24, 055010, `arXiv:2403.09094`), Ma et al. (`arXiv:2507.10270`), Yu et al. (2025, `arXiv:2510.08643`), and Xu et al. (`arXiv:2604.04714`).
- **Methodology & External Data:** Joshua S. Bloom (`Color Blind Date++`, `profjsb/blinddate`), Minor Planet Center (MPC), NASA JPL Horizons (`324@399` Shaho & `330@399` Purple Mountain), ESA/Gaia DPAC (DR2/DR3), VizieR (`I/355`), and MAST. All verification and analysis code in `bundle_p2_v4/` is independently written.

## Key Certified Results (100% Offline-Reproducible Across All 15,696 Public Plates)
1. **Four Unlabelled Timing Regimes Inside `START_O` (`10,733` Repaired Plates out of `13,975` Timed-and-Positioned; `TIMESYS = -999`):**
   - **`5,888` UT Midpoints Stored as Starts:** Primarily Purple Mountain asteroid series (`09`, `10` from plate `N604` on 31 Oct 1956, `11` from 2 Apr 1957) and Qingdao comet `H` series, contradicting the header comment `"Beginning time of the first observation"` (true starts sit half an exposure earlier, median `-12 min`, up to `-67.5 min`). An additional `41` decided UT midpoints with unknown duration retain `middle_ut` and keep `start_ut` blank.
   - **`4,845` Unlabelled Non-UT Clocks:** Beijing time (`-480 min`), 12-hour Beijing dial (`+240 min`), or sidereal time across Beijing (`3,721`), Shanghai (`842`), Yunnan (`381`), and Qingdao (`60`).
   - **Per-Plate vs Series Evidence Separation (`outputs/plates_checked.csv`):** `5,306` `shown on the plate`, `3,185` `by its series, plate agrees`, `2,242` `by its series`, plus orthogonal `clock_evidence`, `event_evidence`, `date_evidence`, `duration_status`, and `identity_status` columns. All `186` open-event rows (incl. quarantined `N601-N603` & `T1293`) leave physical times blank and record rival hypotheses.
2. **Five Independent Lines of Verification:**
   - **Moving-Object Recovery on Beijing Scans:** Excluding the entire fitted 2/3 June 1986 night (`19` independent ordinary scans), exact proposed epochs recover **`48` object-scan matches of `41` distinct asteroids on `14/19` scans vs `0 / 0 / 0`** at the recorded UT reading (`65` matches / `44` bodies / `18` scans across all `23` ordinary BJ scans vs `0 / 0 / 0`).
   - **Two-Tube Shutter Geometry & Pixel Trail Cuts:** On Purple Mountain double-tube unequal-exposure pairs, **`938` pairs vs `3`** favor midpoint storage (agreeing on common physical shutter openings after subtracting `E/2`, `52` neither); consecutive distant-field pairs overlap `361` times as starts vs `16` as midpoints; `55` pixel strips on `12` scans directly measure shutter openings (`10/11` test scans beat all 4 side paths; `SN2339` `+6m` & `T2249` misses disclosed).
   - **Differential Atmospheric Refraction (`10,254` Quality-Passing Plates):** Opposite single-column peaks (`1,497` BT vs `1` UT on BJ Schmidt; `1,587` BT vs `25` UT on BJ astrograph; `40` BT vs `4,088` UT at Purple Mountain; Shanghai V/S/1.56m/G held-out).
   - **Downstream Photometric Propagation (`DOI 10.12149/103032`) & RR Lyrae Light Curves:** Affects **`10,718/15,679`** exact-stem photometric tables (**`10,719/15,680`** exposure-level counting the verified `12,114/12,114` Gaia DR2 alias `BJ8703SD2899001-B.fits` <-> `BJ87003SD2899001.out` once), **all `8/8` points** in the official NADC user-guide worked example (`100010654245248128.fits`), and improves **`26/29` multi-observatory Gaia DR3 RR Lyrae light curves (`+169.042` joint `ln L`, `+204.985` Beijing over UT across `206` stars / `6,645` points)**.
   - **Auxiliary Infrastructure Findings:** Reversed `phot_r_mean_mag` / `phot_b_mean_mag` headers in `.out` star lists (`0.021`/`0.010` vs `0.821`/`0.790` mag against Gaia DR3), `24` suspect records of other plates (`13` with replacement starts), two nights (`22` plates) + `15` single plates with 4-quarter anomalous effective colour response, `1,158` live FITS primary header reconciliations, `ZT5711T1930001` `target_field_mismatch` (`67.76`/`69.05 deg`, withheld), and Astra R4's additional warning on `(1148) Rarahu` on `ZT7509SN1577001`/`SN1578` (`9.39`/`9.31 deg`, suspect label outside claimed residual coverage).
3. **Honest Boundaries & Disclosures:**
   - Audited `72`-row ledger: `42` held, `18` missed, `12` untested (incl. `DA1885` single-asteroid false blind date, Purple Mountain `91.7%` refraction acceptance, Purple Mountain RR Lyrae missing `20m`/`50` thresholds, `1,397` `after_midnight_unchecked` dates, and `3,496` unlinked numbered-`OBJECT` keys outside the delimited `6,912`-pair MPC check). Users must carry the per-row evidence and date flags into downstream reductions.

**Complete Offline Archive (Zenodo Permanent DOI):** [10.5281/zenodo.25735737](https://doi.org/10.5281/zenodo.25735737)  
**Sealed `bundle_p2_v4/SHA256SUMS.txt` SHA-256 (`377` payloads, `378` files, `69,795,464` bytes):** `8bb9cee7c813e58bbe5fe62a987b19eef6250cd5a9926bbda6918a96d0d69c30`

## Verbatim Referee Trail (`GPT-6.3 Astra max`, 4 Rounds)
- `ASTRA_AUDIT_R1.md` .. `ASTRA_AUDIT_R4.md`: Independently verified all `4/4` immutable release seals, live China-VO FITS/out/photometric inventories (`15,696`/`15,696`/`15,680`), `SD2899` (`12,114/12,114` exact Gaia DR2 match), live MPC (`91/91` lines), live JPL Horizons (`330@399` & `324@399`), live Gaia DR3 RR Lyrae (`350` stars), live Gate V0 (`0` competing reports across SkyDex, Zenodo, DataCite, Crossref, arXiv, GitHub, and China-VO), `2/2` independent clean regenerations from `352` frozen inputs, and `2/2` drained suspended-start outer Win32 Job Object cold replays (`341.914 / 342.789 MiB <= 400.0 MiB`, `176/176` PASS, `0 B` stderr, `378/378` byte-identical) -> **`S · E2 · [INFRA]`**, **`VERDICT: ASTRA_CERTIFIED_P2_EUREKA`**.

## Quick Offline Reproduction
```bash
cd bundle_p2_v4
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python -I -B verify_offline.py --pin 8bb9cee7c813e58bbe5fe62a987b19eef6250cd5a9926bbda6918a96d0d69c30
```
