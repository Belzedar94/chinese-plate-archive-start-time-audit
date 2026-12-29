# Clocks of the Chinese plate archive (Revision 4)

10,733 plates of the archive "Digitized Data of China Astronomical Plates" (https://doi.org/10.12149/100742, full 15,696-plate public census) have a `START_O` time that is not the start of the exposure in universal time, and nothing in the archive says so. This folder holds the repaired table, orthogonal evidence flags, receipts (including the `SD2899` 12,114-source crosswalk and `T1930` Horizons field check), and offline verification programs. Read `REPORT.md` first.

**The table you want** is `outputs/plates_checked.csv`: one line per plate with `recorded_instant_ut` (13,322 decided clocks), physical `start_ut` (13,047 usable), physical `middle_ut` (13,063 usable), and explicit orthogonal evidence columns (`clock_evidence`, `event_evidence`, `date_evidence`, `duration_status`, `identity_status`). Open-event rows leave disputed physical instants blank (listing rival hypotheses), and unknown-duration UT midpoints retain `middle_ut` while leaving `start_ut` blank.

## How to check this folder

Python 3.10 or newer with numpy and scipy. No network is needed.

    python -I -B verify_offline.py --pin SHA256_OF_SHA256SUMS.txt

The pin comes from whoever gave you this folder, by another channel. Without `--pin`, the script proves internal consistency only, not custody or origin. The verifier checks `SHA256SUMS.txt`, copies the verified files from memory to a private temporary directory, re-verifies the snapshot, and runs `code/checks.py` with single-threaded BLAS (`OPENBLAS_NUM_THREADS=1`). That validates all table schemas, cross-table joins (checking all 15,811 MPC associations), physical output invariants and round-trips, plants damaged copies and semantic violations, repeats measurements on 164 star lists, replays all 33 blind asteroid searches, rebuilds all tables, figures, and texts byte-for-byte, runs `code/second_count.py` with matched definitions and discordant-key reporting, and verifies all frozen `protocol/*.sha256` digests.

## What can be repeated here and what cannot

- Repeated in full: every table in `outputs/` (including `outputs/protocol3_by_year.csv`), every figure in `figures/`, every document, all 33 blind asteroid searches from saved spot/ephemeris arrays, and the pixel shutter test from `data/strips.npz`.
- Repeated on a sample: shear, star-motion epoch, and colour term on 164 saved star lists (`data/star_lists/`). Full `.out` star lists across the archive total ~60 GB; `data/squeeze.csv` and `data/star_years.csv` record every star-list SHA-256.
- Not repeatable offline here: handwritten envelope readings (`data/envelopes.csv` records every JPEG SHA-256), upstream FITS scanning/extraction (`receipts/header_normalization_log.csv` logs all 1,158 live FITS primary header reconciliations), strip cutting (`provenance_code/`), and live Gate V0 queries (`receipts/pages.csv` & `receipts/searches.csv`). The offline verifier checks internal consistency and contradictions on these inputs, not upstream acquisition.
- Informational fields unused by core calculations: `rms_arcsec` in `data/squeeze.csv`, `g_mag`, `plates_xinglong` and `plates_purple_mountain` in `data/pulsating/stars.csv`, `horizons_target`, and free-text remarks in `receipts/searches.csv`.

## Folders

`data/` frozen inputs, `code/` pipeline and verifier modules, `outputs/` derived tables and `numbers.json`, `figures/` seven plain SVGs, `protocol/` frozen rules and digests (unchanged from revision 1), `receipts/` live Gate V0, Gaia colour swap, user-guide FITS extraction, inventory reconciliation, and FITS header normalization receipts, `provenance_code/` upstream acquisition scripts.

Archive data: China-VO / National Astronomical Data Center / SHAO. Text and tables of this folder: CC BY 4.0. Programs: MIT.
