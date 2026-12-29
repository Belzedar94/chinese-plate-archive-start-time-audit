S . E2 . [INFRA]

# ASTRA_R4 final P2 referee report on the Chinese astronomical plates

29 December 2026 UTC | SkyDex [misdated-historical-images](https://skydex.org/hunts/misdated-historical-images) | [Revision 4](bundle_p2_v4/README.md)

**Decision.** I certify the bounded timing result at P2. The public `START_O` field mixes time systems and exposure events. A reader who treats it uniformly as the UT opening will predict the wrong sky positions and phases in identifiable series. The correction changes 10,733 inferred opening times by more than half a minute under the stated selection. Of these, 5,427 carry one of the two series confidence labels. Even the other rows can inherit an event convention. Users should carry the evidence and date flags into any new reduction.

The sharpest test is moving-object recovery at a specified time. After removing the entire night used to fit a clock adjustment, I recovered 48 object-scan matches of 41 bodies on 14 of 19 Beijing scans at the proposed exact times, versus zero at the competing times. At Purple Mountain the geometry of the two tubes favours a common shutter opening inferred from different stored midpoints, 938 pairs to 3. The downstream light curves also improve. These are observable consequences of changing a shared time reference.

I applied [Scale v1.0](../../../../DISCOVERY_CLASSIFICATION_SCALE.md), the [pre-release playbook](../../../../PLAYBOOK_PRE_RELEASE_FORENSICS.md) and the finite conditions in [R3 sections 3 and 10](ASTRA_R3_CHINESE_PLATES_AUDIT.md#10-grade-and-disposition). I reviewed all six root documents including the verdict, the entry point, the 21 analysis and verification modules, the provenance guide and acquisition workflow across 50 scripts, the protocols, receipts, data and regenerated outputs. I separated independent calculations, live source checks and repetition of the authors' programs.

| R3 condition | Referee finding |
| --- | --- |
| 1. Preserve custody and restore the target census | Closed. All three predecessors are intact. The exact 218 omitted links return. All 6,912 linked keys survive classification. |
| 2. Bound the identity claim | Closed by explicit delimitation. Partial and wholly unlinked targets are visible. T1930 remains quarantined. I found an additional suspect individual label on SN1577 and SN1578, documented below. |
| 3. Reconcile SD2899, summaries, priority and replays | Closed for this seal. Both join units and every current census total agree. All five regressions ran twice. The live search found zero competing reports in scope. |

The decision covers the [image release, DOI 10.12149/100742](https://nadc.china-vo.org/res/r100742/) and the demonstrated propagation to the [photometric release, DOI 10.12149/103032](https://nadc.china-vo.org/res/r103032/). It gives no blanket assurance of plate identity, day assignment or individual timing accuracy. The [sealed verdict](bundle_p2_v4/VERDICT.json) still has `revision = 4`, `published = false` and `certified = false`. This report is the separate referee decision.

## 1. External custody and hygiene

I checked the externally supplied SHA-256 values before running package code. I enumerated the actual relative paths, hashed the payload bytes and reconstructed each sorted manifest with two spaces and LF. The complete bytes agreed with the respective pinned manifest. The last read also agreed with the initial inventory down to file and directory identifiers, sizes, modification times, attributes and content hashes.

| Original | Files including manifest | Bytes | SHA-256 of SHA256SUMS.txt |
| --- | ---: | ---: | --- |
| `bundle_p2` | 372 | 67,836,518 | `40fc040e0428ba5ce0f02faa35b6067bae8afd6b959eceae28d8ab3acced7868` |
| `bundle_p2_v2` | 376 | 69,736,361 | `07e6f707e19235e1ec93ba891c61317f122dfd9d4e5b862e11c77bc67b65afa1` |
| `bundle_p2_v3` | 378 | 69,774,114 | `85e68718b825455ef07058f62a4f5fbafd54ef9e282cca52af3a9dc7c6a42139` |
| `bundle_p2_v4` | 378 | 69,795,464 | `8bb9cee7c813e58bbe5fe62a987b19eef6250cd5a9926bbda6918a96d0d69c30` |

- The [entry point](bundle_p2_v4/verify_offline.py) independently hashes to `87be1b0c87596eb5a6e043aedebe3ef5dc2defd40862cc5303d6884b2b4734ff`. There are 377 payloads plus the manifest, 66.562 MiB total. Across the four originals I found no caches, unexpected paths, case collisions, reparse points, multiply linked files or extra data streams.
- All 170 non-NPZ files decode as UTF-8. I found zero U+2013 or U+2014 characters, also checking decoded JSON strings. All five JSON files (5/5) pass strict RFC 8259 parsing with duplicate keys and nonfinite numbers rejected and a finite UTF-8 round trip. They are the verdict, `outputs/numbers.json`, `protocol/dev_list.json` and draws 9 and 10. There are 208 binary NPZ files.
- I directly compared the protocol directories. All versions match v1 on 49/49 files. All 27 digest entries in 18 sidecars verify. These establish internal consistency. They cannot independently date a protocol freeze. The approved SVGs agree byte for byte with v2 and v3 on 7/7 files. All 11 output CSVs agree with v3, including [plates_checked.csv](bundle_p2_v4/outputs/plates_checked.csv), SHA-256 `540aa604ae5311a57882efbeece3a275c9a0e403a4fcfd4e865b9910b6af07f7`.
- All 221 data and 51 provenance files agree with v2 and v3. Relative to v3, 14 payloads changed. These comprise four analysis, rendering and check modules, six root documents, the numbers JSON and three receipts. No frozen observation or timing row changed.

## 2. Two sequential, drained Windows replays

On 64-bit Windows with CPython 3.12.0, NumPy 2.3.5 and SciPy 1.18.0, I gave each run a new verified copy, an empty private temporary directory and a fresh unnamed outer Win32 Job Object. All scratch files were under `D:/tmp_astra_cn_plates_r4/`. Cold here means clean processes and workspaces. I did not flush the operating system file cache.

```powershell
$env:OPENBLAS_NUM_THREADS = '1'
python -I -B verify_offline.py --pin 8bb9cee7c813e58bbe5fe62a987b19eef6250cd5a9926bbda6918a96d0d69c30
```

I used `CreateProcess` with `CREATE_SUSPENDED`, assigned the root to the job, checked one active and one total process, then resumed the primary thread. I polled `JobObjectBasicAccountingInformation` at 25 ms intervals until `ActiveProcesses == 0`. Only then did I read `PeakJobMemoryUsed` from `JobObjectExtendedLimitInformation` and the exit code. The second launch followed the first drain. Both jobs accounted for three processes with three simultaneously active at peak. The acceptance ceiling was 419,430,400 bytes (400.0 MiB).

| Cold run | PID | Resume to drain UTC | Wall s | Polls | Final active | Peak bytes | Peak MiB | rc | stderr | Suite |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 1 | 31068 | 01:25:18.141 to 01:35:25.205 | 607.062 | 23,790 | 0 | 358,522,880 | 341.914 | 0 | 0 B | 176/176 PASS |
| 2 | 24060 | 01:35:28.169 to 01:45:24.606 | 596.435 | 23,398 | 0 | 359,440,384 | 342.789 | 0 | 0 B | 176/176 PASS |

Each stdout log contains one separate manifest pass and 176 suite passes, ending in `RESULT: PASS`. The private checks repeated 164 stellar shear fits, 100 whole-plate and quarter colour fits, 53 complete star-motion epoch lists, consistency on truncated lists and 33 asteroid searches. The damaged-copy tests, planted controls, semantic checks, product comparisons and protocol checks also ran. Both private temporary directories were empty after drain.

Each stdout was 18,825 bytes. The only differences were elapsed seconds in six progress headers and the suite duration (603 versus 592 seconds). Raw SHA-256 values were `082ae269dc3d622a7374814b68e6e16283578a742d7f9217e037d5dac722db16` and `4d620e388bf49e5d4c5bec949315387cc459a26a042b03b4101ff7380b636322`. Replacing only elapsed-second fields with `T s` gives `2324be2bdc1dac346cfdb16fc9ae4f6e287a96a6d26b2c4bbe310e7d7d123d15` for both.

**Sealed == Cold 1 == Cold 2 on 378/378 paths.** I also tested actual regeneration outside the measured jobs. For each cold copy I staged only 352 frozen inputs in another tree, initially withholding all outputs, figures, root documents and the manifest. `build.main`, `figure.main` and `make_docs.make` produced 11 CSVs, the numbers JSON, seven SVGs, five Markdown files and the verdict JSON. I computed the manifest in memory and required equality with the external pin and the original manifest before including it in each scratch comparison. The sealed tree, reference copy, both cold copies and both reconstructions agreed by path and direct byte comparison. The 352 inputs are preserved evidence. Regeneration starts there, without reacquiring all scans or integrating every orbit again.


## 3. Reconstructing the lost links

I started from [plates.csv](bundle_p2_v4/data/plates.csv) and [published_positions.csv](bundle_p2_v4/data/published_positions.csv) without importing the bundle. All 15,696 `OBJECT` strings survive into the output. The 10,683 occurrences of `\(([0-9]+)\)` yield 10,681 distinct (filename, integer) keys. I isolated 11 `Purple(1)` records, one `track SN16503(001)` and 94 bare non-ZT numbers (77 BJ, 15 QD, 2 YN) as unresolved. The remaining ZT records and five explicit QD plates with six keys give the target class. The remaining BJ and SH strings are identifiable field, cluster, variable, nebula or sequence annotations. Here `confirmed_minor_planet_target` describes a named target. Actual exposure of that body requires separate evidence.

I decoded the permanent number from MPC columns 1 through 5, using the base-62 leading character and four decimal digits for this release. I required orbit coordinates and both join keys. There are 15,811 candidate rows, 8,721 distinct 80-character lines and 14,757 rows with orbit solutions. Reading angles directly from the lines, I computed O-C as the norm of wrapped RA difference times cosine of observed declination and the declination difference. I took the smallest miss per key before finding the maximum. Only after these steps did I compare my sets and summaries to [build.py](bundle_p2_v4/code/build.py) lines 272 to 372, `classify_numbered_object_tokens` and `numbered_object_check`. Every key and summary field agreed.

| Class | Plates | Pairs | Linked plates | Linked pairs | Full | Partial | No links | Unlinked pairs on partial + on wholly unlinked |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `raw_parenthesized_tokens` | 5,948 | 10,681 | 4,068 | 6,912 | 3,115 | 953 | 1,880 | 3,769 = 1,379 + 2,390 |
| `confirmed_minor_planet_target` | 5,675 | 10,408 | 4,068 | 6,912 | 3,115 | 953 | 1,607 | 3,496 = 1,379 + 2,117 |
| `non_asteroid_field_annotation` | 167 | 167 | 0 | 0 | 0 | 0 | 167 | 167 = 0 + 167 |
| `ambiguous_parenthesized_token` | 106 | 106 | 0 | 0 | 0 | 0 | 106 | 106 = 0 + 106 |

The last three sets partition the first, even at file level here. The raw and confirmed intersections with the orbital links are identical. Each gives **6,940 associations**, representing just 3,762 distinct MPC lines. A linked plate can have untested targets. Of the 6,912 pair minima, 106 are at least 30 arcsec. The timing analysis imposes its own quality and speed cuts.

**Exact recovery of R3's discrepancy.** Applying the predecessor's left-separator test and `Degree` exclusion to the same data reproduces 5,753 plates, 10,183 pairs, 4,027 linked plates, 6,694 linked pairs and 6,722 associations. Revision 4 adds 319 named pairs and moves 94 previously accepted but unlinked keys to ambiguous. It restores all 218 lost links on 104 files, adding 41 linked files. Those links represent 117 distinct lines. Their median minimum miss is 2.115 arcsec, with 214 below 30 arcsec. Zero of the 218 were lost again.

For replication, sort by filename and then numeric designation, encode `filename,number` as ASCII with one LF per pair and no header. SHA-256 for the restored keys is `974e5019b37dd2c6980758c107afe67cf7427a1f36bd6d7302791c77d04739e9`, identical to R3. For all 6,912 linked keys it is `f8b89ca84c191cc0a110112a0859a3b48eb11207c8d9b807647c58a1a5a33453`.

**The maximum really is tied.** The same station 330 line for (489) Comacina at 1961 Jan 25.39244 gives 0.7690240342 deg on both T2338 and T2339. Sorting the keys before `max` selects `ZT6111T2338001:(489)` at **0.769024 deg**. This large miss fails the timing cut. It is an orbit-to-observation residual, distinct from the 0.24749 deg separation of the predicted body from the T2338 field centre at the header time.

Both randomized fresh builds selected the same example. Since `-I` ignores `PYTHONHASHSEED`, I also ran the actual census separately with `python -s -P -B` at seeds 0, 1, 2, 7, 17 and 12345. Both raw tie orders occurred. All six returned the identical example and the same SHA-256 of sorted, compact JSON for the complete check, `3910bf6807c8fea90b4e327043d8d7071b68acfc07b71bca86ef3676f71aefec`.

## 4. Positive controls, negative control and independent field tests

I compared 14 live [NADC FITS headers](https://casdc.china-vo.org/archive/China-Astronomical-Plates/fits/) with their frozen date, reading, duration and object. All agreed. For 433, 111, 167, 201, 1097, 269, 1397, 1425, 171, 598, 489 and 62P I found all 91 distinct corresponding frozen lines in live [MPC OBS80 responses](https://docs.minorplanetcenter.net/mpc-ops-docs/apis/get-obs/). This checks line provenance. The association of a line with a particular scan remains an inference.

For the field tests I requested [JPL Horizons](https://ssd-api.jpl.nasa.gov/doc/horizons.html) observer ephemerides at `330@399`, UT JD, quantities 1 and 3, degrees and extra precision. I compared astrometric directions at the header readings with the actual TAN-SIP fields, using spherical separation and inverse projection. For conservative exclusions I bounded both pixel offsets from CRPIX, added the absolute SIP terms and multiplied the resulting norm by the largest singular value of the CD matrix. The following O-C values instead use the MPC observation epochs.

| Live control | Classification and actual links | Independent result |
| --- | --- | --- |
| [ZT7209SN1003001](https://casdc.china-vo.org/archive/China-Astronomical-Plates/fits/ZT7209SN1003001.fits) and [ZT7209SN1004001](https://casdc.china-vo.org/archive/China-Astronomical-Plates/fits/ZT7209SN1004001.fits) | `asteroid Eros(433)` is confirmed and linked on each | Same observation, 2.085 arcsec. Inside both fields at 0.342 and 0.387 deg. |
| [ZT5611T872001](https://casdc.china-vo.org/archive/China-Astronomical-Plates/fits/ZT5611T872001.fits) | 111, 167 and 201 all confirmed and linked | 2.360, 4.455 and 6.602 arcsec. All inside and all three records present in the shutter strips. |
| [ZT5410N78001](https://casdc.china-vo.org/archive/China-Astronomical-Plates/fits/ZT5410N78001.fits) | 1020 and 1097 confirmed. Only 1097 linked | 1097 inside, 1.981 arcsec. The explicitly questioned 1020 is outside, 1.763 deg from centre. A point on the edge is only 0.702 deg away, within the Protocol 3 tolerance. |
| [ZT7509SN1577001](https://casdc.china-vo.org/archive/China-Astronomical-Plates/fits/ZT7509SN1577001.fits) | 269, 885, 1148, 1397 and 1425 confirmed. Links for 269, 1397 and 1425 | 3.465, 24.508 and 25.740 arcsec. All three are inside. Unlinked 885 also projects inside near (14177, 5329). See 1148 below. |
| [BJ8004DA2194001](https://casdc.china-vo.org/archive/China-Astronomical-Plates/fits/BJ8004DA2194001.fits) | `Coma Galaxies ClusTir(1)` is a `non_asteroid_field_annotation` | No link to (1). The cluster annotation stays out of the named target class. |

**All four positive groups link at plate level.** Two groups are partial. The assertion that every listed number links would be false. In particular, the [red-team repair summary](bundle_p2_v4/RED_TEAM_AUDIT.md) line 23 groups 885 and 1148 with examples of omitted links. On SN1577 the old parser dropped four tokens but only **269 and 1425** were lost links. The detailed table, code, tests and actual counts use the correct distinction. I treat the example list as a wording error and rely on the measured keys.

**New warning for (1148) Rarahu.** Under [Protocol 3](bundle_p2_v4/protocol/PROTOCOL_3.md) I flag this individual label on both SN1577 and [ZT7509SN1578001](https://casdc.china-vo.org/archive/China-Astronomical-Plates/fits/ZT7509SN1578001.fits). The live headers repeat the same five targets. Horizons solution JPL#82 gives the following on 1975 March 21.

| Plate | JD UT | RA, Dec in degrees | Centre separation | Conservative radius bound |
| --- | ---: | --- | ---: | ---: |
| SN1577 | 2442493.29091435 | 197.035448, +4.447900 | 9.392803 deg | 3.854887 deg |
| SN1578 | 2442493.27702546 | 197.037724, +4.446223 | 9.310386 deg | 3.857594 deg |

I checked offsets of -515, -500, -480, -445, -35, -20, 0, +35 and +70 minutes relative to the first reading. The smallest centre separation over both fields was 9.247655 deg. This clears the one-degree warning margin by over four degrees. The SHA-256 values of the first 8,640 bytes are `2fea444e69dec69027b32c6f9ca146e656e89fca84b253f6eb3e36a4277435b2` and `7d15f335878dc8bc0e3127e2640d2733efb2db325c84dbd84fe885eb8811ab11` in table order.

Do not use (1148) to identify either scan. The other targets, three matching numbered links on each, and a common opening at 18:23:55 UT from 70 and 30 minute exposures support the field and timing. This is a reason to distrust one entry in a list. It supplies no replacement date. Both (1148) keys are already outside the claimed residual coverage. This finding illustrates why that boundary matters.

**T1930 remains a whole-field warning.** I verified both header hashes and all four [receipt rows](bundle_p2_v4/receipts/t1930_horizons_check.csv). At JD 2436924.0654398, (171) and (598) lie 67.76427 and 69.05355 deg from the centre of `ZT5711T1930001`, against a 3.893765 deg bound. A ten-minute change either way, with or without subtracting eight hours, leaves at least 67.69599 deg. On `ZT5911T1930001` the same bodies lie 0.91048 and 0.78594 deg from centre, both on the scan. The former alone carries `target_field_mismatch`. The clock, converted instant, start, middle and signed shift are blank and both usability flags say `no`. This establishes neither a unique swap nor a corrected date.

The [acquisition matcher](bundle_p2_v4/provenance_code/2_published_positions/mpc_match.py) preselects by field and time. Its residuals cannot detect every missing or misplaced target. I accept `incomplete_delimited_to_mpc_linked_subset_plus_t1930_horizons_check` exactly as stated. The 3,496 unlinked named keys remain outside the MPC test, including the ones individually examined here. R3 explicitly permits this delimitation.


## 5. Documentary parity and SD2899

### What is calculated and what is fixed

[build.py](bundle_p2_v4/code/build.py) lines 738 and 792 compute and serialize the census under `n['protocol3_by_year_summary']['numbered_object_check']` in [numbers.json](bundle_p2_v4/outputs/numbers.json). [make_docs.py](bundle_p2_v4/code/make_docs.py) uses that branch for the verdict projection (lines 107 and 152 to 179), the [report](bundle_p2_v4/REPORT.md) (290 and 370) and the [red-team summary and detail](bundle_p2_v4/RED_TEAM_AUDIT.md) (520 to 532, 563, 570 and 594 to 598). I compared the shared verdict keys, all 40 numeric cells in the four detailed rows, the summary denominators, linked populations, unlinked subtotals and maximum against the independent census. They agree. The two obsolete linked totals 4,027 and 6,694 are absent, with or without commas, from all five requested files including the generator.

The five new checks in [checks.py](bundle_p2_v4/code/checks.py) each passed in both replays, in addition to the earlier T1930 and dual-join tests.

| Line | Active guard |
| ---: | --- |
| 317 | Exact target sets for the four positive groups and the applicable links |
| 318 | DA2194 annotation excluded from confirmed targets |
| 320 | Equality of linked key sets, zero omissions and the three-way sums |
| 335 | Selected verdict fields, printed totals and exclusions of stale text |
| 345 | Both literal filenames and all four join totals in both receipts and the column guide |

**Qualification on "zero hardcoded counts".** The changing census totals now come from the common calculation. The stronger literal claim about every numeral is overstated. For example, lines 370 and 594 still print a fixed zero omitted, line 563 prints zero for the two other classes and cites the historical 218, and `columns()` embeds the SD2899 values at lines 705 and 706. The no-loss assertion, disjoint classes, regressions and independent recount substantiate those values for this seal. The text guard checks selected substrings, while complete regeneration also compares each document byte for byte. I find no competing current denominator. The fixed wording and the SN1577 example above do not recreate the R3 counting defect.

### Independent source join

I compared the live [image directory](https://casdc.china-vo.org/archive/China-Astronomical-Plates/fits/), [star-list directory](https://casdc.china-vo.org/archive/China-Astronomical-Plates/out/) and [photometric tables](https://casdc.china-vo.org/archive/CAP-PhotometricCatalogs/table/) with the frozen inventories. The respective filename multisets match exactly at 15,696, 15,696 and 15,680. Relative to v1 I reconcile 2,010 scalar changes and four added keys with 2,014 logged entries on 1,025 files. My live FITS tests sample the headers. The inventory comparison covers all names.

| Independently retrieved source | Bytes | SHA-256 |
| --- | ---: | --- |
| [BJ8703SD2899001-B.fits](https://casdc.china-vo.org/archive/CAP-PhotometricCatalogs/table/BJ8703SD2899001-B.fits) | 1,854,720 | `0174dbc9f9f849074045bd46ee506d5da9bd60893dc1274e2bd3ef22a3e54f5f` |
| [BJ87003SD2899001.out](https://casdc.china-vo.org/archive/China-Astronomical-Plates/out/BJ87003SD2899001.out) | 3,235,092 | `ee1f02c621313206aff3c0f578ceefa8d9e23896ddb94e48b7c7ff20dc36208e` |
| [Short-key image request](https://nadc.china-vo.org/data/data/legacyplate-image/file?path=scan&ext=fits&id=BJ8703SD2899001) | 11,269 | `93bd8dca3f6b64e502981171fd1466043446ddab6f0c2262bcf8301af851448d` |

The short image key returns HTTP 200 with an HTML access warning through the legacy endpoint and 404 at the direct image directory. Its B catalogue is accessible. I decoded the table at byte 11,520 with 152-byte rows, comparing the ASCII DR2 identifier at offset 125 and five big-endian doubles with star-list fields 23 and (14, 15, 2, 3, 4), counting from one. **12,114/12,114** IDs and (RA, Dec, X, Y, magnitude) tuples agree in order, with 12,114 distinct IDs, 12,114 distinct X/Y/magnitude triples and maximum absolute difference zero. This warrants one alias, with no global zero stripping.

| Unit | Common | Image only | Photometry only | Converted reading | In batch |
| --- | ---: | ---: | ---: | ---: | ---: |
| Exact filename stem | 15,679 | 17 | 1 | 13,306 | 10,718 |
| Exposure with this alias counted once | 15,680 | 16 | 0 | 13,307 | 10,719 |

Both full filenames and both common/batch totals are present in [inventory_reconciliation.csv](bundle_p2_v4/receipts/inventory_reconciliation.csv), [sd2899_source_crosswalk.csv](bundle_p2_v4/receipts/sd2899_source_crosswalk.csv) and [COLUMNS.md](bundle_p2_v4/COLUMNS.md). [schema.py](bundle_p2_v4/code/schema.py) lines 95 and 391 to 400 enforce the structured crosswalk, literal filename forms, source count, image-list digest, four totals, inventory membership and part of the note. The line 345 check covers the remaining textual assertions. The long key contributes one opening on 1987-12-21 at 17:46 UT and a midpoint at 17:56, still marked `after_midnight_unchecked`. The source join alone cannot settle the day.

## 6. Scientific audit of the timing claim

### Which times can a user take from the table?

I independently parsed the date, reading, pointing and duration and reconstructed the exclusive partition on actual rows. Of 15,696 images, 13,975 have the requisite timing and field inputs. The other 1,721 stay outside this denominator. Requiring a decided clock, resolved event, accepted confidence and absolute shift strictly above 0.5 min gives **5,888 UT midpoints + 4,845 unnamed non-UT readings = 10,733**. The first group contradicts the opening-time comment. In the second group a missing time system creates an ambiguity, without itself asserting UT. A user must convert the clock, account for the date convention and apply half a duration only in the appropriate direction.

- The 3,242 exclusions sum exactly. They comprise 2,123 UT openings, 40 unknown-duration UT midpoints, 28 half-minute ties, 186 unresolved events, 152 archive-named clocks, 51 likely cases, 9 open dates, 21 records of other plates and 632 undecided clocks. The literal `right` count is 2,135. One more unknown-duration midpoint falls under named clocks, making 41 in all.
- The confidence counts are 5,306 shown, 3,185 series with agreement and 2,242 series only. Within the first group 3,525 have `event_evidence = series`. Across the batch 7,632 events use `series` and 1,323 use `second_exposure_series`. A good clock fit need not resolve whether a recorded instant is the opening. Use both evidence columns.
- I reconstructed 13,322 converted readings, 13,094 ordinary starts and 13,109 ordinary middles within 0.5 s, and the signed shifts within 0.05 min. This checks arithmetic conditional on the adopted clocks, day offsets and event roles. Thirteen replacements among 24 suspect records bring populated starts and middles to 13,107 and 13,122, with 13,080 pairs. The usability flags yield 13,047 and 13,063. The batch has 10,716 complete pairs and 17 starts only.
- All 186 open events retain rival hypotheses with both physical times blank, including N601 through N603 and T1293. The SD2800 one-day correction enters once, giving 1986-06-04 15:46:22 UT. The table still has 1,397 `after_midnight_unchecked` dates. The 54-envelope draw with 53 readable hours cannot validate all those dates.

### Refraction and astrometry

I reimplemented the differential refraction prediction from the east and north projections of the zenith, squaring their complex combination for the shear, scaling by zenith distance and site pressure and testing local sidereal angle on a 0.25 deg grid. I used the 8 deg altitude floor, 1.4 times the formal error, 13 ppm floor, 4 percent model term, at least 60 stars, minimum score at most 9 and allowed width below 180 deg. This tests the supplied stellar measurements with the proposed event convention and eligible 12-hour dial alternatives.

Of 13,899 measured plates, 10,254 pass. Among those accepting just one of the Beijing time (BT) family and UT, the counts in that order are **1,497 to 1** on BJ03, **1,587 to 25** on BJ04 and **40 to 4,088** at Purple Mountain. The broader Purple Mountain acceptance is 4,114/4,486 or 91.7 percent, missing the 95 percent target. The supplied tests with deliberately altered inputs leave 24/439 accepted after an eight-hour displacement and 92/296 with another plate's shear. For Shanghai, the held-out results support UT on V (163/165), sidereal time on S (27/27) and the 1.56 m series (40/44), and BT on G (118/118).

The separate unlabelled recount gives BT/UT counts of 3,084/24 in Beijing and 40/4,086 at Purple Mountain, against 40/4,085 in the main unlabelled calculation. I localized the three discordant UT keys. `ZT5710N827001` crosses the grid quality cut (8.992 versus 9.028). `ZT7209SN1002001` and `ZT8009SN2648001` depend on the event convention. The result is robust in aggregate, with real boundary cases. For the 216 pre-1968 Beijing entries I retain the site warning. Only 32 were usable for refraction and the three site/pressure scenarios each yield just 15 BT-only against 10 UT-only.

For [Protocol 3 by year](bundle_p2_v4/outputs/protocol3_by_year.csv) I parsed fractional MPC days, removed lines fitting both hypotheses across candidate associations and required exposure of at least ten minutes. A is a time within 36 s of the reading, B within 36 s of the reading plus half the exposure. The along-track time residual is the dot product of O-C and velocity divided by speed squared, subject to miss below 30 arcsec and speed above 0.25 arcsec/min. I recovered the counts and qualifying A medians for all 38 telescope-years.

| Telescope | A / B plates | A / B associations | Median A / B minutes | Largest displaced A count |
| --- | ---: | ---: | ---: | ---: |
| 09 | 487 / 18 | 1,202 / 41 | +0.251 / +0.264 | 75 |
| 10 | 207 / 162 | 251 / 177 | -1.788 / -2.196 | 9 |
| 11 | 1,054 / 358 | 1,304 / 406 | -1.227 / -1.802 | 27 |

Offsets of -31, -17, +23 and +41 minutes give the last column conditional on the existing association windows. Four one-minute residual predictions fail, yet the medians are far smaller than the typical 10 to 15 minute half exposures. There are 22 ordinary passes, one plate pass with an association exception, ten early start regimes, two mixed years and three exceptions. Respect the N604 boundary on 1956-10-31 and the 1957-04-02 transition on telescope 11. The frozen Horizons subsets give medians of -0.11 min (40/40 later) and -1.54 min (50/60 early). My live 62P check at Shaho `324@399` gives +4.451, -2.927 and +2.962 min on DA33, DA35 and DA39. The small differences from +4.45, -2.92 and +2.97 are consistent with the precision of the frozen positions. The Qingdao midpoint result is 11 qualifying lines on ten plates (median +0.133 min). Three further coincidences have an open event and correctly stay out.

The half-exposure displacement has median and 90th percentile 8.73 and 17.97 arcsec across 13,724 associations, or 10.53 and 14.99 arcsec after taking one median for each of 7,572 distinct lines. These are large enough to change a positional search.


### Camera geometry, trails and moving-object recovery

For unequal exposures the two-tube test compares the difference between `START_O - E/2` values with that between uncorrected readings. With integer seconds, 938 pairs support midpoint storage, 3 support opening storage and 52 fit neither. In physical terms those 938 pairs agree on **openings** after subtraction. The phrase "share their middle" in the report is misleading. Among 658 consecutive pairs on distant fields, interpreting the readings as openings would create 361 overlaps, versus 16 as midpoints. The retrospective telescope 09 trailing-mark schedule explains 4,243 distinct lines on 1,554 plates against one line on one plate for the rival.

I independently scored 55 [pixel strips](bundle_p2_v4/data/strips.npz) on 12 scans against a smoothed shutter window and four offset paths, using the short-tube second mark where applicable. Excluding development scan SN3474, the five telescope 09 maxima fall at 0, -1, +6, +1 and 0 min. The three early and three late telescope 11 contrasts sum to -32.80 and +16.71 respectively (-32.9 for the early group after summing rounded rows). Ten of eleven test scans beat every side path. T2249 loses 17.84 to 24.06 and SN2339 misses the five-minute bound. Moving the reading to the physical opening recovers the opening interpretation on 6/6 supplied telescope 09 tests. The evidence supports a change of convention, with exceptions.

I reinterpolated the packed tracks and used an exhaustive nearest-source comparison with position, trail, drift and brightness terms. I evaluated both time hypotheses on the same 23 ordinary Beijing scans, with the pretest times in [asteroid_test.csv](bundle_p2_v4/outputs/asteroid_test.csv) kept distinct from later revisions.

| Time comparison | Scans | Proposed matches / bodies / scans hit | UT opening plus half exposure |
| --- | ---: | ---: | ---: |
| Exact | 23 | 65 / 44 / 18 | 0 / 0 / 0 |
| Within 15 min | 23 | 66 / 45 / 18 | 0 / 0 / 0 |
| Exact, excluding all four June 2/3 1986 scans | 19 | 48 / 41 / 14 | 0 / 0 / 0 |
| Within 15 min, same exclusion | 19 | 49 / 42 / 14 | 0 / 0 / 0 |

Separately, the repeated blind search reports 15/23 with 13 within 20 minutes, including the two shift calibrators. Six of six Purple Mountain controls recover the midpoint. DA1885 is a single-object false date. DA3718 misses its prospective target by +1,442.5 min. Three targeted identity scans have a recorded epoch outside the search window. They cannot count as negative controls. Eight ordinary BJ scans were date-selected. The [search code](bundle_p2_v4/code/imgclock.py) refines 20 candidate peaks for the data and six per scramble. I give the matched fixed-time comparison the evidentiary weight here. Neither the blind search nor zero matches at the rival times supplies a global false-alarm probability.

### Photometric propagation and RR Lyrae

The [NADC user guide](https://nadc.china-vo.org/article/20251208154507) provides an end-to-end example. I decoded all eight rows of its [public FITS light curve](https://casdc.china-vo.org/archive/CAP-PhotometricCatalogs/vars/100010654245248128.fits). All enter the batch. The three pairs yield common UT openings at 16:06:00, 14:49:48 and 11:19:55, including a -35.5 minute shift for SN2833. DA30 and DA31 shift by -480 minutes.

For eight exact source IDs on [SD1460](https://casdc.china-vo.org/archive/China-Astronomical-Plates/out/BJ8203SD1460001.out), I queried [ESA Gaia TAP](https://gea.esac.esa.int/tap-server/tap/) for G, BP and RP. Matching archived G, `phot_r_mean_mag` and `phot_b_mean_mag` to DR2 G, BP and RP respectively gives a maximum difference of 0.000048 mag. DR3 median absolute differences for the latter two are 0.0208 and 0.0103 mag, versus 0.8207 and 0.7902 under the literal red and blue reading. This supports a reversed column interpretation in the tested star list. In the separate colour-response test, 50 of 52 outliers among 1,880 classified plates show consistent anomalies in all four quarters. The selection rule followed inspection of colour terms, and the optical or processing cause remains open.

All 14,879 [source-plate pairs](bundle_p2_v4/data/pulsating/points.csv) for 350 stars on 3,969 plates preserve the published date and reading, including 1,421 missing readings mapped from `-999` to blank. I queried `gaiadr3.vari_rrlyrae` by source ID for all 350 stars with released data out of 522 candidates. All 350 are RRab. The period, period error, G epoch, G range and four Fourier parameters agree at stored precision, including the 29 joint-sample stars. I also fetched the first three joint-sample IDs in lexical order, [144809087288307584](https://casdc.china-vo.org/archive/CAP-PhotometricCatalogs/vars/144809087288307584.fits), [149887353540965248](https://casdc.china-vo.org/archive/CAP-PhotometricCatalogs/vars/149887353540965248.fits) and [150700408030576384](https://casdc.china-vo.org/archive/CAP-PhotometricCatalogs/vars/150700408030576384.fits). All three file hashes and 143 retained measurements agree.

I implemented [Protocol 5](bundle_p2_v4/protocol/PROTOCOL_5.md) with a direct phase sum, 240 bins, seven amplitudes, 41 mean levels, Student errors with four degrees of freedom, a wrapped period-error kernel with a 0.03 day term and 10 percent uniform admixture. I used the specified approximate solar light-time correction and 60 s scale allowance. All 578 values on the two five-minute grids agree with the [printed curves](bundle_p2_v4/outputs/pulsating_stars_curve.csv) to within 0.005 log units.

| Group | Stars / points / plates | Grid peak, min | Local mean and width, min | Log likelihood contrast |
| --- | ---: | ---: | ---: | --- |
| Beijing | 206 / 6,645 / 1,514 | -500 | -499.50 +/- 9.77 | +204.985 over UT, only +1.996 over -480 min |
| Purple Mountain | 97 / 1,267 / 997 | +25 | +27.55 +/- 23.60 | +48.683 over BT, +0.616 over UT |

The joint fit improves by **169.042** on 665 points, favouring the correction for 26/29 stars and 22/24 with absolute contrast above two. Purple Mountain misses both the 20-minute and 50-unit forecasts. Both brightness-scramble predictions miss too (29.4 against 125.5 and 17.7 against 34.1 exceed one fifth). The widths describe local peaks. Period evolution, aliases, template mismatch, shared plates and those failed null thresholds preclude interpreting the contrasts as global significance or the Beijing optimum as an extra established 20-minute correction.


## 7. Live Gate V0

**Provisional negative as of 29 December 2026 UTC.** I found zero earlier public reports in the searched scope diagnosing these Chinese archive clock mixtures, the specific midpoint convention or the colour-column reversal. I distinguish the sealed [Gate V0 account](bundle_p2_v4/GATE_V0_REPORT.md) from my own live observations.

- The 24 distinct [page receipts](bundle_p2_v4/receipts/pages.csv) run from 00:19:11 to 00:19:37 UTC. I fetched all 24 at 01:26:04 to 01:26:28 UTC. All returned HTTP 200. After removing residual HTTP chunk framing, 18 bodies matched the receipt size and SHA-256, including all ten submissions. The live [hunt list](https://skydex.org/hunts.txt?id=misdated-historical-images) was 6,461 bytes, SHA-256 `e916ac5e6eca7bf9c68bb6888be2f309d2153f6259cdfd5b6a304087dcec3c4f`. Its ten submission URLs equal the ten in the receipt, including HDAP and POSS1.
- The six different responses were the SkyDex site index, main commit, two recent pull-request pages and both NADC HTML notices. I screened current contents. There were zero open PRs and 200 distinct recent PRs in the two pages. At [SkyDex commit 17ee2d78](https://github.com/macrogrants/skydex/tree/17ee2d78a056e9671eaa70be6551561a3d6a3fa6) I additionally searched 5,880 Markdown files and 10,326 CSVs under `findings/code` for the DOIs, archive names, stations, field labels and identifiers. The 25 candidate file hits concerned other work, mirrors or observatories. [Color Blind Date++](https://github.com/profjsb/blinddate) is relevant prior methodology on other series.
- The 40 [search entries](bundle_p2_v4/receipts/searches.csv) are dated December 28. I repeated the 26 structured searches, all HTTP 200. They returned 92 records before deduplication in the inspected windows (36 Zenodo, 13 DataCite, 30 Crossref, two arXiv and 11 GitHub). Both quoted Zenodo DOI queries returned zero. I supplemented the 14 logged web searches with English and Chinese searches. Web rankings are mutable.
- I inspected the [NADC release](https://nadc.china-vo.org/article/20240319110129), [guide](https://nadc.china-vo.org/article/20251208154507) and [Shanghai announcement](https://shao.cas.cn/2020Ver/xwdt/kyjz/202403/t20240328_7059274.html). I searched 47 pages of text from [Shang et al.](https://www.raa-journal.org/issues/all/2024/v24n5/202405/P020240523544807767403.pdf), [Ma et al.](https://arxiv.org/abs/2507.10270), [Yu et al.](https://arxiv.org/abs/2510.08643) and [Xu et al.](https://arxiv.org/abs/2604.04714). Xu page 8 discusses 237 missing epochs and approximate dates for registration. That issue is distinct from identifying which clock and event an existing time encodes.

This screen cannot establish absolute priority, the knowledge of observatory staff or the contents of unindexed records. No competing report emerged that would change the present decision.

## 8. Grade and disposition

**S, shared reference.** As in the Scale's Stripe 82 / MPC 705 example, changing the reference changes which positions can be recovered. Here it also changes the predicted trail centre, whether two cameras can have opened together and how observations fold across sites in a second public product. These demonstrated effects on users of existing releases warrant S. The appropriate domain is **[INFRA]** for the integrity of the timing reference. The data do not identify a single historical cause.

**E2, internally verified.** Complementary sites, epochs and instruments, the explicit UT-opening rival, matched exact-time and offset-path comparisons, a night exclusion, the independent census and source checks, and two pinned local reproductions support the bounded claim. Shared scans, duplicate lines and repeated fits are dependent evidence. Of 72 ledger entries, 56 are labelled prospective, 15 mixed or post hoc and one a question. I count 42 held, 18 missed and 12 untested. The failed predictions limit subclaims as described above. Neither this referee review nor use of external catalogues confers E3. That would require documented independent team validation of the same claim or verified adoption of the correction at the relevant scope.

**Test that could overturn this decision.** Freeze an unbiased new set of ordinary Beijing scans and early and late Purple Mountain series before reduction. With identical masks, orbit inputs and acceptance criteria, the proposed clock and event rules should improve exact-epoch recovery in Beijing and place the late trail centres closer to the stored instant than to half an exposure later, with the opposite trend in the early start regime. Independent shutter logs or held-out reductions consistently favouring a uniform UT opening in those regimes would overturn the corresponding interpretation.

The finite R3 blockers are closed for the pinned revision. For subsequent use, retain the per-row evidence flags, keep T1930 withheld and treat (1148) on SN1577 and SN1578 as suspect. No seal was changed, no release flag was set and nothing was submitted or published.

VERDICT: ASTRA_CERTIFIED_P2_EUREKA
