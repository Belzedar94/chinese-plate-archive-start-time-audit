S . E1 . [INFRA]

# ASTRA_R2 independent final P2 referee report on the Chinese photographic plates

28 December 2026 UTC | SkyDex /hunt misdated-historical-images | run_05/bundle_p2_v2 | revision 2

**Withhold certification of this release.** I find a real and consequential clock and exposure-event error. I also find two specific discrepancies in the proposed reconciliation. A photometric table excluded by name contains the very same 12,114 sources as an included image. The promised numbered-asteroid test misses a plate whose two named targets are over 67 degrees from its field centre. Both results can be checked against the public data. Neither depends on a synthetic change to the package.

The first line grades the combined claim submitted for certification, including the reconciled correction product. Under the conjunction rule of `DISCOVERY_CLASSIFICATION_SCALE.md` v1.0, a critical identity control still fails. **The narrower timing discovery earns S . E2 . [INFRA].** A user of [the images](https://doi.org/10.12149/100742) and [the photometry](https://doi.org/10.12149/103032) needs both a clock and an exposure event to recover an epoch. A universal-time reading of the Beijing series and a further half exposure added to late Purple Mountain asteroid midpoints make demonstrably wrong predictions. Distinct moving bodies, two cameras, actual shutter profiles, shared variable stars and the official example establish the consequence for a common reference. This meets the Stripe 82 / MPC 705 impact anchor independently of the size of the batch.

I would revisit that finding if independently timed logs or a representative held-out series made the uniform UT/start model predict the same positions and phases as well. This reanalysis uses existing observations. E3 would require external recovery of the specified result, documented acceptance, or a verified archive repair. I found none. Preserve `published = false` and `certified = false`.

| R1 condition | R2 disposition |
|---|---|
| 1. Inventories, original fields and station | Image census, main header repairs, station and sensitivity pass. Literal filename intersection passes. Exposure reconciliation remains open at SD2899. |
| 2. Physical instants and conservation | The R1 open-event, missing-duration, overlap and partition defects are repaired. The physical values round-trip with the exceptional rules. SD2800 still hides a one-day adjustment in a status string. The literal `right` count needs a qualification. |
| 3. Predictions, reporting and tests | Guide, scan units, year table, outstanding misses and figures substantially corrected. The numbered-OBJECT test fails its stated purpose. The independent count uses different selections for several subsidiary results. |
| 4. New custody, scientific review, priority and two cold runs | Completed. Both jobs drained and passed below the ceiling. Zero competing reports found in the live screen, with a coverage correction to the receipt. |

I used `PLAYBOOK_PRE_RELEASE_FORENSICS.md` and the four closing conditions of [the R1 report](ASTRA_R1_CHINESE_PLATES_AUDIT.md). I reviewed the five root documents, verdict, entry point, calculation and verification code, acquisition and export code, frozen protocols, amendments, lists, hashes and receipts. Below, unqualified paths refer to `bundle_p2_v2/`. I distinguished new measurements from reanalysis of frozen inputs and checks performed by the authors' verifier. All scratch work and runs used `D:/tmp_astra_cn_plates_r2/`. Neither source tree was executed in place, altered, resealed or published.

## 1. External custody and replay

I enumerated both directories independently of their manifests, hashed every file, reconstructed each sorted two-space LF manifest in memory and compared it byte for byte. All three external SHA-256 pins match.

| Object | Measured SHA-256 |
|---|---|
| `bundle_p2/SHA256SUMS.txt` | `40fc040e0428ba5ce0f02faa35b6067bae8afd6b959eceae28d8ab3acced7868` |
| `bundle_p2_v2/SHA256SUMS.txt` | `07e6f707e19235e1ec93ba891c61317f122dfd9d4e5b862e11c77bc67b65afa1` |
| `bundle_p2_v2/verify_offline.py` | `87be1b0c87596eb5a6e043aedebe3ef5dc2defd40862cc5303d6884b2b4734ff` |

The predecessor has 371 payloads plus its manifest, 372 files, 67,836,518 bytes and zero caches. Revision 2 has 375 plus one, 376 files, 69,736,361 bytes (66.505776 MiB) and zero caches. Both have 17 subdirectories. All 49 protocol paths and contents agree. No extra files, case collisions, alternate data streams, reparse points or multiply linked files appeared. I compared the source inventories, content hashes, file identities and modification times again after testing. No change was detected.

Of 376 files, 208 are NPZ. All other 168 decode as UTF-8. I found zero U+2013 or U+2014 characters, including in the CSVs and SVGs. All five JSON files parse strictly under RFC 8259 with rejection of nonfinite tokens and duplicate object names. The target verdict gives revision 2 and two false Boolean flags.

### Outer Win32 measurements

I used a fresh verified copy, private temporary directory, new interpreter and separate unnamed outer job for each run. I used 64-bit Python 3.12.0, NumPy 2.3.5 and SciPy 1.18.0. The command in each copy was

~~~powershell
$env:OPENBLAS_NUM_THREADS = '1'
python -I -B verify_offline.py --pin 07e6f707e19235e1ec93ba891c61317f122dfd9d4e5b862e11c77bc67b65afa1
~~~

I started the process suspended with redirected handles, assigned it to the job, confirmed one total and one active process, then resumed the primary thread. I polled `JobObjectBasicAccountingInformation` at approximately 25 ms intervals. Only after `ActiveProcesses == 0` did I query `JobObjectExtendedLimitInformation.PeakJobMemoryUsed`, read the exit status and close the job. The second launch followed drain and verification of the first copy. Cold here means new process trees and new staging areas. I did not flush the Windows file cache.

| UTC start to drain, 2026-12-28 | Outer s | Polls | Total / active | Peak bytes | MiB | rc | stderr | Checks |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 22:34:28.028 to 22:44:44.029 | 615.993 | 23,945 | 3 / 0 | 358,735,872 | 342.1172 | 0 | 0 B | 162/162 |
| 22:44:54.434 to 22:54:41.045 | 586.601 | 22,782 | 3 / 0 | 359,555,072 | 342.8984 | 0 | 0 B | 162/162 |

Both jobs passed the separate manifest check and the 400.0 MiB limit. Both private temp directories drained empty. Each stdout had 16,899 bytes. Only six elapsed-time lines differed. In run order the stdout SHA-256 values were `85414bf60ce789ed0304819c13134b2bb155787f15bb815829e42998a74a3a7a` and `5d048eb3f539d6fd6b9e63eacc96999bba431fa0f85d4608906a6165e57e2c60`.

**Sealed == Cold 1 == Cold 2 on 376/376 paths and bytes.** I compared the three files directly at each relative path after both runs. The entry point also checks the pin and stages a private execution copy. Its actual rebuild covers 11 CSVs and `numbers.json`, seven SVGs, five root Markdown documents and `VERDICT.json`. The 25 generated products compare exactly, including newline preservation for generated text. The other 351 files, including the manifest, are frozen inputs, code and supporting material. Full-tree equality establishes deterministic replay from that material. Acquisition of every original scan and independent transcription of all envelopes lie outside this result.

## 2. R1 condition 1, tracing the two releases

### Public inventories and the SD2899 exception

I parsed all three live indexes and compared sets, including the photometric band, with the frozen CSVs. The [image directory](https://casdc.china-vo.org/archive/China-Astronomical-Plates/fits/) and [star-list directory](https://casdc.china-vo.org/archive/China-Astronomical-Plates/out/) give the same 15,696 keys as `data/plates.csv` and `outputs/plates_checked.csv`. The [photometric directory](https://casdc.china-vo.org/archive/CAP-PhotometricCatalogs/table/) gives the same 15,680 tables as `data/photometric_release.csv`. The four additions in `receipts/inventory_reconciliation.csv` account for the R1 deficit.

I refit the [SD1404 star list](https://casdc.china-vo.org/archive/China-Astronomical-Plates/out/BJ8203SD1404001.out), SHA-256 `fd113915977da3a28d66b443812c5448a5e1e8a5e01d95a77440704181c1e028`. I propagated DR2 positions with proper motions to 1982.5, accounted for the cosine in the RA component, fitted a clipped quadratic plate projection and used the local Jacobian for shear. With 2,736 stars retained, minimum chi-square is 49.45244, above 9. The 1982-01-01 18:15 reading yields 10:15 UT start and 10:22:30 midpoint by series alone. No extra direct clock vote is warranted. `YN8105Y2001`, `YN8105Y5001` and `YN8105Y6001` remain untimed with the missing-value sentinel.

| Join unit | Common | Image only | Photometry only | In 10,733 batch |
|---|---:|---:|---:|---:|
| Exact filename stems, as sealed | 15,679 | 17 | 1 | 10,718 |
| Same join plus the one demonstrated SD2899 alias | 15,680 | 16 | 0 | 10,719 |

The [short-key FITS request](https://nadc.china-vo.org/data/data/legacyplate-image/file?path=scan&ext=fits&id=BJ8703SD2899001) returns a warning in HTML with HTTP 200. This supports the literal receipt. One of the 17 unmatched image names is `BJ87003SD2899001`, with an extra zero. Its [primary header](https://casdc.china-vo.org/archive/China-Astronomical-Plates/fits/BJ87003SD2899001.fits) gives `CD_PLA = SD2899`, 1987-12-22 01:46:00, 20 minutes, GG13. It is the only SD2899 in the image table. The output assigns BT, start 1987-12-21 17:46 UT and middle 17:56 UT, with the post-midnight night unchecked. It is in the batch.

I tested identity at source level, without relying on spelling. For replication, the two full downloads are

| Public data | Bytes | SHA-256 |
|---|---:|---|
| [Long-key star list](https://casdc.china-vo.org/archive/China-Astronomical-Plates/out/BJ87003SD2899001.out) | 3,235,092 | `ee1f02c621313206aff3c0f578ceefa8d9e23896ddb94e48b7c7ff20dc36208e` |
| [Short-key B catalogue](https://casdc.china-vo.org/archive/CAP-PhotometricCatalogs/table/BJ8703SD2899001-B.fits) | 1,854,720 | `0174dbc9f9f849074045bd46ee506d5da9bd60893dc1274e2bd3ef22a3e54f5f` |

The list digest also matches `data/squeeze.csv`. At byte offset `11520 + 152*i` of the catalogue, starting at i = 0, I decoded five big-endian doubles (RA, Dec, XWIN_IMAGE, YWIN_IMAGE, MAG_AUTO) and the 19-byte DR2 identifier at row offset 125. They agree exactly, in order, with whitespace fields 14, 15, 2, 3, 4 and 23 of the non-comment list rows, counting fields from 1. **12,114/12,114 rows agree**, with 12,114 distinct identifiers and 12,114 distinct X/Y/magnitude triples. This establishes the crosswalk. Keep both raw names, both join units and the direct-fetch failure. A global zero-stripping rule would be unjustified. The change concerns the downstream overlap, with no change to the number of image corrections.

### FITS provenance

I differenced every cell of the two `data/plates.csv` files by filename. The normalization log has **2,014 entries on 1,025 files**, comprising 965 `CD_PLA`, 965 `OBJECT`, 74 `FILTER_O` and six `EXP_O` scalar changes, plus four `ALL` insertions. Thus there are 2,010 scalar edits. The log accounts for the complete difference.

I fetched primary headers in byte ranges up to 11,520 bytes and parsed 80-byte cards through END, respecting quoted strings, commas and embedded slashes. My 1,158 headers include all 1,025 logged files and 133 controls. I included guide, shutter, scan, suspect and transition cases, then sampled the sorted remainder with Python seed 782. The change log alone does not identify the authors' unchanged 133, so I cannot assert identical control membership. All logged scalar values agree with the live cards. Across my 1,158, the plate, object, date, time, duration, emulsion, filename and telescope agree. `TIMESYS` and `MULTIEXP` both read -999 throughout this sample.

- I confirmed SN2339, SN2893, SN3096, SN2771, SN2772 and T2231. The last retains `(424),(505)` and `13m48sm`. [SD2024](https://casdc.china-vo.org/archive/China-Astronomical-Plates/fits/BJ8303SD2024001.fits) retains `10.0,100.0m` with `GG13,UG2` and has no invented single midpoint. `BJ8104DA2923001` genuinely says DA2993. That upstream discrepancy must remain visible.
- All 15,696 input rows preserve the seven checked descriptive and recorded fields in the output. The shutter table, guide and Fig. 7 use the corrected identifiers. The comma shifts arose in the earlier extraction. The relevant primary cards already contain the corrected values. The last archive-repair recommendation in `REPORT.md` should direct this particular fix to the extraction workflow.
- On 34 of my additional controls, including [DA30](https://casdc.china-vo.org/archive/China-Astronomical-Plates/fits/BJ6504DA030001.fits), DA31, DA33, DA35 and DA39, `FILTER_O` and `FILTER` literally say `none` while the CSV is blank. Document that normalization or preserve the token. I do not extrapolate it to all blank filters. The historical loaders under `provenance_code/` and the delta receipt do not independently reproduce every live header fetch.

### Refraction, site history and comet astrometry

I recomputed the differential-refraction grid from the frozen shear measurements. I projected the local vertical onto the tangent plane, used the pressure-dependent quadrupole with the higher zenith-distance correction, and included the 13 parts per million floor, 1.4 times the fit error and 4 percent model term in quadrature. I used quarter-degree sampling, an altitude above eight degrees, at least 60 stars, minimum chi-square at most 9, allowed width below 180 degrees, excess below 9 for acceptance and at least 25 for rejection. The shear constrains sidereal phase with a site and approximate astrometric epoch. A civil date or exposure event needs other evidence.

| Group | Usable | Only BT | Only UT |
|---|---:|---:|---:|
| BJ 03 | 1,730 | 1,497 | 1 |
| BJ 04 | 1,710 | 1,587 | 25 |
| ZT | 4,898 | 40 | 4,088 |

I recover 13,899 measured and 10,254 usable overall. The exclusive counts leave ambiguous and rejected cases. The separate ZT deciding sample accepts UT on 4,114/4,486 (91.7 percent), missing the frozen 95 percent target. The 272 conflicts remain open.

The [NAOC history](https://www.bao.ac.cn/ncb/kp/202203/t20220331_6417253.html) separates Xinglong selection in 1965 from operation in 1968. I find `site_note` on all 216 dated pre-1968 BJ entries, including 44 timed and 32 usable for the sensitivity comparison. The [MPC observatory list](https://minorplanetcenter.net/iau/lists/ObsCodes.html) and the actual [MPC observations](https://data.minorplanetcenter.net/api/get-obs) support 324 for the three January 1965 62P records. A BJ prefix alone cannot assign a historical dome.

| Model on the same 32 | BT only / UT only | DA30 BT excess | DA31 | DA39 |
|---|---:|---:|---:|---:|
| Xinglong, relative pressure 0.91 | 15 / 10 | 2.17 | 0.39 | 16.08 |
| Shaho, 0.91 | 15 / 10 | 4.37 | 0.58 | 32.74 |
| Shaho, 1.00 | 15 / 10 | 1.45 | 0.45 | 12.38 |

The guide pair rejects UT in all three. DA39 crosses the rejection threshold in one scenario. The stable aggregate vote cannot supply missing meteorology.

I recovered all 35 relevant OBS80 lines from the MPC (three 62P, 11 C/1973 E1 and 21 1P) and queried [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/manual.html) at their fractional observation dates. Observer quantities 1 and 3, angular positions in degrees and rates divided by 60 into arcsec/min reproduce all 35 rows at stored precision. `CENTER='324@399'` returns Peking, Shaho, 116.3277 E, 40.1009917 N and 0.0396901 km. Qingdao uses `334@399`.

I projected the east/north O-C vector onto the angular rate and divided by speed squared. Full precision gives **+4.45073, -2.92718, +2.96176 min** on DA33, DA35 and DA39. The stated +4.45, -2.93, +2.96 are correct. A small precision issue remains. The full-precision median rounds to +2.96. The rounded CSV gives +4.45065, -2.91824, +2.96563 and hence the report's +2.97 median. Use one precision consistently. These errors are small against 30 minutes.

At Qingdao, speed above 0.8 arcsec/min, miss below 30 arcsec, exposure at least 4 minutes and direct coincidence within 0.6 min give **11 lines on 10 plates**, median +0.133024 min. Ha16 contributes twice. The 73f-004 and 73f-008 lines at about -10.002 and -24.502 min fail direct coincidence. This is a count of links, with repeated comets and a repeated plate.

### Gaia release check

I fetched [SD1460](https://casdc.china-vo.org/archive/China-Astronomical-Plates/out/BJ8203SD1460001.out) and looked up all eight receipt identifiers as integers in both `gaiadr2.gaia_source` and `gaiadr3.gaia_source` on [ESA Gaia TAP](https://gea.esac.esa.int/tap-server/tap/). At DR2 reference epoch 2015.5, list G, r and b agree with G, BP and RP to within 0.00005 mag. The two colour labels are reversed in this comparison. With DR3 (2016.0), median absolute differences for r against BP and b against RP are 0.02079 and 0.01029 mag, versus 0.82066 and 0.79021 for literal labels. Source 627840621431774080 changes from G 12.5335 to 12.7528. The revised wording correctly uses DR3 as a cross-check and DR2 as the astrometric reference.

## 3. R1 condition 2, physical instants and counting units

I independently parsed the recorded dates, clocks, sky metadata and durations, joined by unique filename, then applied the strict absolute start shift **greater than 0.5 min** with a decided clock, resolved event and one of the three eligible confidence levels. The table has 39 columns and 15,696 rows. There are 1,721 outside the timed-and-positioned universe.

| Disjoint membership in the timed-and-positioned sample | Rows |
|---|---:|
| Batch, UT midpoint stored in start field | 5,888 |
| Batch, unnamed non-UT clock | 4,845 |
| **Batch total** | **10,733** |
| Right as recorded, eligible UT starts | 2,123 |
| UT midpoint, duration unknown, after other exclusions | 40 |
| UT midpoint at exactly half a minute shift | 28 |
| Event open | 186 |
| Clock named | 152 |
| Only likely | 51 |
| Clock known, date open | 9 |
| Timed record of another plate | 21 |
| No clock decided | 632 |
| **Outside batch** | **3,242** |
| **Total** | **13,975** |

The 28 ties are one-minute exposures. The sum has zero deficit. This is a mutually exclusive allocation. `REPORT.md` also calls exactly 2,123 rows classified `right`. A literal `status == 'right'` filter returns **2,135**, including seven only likely, three named and two with open star-motion dates. The partition value is correct after these exclusions. State that predicate beside the count.

| Column or intersection | Nonempty or yes | Decomposition where relevant |
|---|---:|---|
| `recorded_instant_ut` | 13,322 | Clock-converted recorded event, including unresolved roles |
| `start_ut` | 13,107 | 13,094 normal + 13 replaced |
| `middle_ut` | 13,122 | Includes known middles without durations |
| Both physical columns | 13,080 | 13,067 normal + 13 replaced |
| `usable_start_ut` | 13,047 | Independent flag recomputation agrees |
| `usable_middle_ut` | 13,063 | Independent flag recomputation agrees |
| Both within batch | 10,716 | Remaining 17 are start-only |

### Event and date reconstruction

I converted UT, BT, the 12-hour variants and the sidereal clocks independently, using site longitude and inverting sidereal angle on the adopted observing night. I included calendar shifts, the exceptional May 1986 +4 h relative to the BT conversion, the June correction measured from SD2776 and SD2777 (mean 2,850.232 s after BT conversion), and the previous-day rule for SD2800. Among 13,322 decided clocks, the largest discrepancy in the converted instant was 0.5 s. On 13,067 normal pairs the largest deviation from half the parsed exposure was 1 s. The signed difference from raw date and time agrees within 0.05 min at tabulated precision. This is consistency under the stated model, independent of whether every assigned date is true.

The 13 replacements have blank converted original instants. I checked the separate replacement starts, durations and implied midpoints against eight donor assignments and five envelope entries. DA4138 needs the next local calendar day for the after-midnight DA2093 reading, consistent with the 29/30 October night and the scan. Use the replacement duration here. For instance, the recorded one minute on `BJ8104DA2923001` becomes 30 minutes from the envelope.

**A date exception needs a machine-readable explanation.** `BJ8603SD2800001` reads 1986-06-05 23:46:22. BT alone gives June 5 15:46:22 UT. The table gives June 4 15:46:22 UT and shift -1,920 min, consistent with the special rule and the asteroid result. Yet `date_moved_days` and `date_basis` are blank and `date_evidence` reads `unchecked_recorded`. The code subtracts a day through a separate shift and the schema recognizes the phrase `summer time crossed midnight`. Expose that -1 day and its basis once, without applying it twice. A consumer following `COLUMNS.md` cannot reproduce this date from the clock and calendar columns alone.

- **All 186 open events** preserve a recorded instant and labelled rivals. Both physical columns and the shift are empty, both usability flags negative. I checked the supplied alternatives against the converted epoch and half-duration to within one second, including incomplete intervals when duration is unknown.
- **All 41 UT midpoints with unknown duration** retain the midpoint, omit the start and shift, and avoid `right`. Forty occupy the corresponding exclusion. `ZT5911T1688001` belongs to the named-clock exclusion. The additional named BT midpoint `ZT5711T1321-1001` is outside the UT count.
- **N series.** On 1956-10-31 the last supported start is N600, the first supported middle N604. Treating N603 at 13:23:13 as the opening of a 20-minute exposure would end at 13:43:13. N604 opens at 13:39:13. N601 through N603 are now open. All seven resolved intervals N597 through N600 and N604 through N606 are disjoint. The direct evidence is 162 starts and 207 middles. N1091 shares a conflicting line with N1092 and is excluded.
- **T series.** There are 357 supported starts through T1126 on 1957-01-06. First direct middle T1132 is on 1957-04-02. There are 1,054 direct middles. T1293 on 1957-11-13 has start/middle alternatives 12:37/12:47 and 12:27/12:37 UT. The raw half-later count is 357 + 1 open = 358. The revised text resolves the double count.

I recover the following intersections. The five fields `clock_evidence`, `event_evidence`, `date_evidence`, `duration_status` and `identity_status` must travel with the two usability flags.

| Summary evidence | UT midpoint | Other clock | All |
|---|---:|---:|---:|
| Shown on the plate | 1,778 | 3,528 | 5,306 |
| Series and plate agree | 2,671 | 514 | 3,185 |
| Series alone | 1,439 | 803 | 2,242 |

Among the 5,306, **3,525 use series event evidence**. The first label often establishes the clock alone. There are 1,397 explicitly unchecked after-midnight dates. The envelope sample gives 2/54 assigned to the evening date, with considerable uncertainty. A yes flag means usable under the model. It does not certify the individual night.

## 4. R1 condition 3, MPC evidence and the failed field test

### Associations, time residuals and telescope years

I parsed all 80-column records and checked fractional days, sky coordinates, observatory, candidate time windows, field selection and orbit-field completeness. All 15,811 (filename, line) associations are distinct, with **8,721 distinct MPC lines**, up to six associations per line. Station totals by association are 15,771 at 330, 37 at 334 and three at 324. I used the supplied orbital coordinates and rates for the large sample. I did not independently integrate every orbit. The fresh Horizons checks above and below are separate.

I rebuilt the competing roles by line, resolving clock offsets and rejecting conflicts across candidate plates. At a 0.6-minute coincidence tolerance the number of plates at the recorded instant (A) and half an exposure later (B) is 487/18 on 09, 207/162 on 10 and 1,054/358 on 11. An isolated half-later mark can also be the trailing endpoint. The eight dual-end cases on 09 support a midpoint. I found evidence for every claimed role tested in the sealed output, including 2,286 ordinary published-position rows, eight both-end rows and 1,323 secondary-exposure series rows.

The Protocol 3 division was already suggested by the first 19 percent of the MPC file. The orbit comparison adds information. I rebuilt the A and B plate and association counts, numbers of usable A residuals and their medians for all 38 rows of `outputs/protocol3_by_year.csv` using the exposure cut, speed above 0.25 arcsec/min and miss below 30 arcsec. The table records 22 ordinary passes, one additional plate-only ratio pass, ten preceding start-regime years, two mixed years and three exceptions. It precludes a blanket yearly success claim.

| Telescope and year | Evidence bearing on the frozen 10:1 and five-error rule |
|---|---|
| 10 in 1956 and 11 in 1957 | Mixed transition years |
| 09 in 1980 | 35:1 by plate, 62:8 by link |
| 09 in 1983 | 42:7 by plate, 102:7 by link |
| 09 in 1985 | 10:2 by plate, zero qualifying orbit residuals |
| 10 in 1959 | 32:0 by plate, median -1.76 min, error 1.41 min, half exposure 5 min. The residual criterion fails. |

### Decisive exception to the numbered-OBJECT claim

[Protocol 3](bundle_p2_v2/protocol/PROTOCOL_3.md) requires the orbit of a numbered target at the recorded date to be inside the plate and a flag when it is more than one degree outside. [The implementation](bundle_p2_v2/code/build.py) at `numbered_object_check`, lines 259 to 288, selects numbers in parentheses, joins already selected MPC links, then minimizes `r['miss']` over matching numbers per plate. That quantity measures **the separation between a reported MPC observation and its orbital prediction**. The plate boundary never enters this statistic. A missing in-field candidate removes the very case the test was meant to detect.

I reproduce 5,948 filenames with a parenthesized number. This syntax can also select strings such as `Coma Galaxies ClusTir(1)` on `BJ8004DA2194001`. There are 10,681 distinct (file, number) pairs. Only 6,912 pairs have matches in 6,940 links on 4,068 plates. Of the 4,068, 953 have some numbers untested. Another 1,880 plates have no test at all. The maximum linked O-C is about 0.769 degrees. I also checked the linked predictions against the selection's approximate square field and found no excess there. Thus the reported 4,068/4,068 and zero outside reproduce as a selected residual statistic. They cannot establish the promised field check.

**A real omitted case.** I fetched [ZT5711T1930001](https://casdc.china-vo.org/archive/China-Astronomical-Plates/fits/ZT5711T1930001.fits) and [ZT5911T1930001](https://casdc.china-vo.org/archive/China-Astronomical-Plates/fits/ZT5911T1930001.fits). Both primary headers give T1930, `(598)Octavia / (171)Ophelia`, 1959-12-21, 13:34:14 and `20mm`. Their fields are different. The [first list](https://casdc.china-vo.org/archive/China-Astronomical-Plates/out/ZT5711T1930001.out) and [second list](https://casdc.china-vo.org/archive/China-Astronomical-Plates/out/ZT5911T1930001.out) match the respective frozen digests, with 274 and 21,416 sources.

For independent replication use [Horizons](https://ssd.jpl.nasa.gov/api/horizons.api) observer ephemerides for numbered asteroids 171 and 598, `CENTER='330@399'`, UT JD 2436924.0654398, quantities 1 and 3, degrees and extra precision. I obtained (RA, Dec) in degrees of (98.043221989, 22.759990867) for Ophelia, JPL#159, and (96.850960664, 23.569777624) for Octavia, JPL#76.

| File | Header field centre, degrees | Separation to 171 | Separation to 598 | Linked names |
|---|---|---:|---:|---:|
| `ZT5711T1930001` | 160.608, -6.490 | 67.76427 deg | 69.05355 deg | 0 |
| `ZT5911T1930001` | 97.057, +22.807 | 0.91048 deg | 0.78594 deg | 2 |

On the first FK5/J2000 TAN-SIP header, bound each term of the cubic SIP polynomial by absolute coefficient times the powers of 5,761 and 8,301 pixels. The two distortions are bounded by 20.51 and 19.68 pixels. Multiplying the resulting extended corner radius by the CD matrix spectral norm bounds the whole field within **3.894 degrees** of its centre. Both targets are over 63 degrees beyond even this bound. Checking eight hours earlier and ten minutes later leaves the discrepancy intact. Inverting the second WCS gives approximate FITS pixels (5597, 5933) and (7758, 8751), well inside 11,520 by 16,600. Frame differences at this precision cannot alter the decision.

For the first 8,640 bytes the SHA-256 values in table order are `01ecab06bb1a163d2ab84995ae13bc48f00e54bfb53becc5b6acbfaa676e4ff2` and `fbe2d44cc1bd317c404b2b8f4486cdb457d7262f1ae5b94aa031559cc67b4297`.

The first row already withholds time as impossible. That protects users from one error. Its `identity_status` remains `normal` and it is absent from the 24 suspect records. It warrants a date, target or field warning under Protocol 3. These data do not establish which card or scan is wrong, a swap, a new date, or a 25th proven transfer. Preserve that distinction.

### Independent geometry and the size of the timing effect

I repeated the primary pairing in integer seconds. For time-ordered neighbours on 09, within 40 minutes, each projected field component below one degree and exposure difference at least nine minutes, the strict 60-second comparison gives **938 shared middles, 3 shared starts and 52 neither**. For 658 consecutive different-field SN pairs within 100 minutes, separation above three degrees, the corresponding single-camera overlap counts with a one-minute allowance are **361 as starts and 16 as middles**. Restricting to 73 pairs without an accepted published reading on either plate gives 27 and 2. These checks favour the midpoint convention. The remaining 16 caution against extending it without exception.

After removing lines already explained at centre or endpoints, I find 4,243 distinct MPC lines on 1,554 plates consistent with the proposed secondary schedule under the midpoint model, versus one on one under the start model. The retrospective offsets are E/2 + 25 min for E at most 45 min and E/2 - 5 min otherwise. This schedule alone cannot prove a second physical mark on every plate.

| Half-exposure displacement | N | Median arcsec | 90th percentile arcsec |
|---|---:|---:|---:|
| Each qualifying association | 13,724 | 8.73026 | 17.97486 |
| Median per distinct MPC line, equal line weights | 7,572 | 10.52854 | 14.98938 |

These are projected movements over a time error. The second weighting removes repeated candidate links per line. Neither sample contains that many independent orbits.

## 5. R1 condition 3, independent image and photometry checks

### Shutter profiles

I remeasured the 12 supplied strip sets with an exposure box smoothed by the profile width and checked the contrasts against the shutter CSV to its rounding precision. SN3474 is development material. The five 09 test offsets are 0, -1, +6, +1 and 0 min, with midpoint gains about 87, 78, 56, 76 and 40. On SN0595, SN1034 and SN3096 the short second mark gains 49.69, 44.36 and 20.85. The long-plate gains are negative. Telescope 11 changes from a summed -32.9 before the transition to +16.7 after it, three scans in each group.

Two failures matter. SN2339 misses the five-minute limit. T2249 has a side score of 24.06 against 17.84 on track. Ten of eleven tests beat every side path. The earlier strip polarity error on SN2893 and SN2339 was corrected with stellar matching after inspection. I retain that chronology and the distinction between local profile contrast and calibrated discovery significance. The strip check is conditional on the supplied extraction.

### Moving-object dating

Both cold runs repeated the 33 searches. I separately recomputed the comparison counts from the frozen search inputs using five-node track interpolation, nearest detections, field source density, photometric and trail terms and the match thresholds. I counted once per body per scan, then deduplicated bodies across scans. I kept common-epoch and windowed comparisons separate. The 23 ordinary BJ scans exclude the six ZT controls and four A6 identity tests.

| BJ comparison | Scans considered | Body-scan matches | Distinct bodies | Scans with a match |
|---|---:|---:|---:|---:|
| Recorded UT start plus half duration, exact or +/-15 min | 23 | 0 | 0 | 0 |
| Proposed comparison epoch, +/-15 min | 23 | 66 | 45 | 18 |
| Proposed comparison epoch, exact | 23 | 65 | 44 | 18 |
| Without all four scans of June 2/3 1986, +/-15 min | 19 | 49 | 42 | 14 |
| Without that entire night, exact | 19 | 48 | 41 | 14 |
| Reporting scans only, +/-15 min | 15 | 59 | 38 | 13 |

The recorded comparator also gives zero after removing the fitted night. Rachele (674) appears eight times. A match at a comparison epoch and a successful blind date are different outcomes. Of 15 reported BJ dates, 13 are within 20 min of the pretest target, 11 after removing both calibrators. All six ZT controls recover the recorded midpoint. The date-selected plates, filename draws and same-night exposures have different dependencies. The 14 scans with exact matches should not be read as 14 independent trials. DA1885 is a one-body false date 312 days off. These data do not establish a zero false-positive rate.

- DA3718 had a pretest target of 1983-05-13 17:38:12 UT. The scan found May 14 17:40:41, **+1,442.5 min**. The final table adopts May 14 17:38:12, +2.5 min to the measured peak. The prospective miss remains a miss.
- A6 used a star-year prior. SD1454, DA2093 and DA4138 have `recorded_time_in_search_window = no` and blank comparison counts. SD1455 is in range. DA4138 recovers four bodies on 1979-10-29 at 16:44:41 UT, +0.7 min from the donor prediction. It supplies no searched null at the 1985 recorded epoch.
- SD2776 and SD2777 calibrate the June correction. SD2783 and SD2784 provide same-night checks. An offset near +47.5 min relative to BT still leaves about 12.5 min unexplained by a full hour.

### Official example, independently extracted

I fetched the [NADC guide](https://nadc.china-vo.org/article/20251208154507) and its [B light curve](https://casdc.china-vo.org/archive/CAP-PhotometricCatalogs/vars/100010654245248128.fits), 8,640 bytes, SHA-256 `1903541d83b6b09e9243ffd476f0cabd2e0204b4ac34f879d320471b9f16877d`. I decoded the eight 98-byte binary rows from byte 5,760, preserving the NUL-padded text and big-endian magnitudes and errors. Row order, names, band, dates, readings, exposures and photometry agree with `receipts/guide_example_100010654245248128.csv`. The document generator reads the receipt and joins the correction table. The live FITS decoding is an upstream step.

| Guide rows | Reconstructed UT opening | Shifts in minutes |
|---|---|---|
| SN0014 / SN0013 | 1964-10-09 16:06:00 | -15 / -30 |
| DA30 | 1965-01-04 14:15:00 | -480 |
| DA31 | 1965-01-06 11:47:00 | -480 |
| SN2772 / SN2771 | 1981-10-23 14:49:48 | -15 / -30 |
| SN2834 / SN2833 | 1981-11-27 11:19:55 | -20 / **-35.5** |

All eight enter the batch. The three pairs open together despite different recorded midpoints. SN2833 lasts 71 minutes. Phase work should use the midpoint. This example establishes exposure to the error without determining a change in variability classification.

### RR Lyrae phase test

Across 350 stars on 3,969 plates I find 14,879 compared records, 13,458 literal agreements and 1,421 after mapping the missing sentinel to blank. I independently folded the supplied photometry in double precision with heliocentric correction, the Gaia DR3 periods and Fourier shapes, a four-degree-of-freedom Student likelihood, 240 phases, seven amplitudes, 41 mean levels and the wrapped timing uncertainty including the 0.03-day term and 10 percent uniform component. I recovered all 578 mean-subtracted log likelihoods to 0.005 on the two 289-point grids.

| Sample | Stars / points / plates | Grid maximum, min | Local moment and width, min | Gain over rival |
|---|---|---:|---:|---:|
| Beijing | 206 / 6,645 / 1,514 | -500 | -499.499 +/- 9.767 | 204.985 over UT |
| Purple Mountain | 97 / 1,267 / 997 | +25 | +27.555 +/- 23.602 | 48.683 over BT |

The scan runs from -720 to +720 min in five-minute steps. The moments use only the region within 120 min of the peak. Beijing gains just 1.996 over -480 min and shows a secondary +265 min feature at 54.6 above the mean against 125.5 for the main peak. Purple Mountain misses both its 20-minute and 50-log-unit targets. The two exchanged-brightness controls also miss their one-fifth thresholds (29.4 against 125.5 and 17.7 against 34.1). On 665 measurements of the 29 shared stars, the corrected model gains 169.042 in aggregate and improves 26/29, including 22/24 with absolute contrast above two. These are model comparisons. The local widths and permutation results do not give a global false-alarm probability.

### Other faults, chronology and the prediction ledger

I count 24 suspects, with six copied, eight motion-selected and ten colour-selected records. The corresponding replacement counts are five, four and four. Only 21 suspects enter the timed partition. SD1458 lacks the proposed SD1858 counterpart and its donor remains speculative. The SD1642/SD1643 pair is an explicit exception to the standard selection. DA2093 and DA4138 improve with exchanged metadata, while their own-header excesses of 15.3 and 14.9 miss rejection at 25. Thirteen unexplained stellar-epoch outliers remain distinct from established corrections.

Of 1,880 classified colour measurements, 52 are full-plate outliers, 50 pass all four quadrants and 13 overlap the suspect list. The remaining 37 split into 22 in two runs and 15 singles. January 21/22 1983 has 12 with k about 0.579 to 0.664 and quadrant maximum 0.683, with 14 controls on both sides. September 11/12 1980 has ten with k about 0.652 to 0.729 and maximum 0.747, with **four preceding controls only**. The observation establishes an anomalous effective response. Filter loading, emulsion, processing and calibration remain confounded.

SD2776, SD2777 and SD2784 now carry the later, visible-archive label. The ledger contains 53 general blind labels, 54 midnight and 89 later readings. Of 37 comparable general readings, 25 match the literal number, three remove one hour, five remove eight hours and four differ otherwise. Relabelling cannot restore blinding retrospectively. `VERDICT.json.root_cause` now distinguishes observed clock and event patterns from a proposed transcription history. Absent data-entry logs and the unavailable 09 and 10 envelopes limit that inference.

I reconciled `code/predictions.py` and the printed 72 rows. **42 held, 18 missed and 12 untested**. The Design column separates 56 prospective, 15 mixed or post-hoc and one question. Hashes establish continuity with the predecessor. They cannot independently date a local protocol or make shared tests statistically independent.

| Entry | Referee check |
|---|---|
| 1.2 | Six of 90 conflicts meet the two-year and error cuts, four favour the date and two the filename. The frozen text mentions 92. The claim of at least 20 real errors remains untested. |
| 1.3 | Three of seven readable comparisons below 0.3 yr repeat the recorded date, five of ten over all errors. The code uses scaled error. The readable subset here is unchanged under the raw cut. Miss retained. |
| 2.D4 | Removing development plates gives Shanghai V 163/165 UT, S 27/27 LST, telescope 02 40/44 LST and G 118/118 BT. |
| 3 | Year exceptions are now visible. The numbered-target test remains incomplete for the reasons above. |
| A9.6b | Short 4/11 fails. Long 0/0 is untested. The one composite ledger entry counts as missed. |
| A10 | SN3474 excluded as development. The +6 min and side-path failures remain visible. |

### Visual review of all seven SVGs

I rendered each SVG with resvg and inspected all seven images, including legends, ranges and annotations. I compared the plotted quantities to the tables and independent calculations.

| Figure | Visual result |
|---|---|
| 1 | Site totals 8,000, 3,915, 1,196, 740 and 124 sum to 13,975. Unknown-duration middles and unresolved events are distinguished. |
| 2 | The title describes refraction shifts. Hollow symbols identify inconclusive N estimates and the biased early T result. The axis gives half-exposure units. |
| 3 | The opposing -8 h and zero peaks are visible. The single-interval samples are 2,097 and 3,236, with different vertical scales stated. |
| 4 | N540 through N670, at least ten minutes, the displayed fractional cut and deduplication are specified. The N601 through N603 bracket separates N600 and N604. |
| 5 | The complete -720 to +720 scan retains the +265 feature. Peak and local moment labels are distinct for both series. |
| 6 | The legend identifies an effective colour mismatch. The note covers controls outside the plotted hours and the September one-sided comparison. |
| 7 | SN2339, SN2893 and SN3096 are restored. SN3474 is identified as development, and SN2339 and T2249 exceptions appear. The caption describes trimming at each step and the T848 exception. |

I find the requested R1 visual corrections present in all seven.

## 6. Verifier findings within the R1 contract

I inspected `code/schema.py`, `checks.py` and `second_count.py` against the actual rows, the two runs and the independent computations. I confined the review to the R1 scientific invariants.

**What passes.** `schema.together` examines each of the 15,811 associations. The earlier collapse to one row per MPC line is repaired for this validation. It retains associations by plate. `check_outputs` checks the output key set, open/unknown physical exclusions, normal clock and duration consistency, signed shifts, October 31 sequence, basic MPC support, total balance and five coverage totals. Each run rejected all six new damage cases, namely a fabricated T1293 start, SN261 marked right, displaced SN0014 start, restored four-minute N603 overlap, an unbalanced verdict and a discrepant guide FITS digest. The sound copy passed again.

The runs also repeated 164 shear fits, 53 complete star-year fits, 100 colour fits and 33 asteroid searches. Of the planted Beijing shifts 24/439 still passed. Exchanges were recovered on 155/161 neighbour pairs, and the altered shutter convention was recognized on 6/6 telescope 09 profiles. These measure sensitivity under the stated tests.

**Limits of the checks.** The schema accepts a centre or either endpoint for a midpoint claim, including a claim of both ends. For a start it accepts either the UT or the BT offset without binding it to the selected clock. It does not independently reconstruct every conflict veto or secondary role. The independent stricter check of the actual rows passed. The June shift check allows 45 to 50 min. The overlap check rejects more than one minute. The partition guard compares sums and five individual coverage fields, without independently deriving every exclusive bin or the joint population. The actual row counts and intervals were checked separately above. A successful regeneration by the same classifier cannot by itself decide the upstream identity or field question.

### What the second count corroborates

| Selection | Main | Second | Direct comparison |
|---|---|---|---|
| BJ unlabelled BT / UT only | 3,084 / 24 | 3,084 / 24 | Identical keys |
| ZT unlabelled BT / UT only | 40 / 4,085 | 40 / 4,086 | Three UT keys differ |
| N half-later / at reading | 162 / 207 | 162 / 207 | Identical keys |
| T half-later / at reading | 358 / 1,054 | 358 / 1,053 | `ZT5811T1373002` omitted |
| 09 secondary by midpoint / start model | 1,554 / 1 | 1,553 / 1 | `ZT6409SN13002` omitted |
| 09 paired midpoint / start | 938 / 3 | 945 / 3 | 25 differing midpoint pairs, identical start pairs |

The unlabelled comparison excludes two BJ and three ZT UT votes relative to the headline. The ZT UT symmetric difference is `ZT5710N827001`, `ZT7209SN1002001` and `ZT8009SN2648001`. The clock test reports actual keys and caps each difference set at five. The other tests allow differences in counts of up to two, three and ten respectively. The `001` suffix filter loses the two `002` files above.

For pairs, the primary rule uses time adjacency, field cuts, a nine-minute duration difference and strict sub-minute agreement. The second uses consecutive SN numbers, a ten-minute difference, no equivalent field test and inclusive one-minute agreement. Both use integer seconds. The net excess of seven hides a symmetric difference of 25. For reproducibility, each item below gives the first serial of a pair with its successor. Unless specified, the series is SN and both files end in `001`.

- **Main only, nine**. SN13 and SN19 (first member ends in `002`), SN2721, SN2725, SN2729, RS03, RS07, RS09 and SN3393.
- **Second only, sixteen**. SN259, SN307, SN1227, SN1285, SN1533, SN1901, SN2617, SN2637, SN2749, SN2787, SN2897, SN2929, SN3039, SN3041, SN3125 and SN3127.

This is strong corroboration of the dominant result. Reserve the claim of matched definitions and printed discordant keys for the clock comparison unless the other denominators and key checks are aligned.

## 7. R1 condition 4, live Gate V0 and attribution

**Zero competing public reports found in the scope searched on 28 December 2026 UTC.** I looked for an earlier diagnosis of these Chinese series, specifically the mixed clocks, exposure events in `START_O` or reversed list colours. Other archives with analogous errors and earlier methods for dating plates have priority for those separate contributions.

I refetched all 22 page receipts. Thirteen returned the same digest, including the guide FITS, the printed archive paper and the eight linked entries. Nine dynamic pages or API responses differed. I checked the current content. The [SkyDex hunt text](https://skydex.org/hunts.txt?id=misdated-historical-images) returned 6,461 bytes twice, SHA-256 `89cc5e4256918512d1f34c72107d49d413fb5f1c7737a62b15dbbb78ed0aa02d`. This is the exact hash in `receipts/pages.csv` for 21:32:53 UTC. The explicit submissions list has **ten**, while `GATE_V0_REPORT.md` and the verifier enumerate eight. I also reviewed the missing [POSS-I blue audit](https://skydex.org/poss1-blue-plate-timestamp-audit.md) and [Heidelberg HDAP audit](https://skydex.org/hdap-heidelberg-catalogue-timing-audit.md). Neither concerns this release. The coverage error is present in the pinned response itself.

I checked [the site index](https://skydex.org/llms.txt), open pull requests and the newest 200 of all states. Because the recursive tree response was truncated, I streamed the archive at [SkyDex commit 4545b355](https://github.com/macrogrants/skydex/tree/4545b3553f87f13e8b9671045ab575e555512404), scanning 5,824 Markdown files and 10,253 CSVs under `findings/code/` for DOI, archive, field and plate identifiers. I found no competing result. [Bloom's repository](https://github.com/profjsb/blinddate) and [paper source](https://github.com/profjsb/blinddate/blob/main/paper/blinddate.tex) establish method overlap and different target series, principally Harvard and DSS. I make no exhaustive plate-ID claim across unrelated archives.

I repeated the 26 structured search strings across Zenodo, DataCite, Crossref, arXiv and GitHub repositories with bounded result pages. I reviewed 41, 13, 30, 2 and 11 returned entries respectively, 97 before deduplication. One Zenodo query returned ten here against five recorded. Both quoted DOI lookups worked. I checked the data archives in [Zenodo 23262731](https://zenodo.org/records/23262731) and the metadata of [21403901](https://zenodo.org/records/21403901). I supplemented the API work with targeted Chinese and English web searches and release-page checks. Those searches are an independent refresh, without claiming an exact replay of each of the 14 ranked web results.

The [release notice](https://nadc.china-vo.org/article/20240319110129), [guide](https://nadc.china-vo.org/article/20251208154507), [Shang et al.](https://arxiv.org/abs/2403.09094), [Ma et al.](https://arxiv.org/abs/2507.10270), [Yu et al.](https://arxiv.org/abs/2510.08643) and [Xu et al. on astrometric registration](https://arxiv.org/abs/2604.04714) did not disclose the same diagnosis in the material examined. The revised credits include Ma et al. for the single-exposure photometry, the observers, SHAO, Sheshan, NADC, the earlier dating work of Barron and Bloom, MPC observations, JPL ephemerides, Gaia/DPAC, VizieR and MAST. These acknowledgements imply no endorsement. A provisional negative screen cannot exclude an unindexed report or private knowledge.

## 8. Required corrections and disposition

1. **Reconcile SD2899 by evidence.** Keep literal keys and the failed short-key fetch, add the demonstrated alias and its source comparison, and label both join units in the receipt, verdict and prose. Count the affected photometric exposure once.
2. **Finish or explicitly delimit the numbered-target test.** Separate genuine target numbers from field annotations. Evaluate the targets at the recorded date against the actual field without requiring a preselected in-field MPC observation. Record outcomes by file and number, including untested cases, partial plates and the T1930 discrepancy. Keep missing evidence open. If retaining only the current residual statistic, describe its actual selection and mark the full protocol test incomplete.
3. **Make the existing results unambiguous.** Expose the SD2800 date rule, qualify the `right` predicate and filter normalization, use consistent residual precision and correct the ten-entry priority record. Align or explicitly label the subsidiary second-count selections. Bind role checks to the stated evidence and report actual discordances where exact agreement is claimed.
4. Preserve both pinned versions. A corrected successor needs its own external pins and verification of the affected measurements, regenerated products, priority screen and drained runs.

The timing evidence survives the adversarial review. The verified alias and the missed field discrepancy are reproducible reasons to return this revision for correction.

VERDICT: ASTRA_NEEDS_FIX
