S . E1 . [INFRA]

# ASTRA_R3 independent final P2 referee report on the Chinese photographic plates

29 December 2026 | SkyDex /hunt misdated-historical-images | run_05/bundle_p2_v3 | revision 3

**Withhold certification of revision 3.** A real asteroid, (433) Eros, is counted among the supposed non-asteroid annotations. On T872 the numbered-target test discards two of the three objects whose tracks the same bundle uses to measure the shutter. This changes which plates are called tested. The repair summary reports **4,068 linked plates and 6,912 linked pairs**. The implemented rule yields **4,027 and 6,694**, a difference of 41 plates and 218 pairs. Both accounts reproduce byte for byte.

**The narrower timing result earns S . E2 . [INFRA].** A uniform reading of `START_O` as a UT opening predicts the wrong epochs for the Beijing and late Purple Mountain series. Interpreting both the clock and the exposure event improves moving-object matches, camera geometry and joint stellar phases. The correction rule selects 10,733 records reproducibly. Evidence varies by row. I found no change to a physical timestamp between v2 and v3.

I applied [Scale v1.0](../../../../DISCOVERY_CLASSIFICATION_SCALE.md) sections 1 and 2, the relevant controls in the [forensics playbook](../../../../PLAYBOOK_PRE_RELEASE_FORENSICS.md) and [R2 section 8](ASTRA_R2_CHINESE_PLATES_AUDIT.md#8-required-corrections-and-disposition). The first line grades the submitted conjunction, including its identification and coverage claims. Under section 2, step 4, a failed critical control keeps that conjunction at E1. The underlying result survives, so rejection of the discovery would be unwarranted.

| R2 condition | R3 disposition |
|---|---|
| 8.1. SD2899 | Source identity and both inventory counts pass. The inventory receipt and column guide omit the numeric join totals. |
| 8.2. Numbered targets and T1930 | **Blocking.** T1930 passes and the all-plate test is explicitly incomplete. The delimited subset itself is misclassified and reported under incompatible denominators. |
| 8.3. Dates, predicates, residuals, roles and recount | Pass on the actual rows, including the independent secondary key comparison. Limits of the verifier are given below. |
| Custody, cold reproduction and Gate V0 | Both predecessors preserved. Two drained jobs pass. No earlier public diagnosis found in the searched scope. |

Paths below are relative to [the target bundle](bundle_p2_v3/). I inspected the entry point, root documents, decision JSON, calculation and verification modules, acquisition scripts, frozen protocols, amendments, lists, hashes and receipts. I ran only scratch copies. The scientific tests below distinguish my independent calculations and live retrievals from checks made by the supplied code. I confined the closure review to R2 section 8 and used the supplied damage tests.

## 1. The blocking result in Protocol 3

### Which population was tested?

[Protocol 3](bundle_p2_v3/protocol/PROTOCOL_3.md) asks whether a named asteroid falls on the actual plate at its recorded date, with a warning beyond a further degree. A residual between a published position and its orbit measures something different. The acquisition code in `provenance_code/2_published_positions/mpc_match.py` already selects candidates by date and approximate field. A target far outside that field can leave no MPC association. The submitted bundle correctly labels the full test `incomplete_delimited_to_mpc_linked_subset_plus_t1930_horizons_check`. My objection concerns the membership of the subset R3 does claim to have measured.

I read each `object` in [plates.csv](bundle_p2_v3/data/plates.csv), deduplicated integers within filename, decoded the permanent number in columns 1 to 5 of the MPC line and joined on both keys, requiring orbital coordinates. For the residual I used the wrapped RA difference projected by cos(Dec) and the declination difference at the published time. I kept the smallest residual per pair, then took the maximum. A partial plate has both linked and unlinked numbers. It is included in the linked column.

| Selection | Plates | Pairs | Linked plates | Linked pairs | Fully linked | Partial | No link | Unlinked pairs |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| All parenthesized integers | 5,948 | 10,681 | 4,068 | 6,912 | 3,115 | 953 | 1,880 | 3,769 |
| v3 repair summary, implied | 5,753 | 10,183 | 4,068 | 6,912 | 3,115 | 953 | 1,685 | 3,271 |
| v3 parser, independently reproduced | 5,753 | 10,183 | 4,027 | 6,694 | 3,137 | 890 | 1,726 | 3,489 |
| Sensitivity check, all numbers on the 5,753 retained plates | 5,753 | 10,478 | 4,057 | 6,899 | 3,107 | 950 | 1,696 | 3,579 |

The summary combines the first row's linked counts with the third row's selected population. Its unlinked plate count follows by subtracting 195 files from 1,880, which assumes all 195 were unlinked. The last row diagnoses losses within retained plates. It does not adjudicate every annotation. For the implemented selection, 1,270 unlinked pairs are on partial plates and 2,219 on wholly unlinked plates. The raw and implemented joins contain 6,940 and 6,722 candidate associations. Both give a maximum of **0.769024 deg**, (489) on `ZT6111T2338001`. Agreement of that maximum cannot validate the denominator.

[RED_TEAM_AUDIT.md lines 24 and 48](bundle_p2_v3/RED_TEAM_AUDIT.md) print the second and third populations respectively. [numbers.json](bundle_p2_v3/outputs/numbers.json), under `protocol3_by_year_summary.numbered_object_check`, contains the third. [make_docs.py](bundle_p2_v3/code/make_docs.py) line 524 hard-codes the summary. Line 548 uses the computed values. [checks.py](bundle_p2_v3/code/checks.py) lines 296 to 298 check the T1930 warning, start usability and incomplete status. They do not compare these two censuses.

### Where the keys go

[build.py](bundle_p2_v3/code/build.py) lines 284 to 296 require a parenthesis to begin the string or follow whitespace, comma, semicolon, slash, plus or ampersand, and suppress strings containing `Degree`. The rule properly drops the control `Coma Galaxies ClusTir(1)` on [DA2194](https://casdc.china-vo.org/archive/China-Astronomical-Plates/fits/BJ8004DA2194001.fits). It also drops targets following a name, a closing parenthesis, a question mark or an opening bracket.

- 195 wholly excluded files account for 203 pairs. **Eleven files explicitly contain the word `asteroid`.** Eleven of the 195 files have 13 linked pairs. The two groups overlap.
- Another 295 pairs disappear from 108 retained files, including 205 linked pairs. Of 953 originally partial plates, 890 stay partial, 30 lose all their links, 30 appear fully linked and three disappear. Eight originally fully linked plates also disappear. That accounts for the entire loss of 41 linked files.
- In total, 218 omitted linked pairs span 104 filenames and 117 distinct MPC lines. Their median minimum O-C is 2.115 arcsec. 214 of 218 are within 30 arcsec. This does not imply 218 independent detections. As a replication checksum, sort the raw linked pairs absent from the R3 linked set by filename then integer, encode each as ASCII `filename,number` with one LF, no header or padding. SHA-256 is `974e5019b37dd2c6980758c107afe67cf7427a1f36bd6d7302791c77d04739e9`.

### Real positive controls

I refetched the primary headers and checked the following examples against the frozen data, supplementing them with the [MPC observations service](https://data.minorplanetcenter.net/api/get-obs) and [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/manual.html) for the bodies specified below. At `330@399` I projected the astrometric directions at the recorded readings, treated as UT, into the TAN-SIP fields. These are field membership checks. The orbit residuals use the separate times on the MPC lines.

| Live image and frozen row | What the rule misses | Independent evidence |
|---|---|---|
| [ZT7209SN1003001](https://casdc.china-vo.org/archive/China-Astronomical-Plates/fits/ZT7209SN1003001.fits), row 13029 and [SN1004](https://casdc.china-vo.org/archive/China-Astronomical-Plates/fits/ZT7209SN1004001.fits) | Both say `asteroid Eros(433)`. Both are excluded. | The same station 330 line, 1972 Oct 10.60624, links to both, O-C 2.085 arcsec. At JD 2441601.08887731 on SN1003, Eros is 0.34150 deg from the centre at pixel (15591, 15758) in 28800 by 28800. |
| [ZT5611T872001](https://casdc.china-vo.org/archive/China-Astronomical-Plates/fits/ZT5611T872001.fits), row 8810 | `(201)(111)(167)Penelope` retains only 201. | At JD 2435518.04792824 the three separations in header order are 0.28545, 1.45962 and 2.06695 deg. Their pixels are (5705,7559), (8638,10783), (7388,3163), inside 11520 by 16600. |
| [ZT5410N78001](https://casdc.china-vo.org/archive/China-Astronomical-Plates/fits/ZT5410N78001.fits), row 7978 | `(1020)Arcadia?(1097)Vicia` loses 1097. A partial plate becomes unlinked. | Vicia is 0.27038 deg from centre at JD 2435048.17296296, pixel (3859,6626). The linked O-C is 1.981 arcsec. |
| [ZT7509SN1577001](https://casdc.china-vo.org/archive/China-Astronomical-Plates/fits/ZT7509SN1577001.fits), row 13602 | `(1397)(269)(1425)(885)(1148)` retains only 1397. A partial plate appears fully linked. | The frozen table also links 269 and 1425 at 3.465 and 25.740 arcsec. The other two numbers lack links. |

T872 alone is a self-contained falsification. Compare [published_positions.csv](bundle_p2_v3/data/published_positions.csv) lines 1034 to 1036 with the three `ZT5611T872001` record arrays in `data/strips.npz`. The arrays contain 111, 167 and 201. The live MPC returns all three lines at 1956 Feb 14.55487. Their O-C values are 2.360, 4.455 and 6.602 arcsec. The shutter test uses the three tracks correctly. The loss occurs when classifying the numbered targets. The first 8,640 bytes of T872 and SN1003 hash to `b0f98321b4751d349e19f179c8941a370b9330c2b61d3026a4c417de34250c09` and `0376ec1b5a7535d3febff95bfe2aa82e642060371dd24c326418ab8f4cc49af4` respectively.

## 2. T1930 is correctly quarantined

I used HTTP range 0 to 8639, read the 80-byte FITS cards through END, and preserved the slash inside the quoted `OBJECT`. Both headers give T1930, `(598)Octavia / (171)Ophelia`, 1959-12-21, 13:34:14 and `20mm`. The textual RA and Dec cards agree with each other across files. The **solved fields** in `CRVAL1/2` differ. The following SHA-256 values match [all four receipt rows](bundle_p2_v3/receipts/t1930_horizons_check.csv).

| First 8,640 bytes | SHA-256 |
|---|---|
| [ZT5711T1930001](https://casdc.china-vo.org/archive/China-Astronomical-Plates/fits/ZT5711T1930001.fits) | `01ecab06bb1a163d2ab84995ae13bc48f00e54bfb53becc5b6acbfaa676e4ff2` |
| [ZT5911T1930001](https://casdc.china-vo.org/archive/China-Astronomical-Plates/fits/ZT5911T1930001.fits) | `fbe2d44cc1bd317c404b2b8f4486cdb457d7262f1ae5b94aa031559cc67b4297` |

I queried the [Horizons observer API](https://ssd.jpl.nasa.gov/api/horizons.api) separately for numbered bodies 171 and 598, `CENTER='330@399'`, UT JD `2436924.0654398`, quantities 1 and 3, degrees and extra precision. Horizons identified Purple Mountain, Nanking. Astrometric (RA, Dec) in degrees was (98.043221989, 22.759990867) for Ophelia, JPL#159, and (96.850960664, 23.569777624) for Octavia, JPL#76. I used great-circle distances to the solved centres.

| File | Centre in degrees | 171 | 598 | Finding |
|---|---|---:|---:|---|
| `ZT5711T1930001` | 160.608, -6.490 | 67.76427 deg | 69.05355 deg | Both well outside |
| `ZT5911T1930001` | 97.057, +22.807 | 0.91048 deg | 0.78594 deg | Both inside |

For the first WCS I bounded each forward cubic SIP term by its absolute coefficient times powers of 5,761 and 8,301 pixels. The two distortion sums are 20.5053 and 19.6721 pixels rounded up. Multiplying the enlarged corner radius by the largest singular value of the CD matrix, 0.000384300 deg/pixel, gives at most **3.894 deg**. Either miss exceeds the additional one-degree warning margin by over 62 deg. Being inside a circumscribing circle alone would be insufficient on the comparison field. Inverting its TAN-SIP solution gives pixels (5597,5933) and (7758,8751), both interior. The small FK5/J2000 versus ICRF frame difference is immaterial here.

I repeated the ephemerides at the reading and at +/-10 min around it, then at all three times shifted eight hours earlier. The smallest first-field distance was 67.696 deg. The [first list](https://casdc.china-vo.org/archive/China-Astronomical-Plates/out/ZT5711T1930001.out) and [second list](https://casdc.china-vo.org/archive/China-Astronomical-Plates/out/ZT5911T1930001.out) match the frozen star-list digests. All 274 and 21,416 respective catalogue positions lie within 3.894 deg of their own centre, none within that distance of the other centre.

In the frozen MPC residual subset, `ZT5711T1930001` has no linked target, while both numbers link on `ZT5911T1930001`. The direct Horizons comparison therefore adds information that a preselected sample cannot supply. Only `ZT5711T1930001` has `identity_status = target_field_mismatch`. The clock, converted instant, start, middle and signed shift are blank. Both usability flags are `no`. Its companion has normal identity. There are still 24 separate suspect records, six copied and 18 exchanged, with 13 replacement openings. The discrepancy does not identify a swap, a new date, a culprit card or a 25th transfer.

## 3. SD2899 and the two releases

I compared the URL-decoded entries of the [FITS index](https://casdc.china-vo.org/archive/China-Astronomical-Plates/fits/), [star-list index](https://casdc.china-vo.org/archive/China-Astronomical-Plates/out/) and [photometric table index](https://casdc.china-vo.org/archive/CAP-PhotometricCatalogs/table/) with the sealed inventories, retaining the band for the last comparison. The first two sets equal the 15,696 image and star-list keys of [10.12149/100742](https://doi.org/10.12149/100742). The last equals 15,680 tables of [10.12149/103032](https://doi.org/10.12149/103032). Four added keys and 2,010 scalar edits account for the entire change from v1 `data/plates.csv`. All 2,014 entries in the normalization log concern 1,025 files.

| Public object | Bytes | SHA-256 |
|---|---:|---|
| [BJ87003SD2899001.out](https://casdc.china-vo.org/archive/China-Astronomical-Plates/out/BJ87003SD2899001.out) | 3,235,092 | `ee1f02c621313206aff3c0f578ceefa8d9e23896ddb94e48b7c7ff20dc36208e` |
| [BJ8703SD2899001-B.fits](https://casdc.china-vo.org/archive/CAP-PhotometricCatalogs/table/BJ8703SD2899001-B.fits) | 1,854,720 | `0174dbc9f9f849074045bd46ee506d5da9bd60893dc1274e2bd3ef22a3e54f5f` |
| [Short-key image request](https://nadc.china-vo.org/data/data/legacyplate-image/file?path=scan&ext=fits&id=BJ8703SD2899001) | 11,269 | `93bd8dca3f6b64e502981171fd1466043446ddab6f0c2262bcf8301af851448d` |

The third request ended at `/data/warning/filenotaccessible` with HTTP 200 and a `text/html` warning. The short-key B catalogue itself is accessible. The image list hash also matches `data/squeeze.csv`. I read the binary table from byte 11,520 at stride 152. I compared the 19-byte `source_id_dr2` at row offset 125 as text and the first five big-endian doubles with fields 23 and (14, 15, 2, 3, 4) of the non-comment list rows, numbering fields from one. These are RA, Dec, XWIN_IMAGE, YWIN_IMAGE and MAG_AUTO. **12,114 of 12,114 agree in order**, with 12,114 distinct IDs, 12,114 distinct X/Y/magnitude triples and maximum absolute numeric difference zero. This demonstrates one exposure alias. It does not justify stripping zeros elsewhere.

| Join unit | Common | Image only | Photometry only | Clock decided | In correction batch |
|---|---:|---:|---:|---:|---:|
| Literal stem | 15,679 | 17 | 1 | 13,306 | 10,718 |
| Exposure, substituting only this unmatched key | 15,680 | 16 | 0 | 13,307 | 10,719 |

The [long-key image](https://casdc.china-vo.org/archive/China-Astronomical-Plates/fits/BJ87003SD2899001.fits) gives SD2899, 1987-12-22 01:46:00, GG13 and 20 minutes. The table gives 1987-12-21 17:46 UT start, 17:56 middle and an unchecked after-midnight date. It enters once. The image correction count stays 10,733.

**Documentation qualification.** [The crosswalk](bundle_p2_v3/receipts/sd2899_source_crosswalk.csv) preserves the stems and a separate `B` field, the digests and the comparison. [The inventory receipt](bundle_p2_v3/receipts/inventory_reconciliation.csv) preserves the negative short-key lookup and alias direction. Neither CSV contains the literal concatenated string `BJ8703SD2899001-B.fits`. It can be reconstructed losslessly. [REPORT.md](bundle_p2_v3/REPORT.md) and [VERDICT.json](bundle_p2_v3/VERDICT.json) give both numeric joins. [COLUMNS.md](bundle_p2_v3/COLUMNS.md) lines 99 to 105 give the distinction and full names but omit the two aggregate count pairs. The inventory receipt also omits those totals despite the claim at `RED_TEAM_AUDIT.md` line 23. These are presentation gaps. The live comparison resolves the physical identity.

## 4. Calendar and row semantics

I joined v2 and v3 [plates_checked.csv](bundle_p2_v3/outputs/plates_checked.csv) on the literal filename and compared all 39 columns for 15,696 rows. There are exactly **four cell changes**. Three are on `BJ8603SD2800001` at line 4519. The fourth is the T1930 identity flag at line 9352.

### SD2800 round-trip

The [primary header](https://casdc.china-vo.org/archive/China-Astronomical-Plates/fits/BJ8603SD2800001.fits) gives 1986-06-05 23:46:22 and 15m. The new fields read `date_moved_days = -1`, `date_basis = summer time crossed midnight` and `date_evidence = summer_time_crossed_midnight`. Subtracting eight hours for BT and exactly one calendar day yields **1986-06-04 15:46:22 UT**, both the converted reading and the opening. The middle is 15:53:52. The net change is -1,920 min. An extra hour or an extra date correction would be wrong.

[table.py](bundle_p2_v3/code/table.py) records the day and applies it in the common time calculation. [schema.py](bundle_p2_v3/code/schema.py) lines 499 to 514 use the clock conversion plus integer days. No SD2800 status-text adjustment remains. I obtained five asteroid matches at this proposed middle and zero at the naive one. The blind maximum at JD 2446586.16298 is 49 seconds later, with log likelihood 34.16 versus 9.70 for the next night and 11.10 for the best scramble. The 42 explicit calendar shifts break down into 29 likely by order, eight by twins, three by envelope, one by asteroid and this one.

Two separate historical exceptions remain in the verifier. I reconstructed them by plate range, independently of the text. SD2735 to SD2740 on 3 May use an extra four hours relative to ordinary BT conversion. For SD2774 to SD2784 on 2 June the mean fitted correction from SD2776 and SD2777 is +2,850.232 s, inside the permitted 45 to 50 min. These are separate from the SD2800 calendar rule. Their calibration rows cannot serve as held-out checks.

### Independent predicate counts

I converted sexagesimal times, used a 04 UT anchor for the local sidereal branch, applied the row's day, then checked the physical event and parsed duration. The largest absolute differences were 0.5 s for 13,322 converted readings, 1 s for 13,067 normal start-to-middle intervals and 0.05 min for 13,094 signed opening shifts, consistent with output rounding. Counting replacement rows gives 13,107 starts, 13,122 middles and 13,080 with both. I recover 13,047 and 13,063 usable starts and middles by the stated confidence and identity predicates.

Of 15,696 images, 1,721 fall outside the timed sample. In the remaining 13,975, the exclusive batch uses a strict absolute opening change greater than 0.5 min after the confidence and identity exclusions. Its 5,888 UT middles and 4,845 unlabelled non-UT readings sum to 10,733. Of these, 10,716 have both times and 17 have only the opening.

| Exclusive disposition outside the batch | Count |
|---|---:|
| Eligible UT opening, `right_as_recorded` | 2,123 |
| UT middle with unknown exposure | 40 |
| Half-minute boundary | 28 |
| Event open | 186 |
| Clock named in archive | 152 |
| Only likely | 51 |
| Date open | 9 |
| Wrong record within timed sample | 21 |
| No clock selected | 632 |
| Total | 3,242 |

A literal `status == 'right'` includes another seven likely, three named and two open-date rows, giving **2,135**. The 41st unknown-duration UT middle falls in the named group. All 186 open events retain alternatives with neither physical instant asserted. The distinction is explicit in the report, columns and machine decision. The batch divides into 5,306 with per-plate support, 3,185 series assignments with agreement and 2,242 series only. Even in the first category 3,525 use the series for the event. There are 1,397 `after_midnight_unchecked` dates across the release. Users need the separate clock, event, date, identity and usability columns.

### FITS extraction and 62P

For an independently specified filter control I took the first 34 filenames in lexical order with empty `filter_o`. In all 34 public headers, including DA30, DA31, DA33, DA35 and DA39, both `FILTER_O` and `FILTER` read `none`. The earlier sample is not fully enumerated, so I claim replication of the convention only. [SD2024](https://casdc.china-vo.org/archive/China-Astronomical-Plates/fits/BJ8303SD2024001.fits) retains `10.0,100.0m` and `GG13,UG2`. The remedy for shifted or flattened comma-bearing cards belongs in CSV extraction. The bundle records that direction and does not infer a literal `none` from every empty cell.

The three 1965 observations of 62P/Tsuchinshan 1 carry MPC station 324, Shaho. I used Horizons `COMMAND='DES=62P;CAP<1966;NOFRAG;'` and `CENTER='324@399'` with quantities 1 and 3 at the actual MPC UT dates and projected observed minus computed tangent-plane offsets onto the velocity, dividing by velocity squared. The RA offset includes cos(Dec) and the rates are in arcsec per minute after conversion.

| Plate | JD UT | [Frozen places](bundle_p2_v3/data/horizons_places.csv), min | Live Horizons, min |
|---|---:|---:|---:|
| DA33 | 2438767.18004 | +4.45065 | +4.45073 |
| DA35 | 2438768.22778 | -2.91824 | -2.92718 |
| DA39 | 2438772.36250 | +2.96563 | +2.96176 |
| Median at stated precision | | **+2.97** | **+2.96** |

Rounding the place to five decimals explains the difference. The largest residual is small against the 30 min half-exposure. Reusing the later Xinglong site for these plates would be historically inappropriate. I counted 216 BJ site notes. A prefix alone does not establish a dome.


## 5. Clock and event controls

### Published positions and independent key sets

I counted 15,811 associations for 8,721 distinct MPC lines. The association counts by station are 15,771 at 330, 37 at 334 and three at 324. The live MPC services returned all 57 distinct lines checked for 62P and numbers 111, 167, 171, 201, 433, 598 and 1097 at the pertinent stations. Repeated links of a single observation carry shared errors.

I decoded the observation dates independently. For ZT I rejected a line if its associations could support both A (observation at the reading) and B (half an exposure later), used a strict 36 s tolerance and retained exposures of at least ten minutes. The time residuals below use speed above 0.25 arcsec/min and miss below 30 arcsec. The null shifts were -31, -17, +23 and +41 minutes, conditional on the supplied candidate windows.

| Telescope | A plates | B plates | Largest shifted A | A median, min | B median, min |
|---|---:|---:|---:|---:|---:|
| 09 | 487 | 18 | 75 | +0.251 | +0.264 |
| 10 | 207 | 162 | 9 | -1.788 | -2.196 |
| 11 | 1,054 | 358 | 27 | -1.227 | -1.802 |

I recovered the plate and association counts, qualifying A counts and rounded A medians in all 38 [telescope-years](bundle_p2_v3/outputs/protocol3_by_year.csv). There are 22 passes, one plate-ratio pass with an association exception, ten early regimes, two mixed years and three exceptions. Telescopes 10 and 11 miss the one-minute residual prediction. The N604 boundary keeps N601 to N603 open. The 358 B matches on telescope 11 include 357 early starts and the ambiguous T1293. The first direct A in the new T regime is T1132.

I compared actual keys against [second_count.py](bundle_p2_v3/code/second_count.py).

- Telescopes 10 and 11 have zero A and B symmetric differences. The recount includes `ZT5811T1373002`.
- For telescope 09 I excluded lines already explained at the reading or either half-exposure offset. A second mark at half the duration plus 25 min for exposures up to 45 min, or minus five min beyond that, gives 1,554 files and 4,243 distinct lines. The opening rival adds another half-exposure and gives one file and one line. The file set differences are **0 and 0**. The first set includes `ZT6409SN13002`. The supplied assertion at [checks.py line 413](bundle_p2_v3/code/checks.py) compares counts. I read the main file sets as `published.second_exposures` computed its totals at line 150 and compared them directly with `second_keys` and my independent sets.
- I sorted telescope 09 by integer reading second and filename, required adjacent readings less than 2,400 s apart, both projected coordinate differences below one degree and exposure difference at least 540 s. For a reading difference `ds` and duration difference `dE`, `abs(2*ds - dE) < 120` tests equality of **inferred openings** if the stored values are middles. The alternate test is `abs(ds) < 60`. The ordered pair sets are **938 / 3 / 52** for middle, start and neither, with `symdiff = (0, 0, 0)`. Different-length exposures with a common opening have different physical middles. Among 658 different-field pairs, 361 overlap for stored openings against 16 for stored middles.

### Roles and the new negative controls

In `schema.py` lines 547 to 565 the MPC displacement is relative to the selected clock, adding 480 min for BT and zero for UT. For the two direct evidence categories, the verifier requires zero for a middle, +E/2 for an opening and both -E/2 and +E/2 for a both-ends middle, within 0.6 min. The secondary series has a separate schedule. I also rebuilt the cross-association veto and checked the selected clocks and roles for 2,286 ordinary published cases, eight both-ends cases and 1,323 secondary-series cases. All were supported under the corresponding rules. A schedule inferred from these data is retrospective evidence.

Both jobs detected the five corruptions introduced in `checks.py` lines 124 to 128 against disposable copies. Clearing the SD2800 day failed by 86,400 s. Normalizing the T1930 identity, changing the SD2899 list digest, removing the POSS-I URL and moving DA33 from BT to UT with its physical times each failed at the relevant check. The original copies passed again. These are meaningful tests of the repaired invariants. None tests for the loss of real numbered targets in section 1.

### Atmospheric refraction

I reconstructed the complex quadrupole by dividing the complex projected zenith vector by the sine of the altitude, squaring it and applying the pressure and zenith-distance terms. I combined the 13 ppm floor, 1.4 times the formal error and 4 percent of the model in quadrature, retaining the variance penalty. On a 0.25 deg grid I applied altitude above 8 deg, at least 60 stars, minimum statistic at most 9 and total width within 9 of the minimum below 180 deg. This gives 10,254 usable measurements out of 13,899 timed measurements. Clock votes are conditional on the event used to evaluate the middle.

| Series | BT only | UT only |
|---|---:|---:|
| BJ03 | 1,497 | 1 |
| BJ04 | 1,587 | 25 |
| ZT | 40 | 4,088 |

The ZT decisive acceptance is 4,114 / (4,114 + 372) = 91.7 percent. The denominator for this test differs from unique votes. The frozen 95 percent target failed. On the matched unlabelled sample, BJ has 3,084 BT and 24 UT votes in both counts. ZT has 40 BT votes in both. All three of these sets have zero discordant keys. ZT UT has 4,085 main and 4,086 secondary votes. Its **three** discordant keys are below the verifier allowance of five.

| ZT UT vote | Key | Cause |
|---|---|---|
| Main only | `ZT5710N827001` | Minimum 8.9923 on the quarter-degree grid, 9.0283 on the half-degree grid, across the usability cut. |
| Secondary only | `ZT7209SN1002001` | An ambiguous half-later observation leaves the main event unresolved at clock evaluation. Adding E/2 gives a UT excess of 69.64. Assuming a stored middle gives 0.96. The clock is ultimately withheld. |
| Secondary only | `ZT8009SN2648001` | Same event convention, with 14.22 versus 3.01 across the cut of 9. |

I used the event choices at the time of the clock test, including the provisional choice for SN1002, to isolate the refraction calculation. This is a conditional replication. The projected shear alone cannot determine both the event and the civil date.


## 6. Does the timing result survive?

### Moving bodies and shutter traces

I interpolated the stored asteroid paths, matched the detections left after removing stars, and recomputed the position, orientation, length and magnitude scores. I counted a body once per scan, then deduplicated across scans. The raw comparison takes the reading as a UT opening and adds E/2. The proposed comparison uses the pretest middle in [asteroid_test.csv](bundle_p2_v3/outputs/asteroid_test.csv).

| Ordinary BJ scans | Object-scan matches | Distinct bodies | Scans with matches |
|---|---:|---:|---:|
| 23, raw, exact or +/-15 min | 0 | 0 | 0 |
| 23, proposed exact | 65 | 44 | 18 |
| 23, proposed +/-15 min | 66 | 45 | 18 |
| 19, proposed exact, excluding the full fitted June night | 48 | 41 | 14 |
| 19, proposed +/-15 min, same exclusion | 49 | 42 | 14 |

Fifteen of the 23 searches report a night and 13 are within 20 min of the pretest prediction. DA1885 is a single-object false date about 312 days off. DA3718 is +1,442.5 min prospectively and +2.5 min only after correction. The recorded nights of DA2093, SD1454 and DA4138 lie outside the separate star-motion search windows and remain untested. The asymmetric search design and recurring bodies preclude treating these rows as independent trials.

I fitted Gaussian-blurred shutter intervals to 55 pixel strips on 12 scans, with a second short exposure where indicated and four displaced paths. I recovered the [shutter results](bundle_p2_v3/outputs/shutter_from_pixels.csv). Leaving SN3474 out as development material, the five telescope 09 best offsets are 0, -1, +6, +1 and 0 min. The T-series sum of the middle-minus-start contrasts changes sign from -32.80 before the transition to +16.71 after it. Summing the rounded early cells gives the printed -32.9. Only 10 of 11 test scans beat the side paths. T2249 scores 17.84 on path versus 24.06 off path. SN2339 misses the five-minute limit. These are local profile contrasts. The controls support a change of exposure convention without proving the event of each member of a series.

### Photometry, colour and RR Lyrae

I decoded all eight rows of the [guide FITS](https://casdc.china-vo.org/archive/CAP-PhotometricCatalogs/vars/100010654245248128.fits) at byte 5,760, stride 98, trimming NUL padding. The dates, readings, durations, bands, magnitudes and fit errors agree at receipt precision. All eight belong to the batch. The three SN pairs 14/13, 2772/2771 and 2834/2833 open at 16:06:00, 14:49:48 and 11:19:55 UT respectively on their own nights. SN2833 moves by -35.5 min. DA30 and DA31 each move by -480 min. This demonstrates direct exposure of the [official tutorial](https://nadc.china-vo.org/article/20251208154507) to both conventions.

I compared the eight control IDs in [SD1460](https://casdc.china-vo.org/archive/China-Astronomical-Plates/out/BJ8203SD1460001.out) as strings against [Gaia TAP](https://gea.esac.esa.int/tap-server/tap/) in both releases. The list positions labelled G, r and b reproduce DR2 G, BP and RP to at worst 0.000048 mag. With DR3, median absolute blue and red differences are 0.02079 and 0.01029 mag in that order versus 0.82066 and 0.79021 with the literal band interpretation. The decisive comparison here is to DR2. I would correct the list labels and keep anomalous effective colour response distinct from any proposed hardware cause.

I checked 14,879 unique star-file measurements of 350 sources on 3,969 plates. Dates agree, 13,458 times match literally and 1,421 are blank versus the missing-value sentinel. I independently folded the selected B data with the Gaia DR3 epochs, periods and harmonics. I used the specified approximate heliocentric correction and 60 s time offset, 240 phases, seven amplitudes, 41 mean levels, Student t errors with four degrees of freedom, a wrapped period uncertainty with 0.03 day floor and a 10 percent uniform component. A double-precision implementation reproduced all 578 [tabulated values](bundle_p2_v3/outputs/pulsating_stars_curve.csv) to within 0.005 log units.

| Group | Stars / points / plates | Five-minute grid maximum | Local mean and width, min | Gain over rival at maximum |
|---|---|---:|---:|---:|
| BJ | 206 / 6,645 / 1,514 | -500 | -499.50 +/- 9.77 | 204.99 over UT |
| ZT | 97 / 1,267 / 997 | +25 | +27.55 +/- 23.60 | 48.68 over BT |

The BJ peak gains only 2.00 over -480 min. ZT fails the 20 min and 50 log-unit targets. Both brightness scrambles exceed the predicted one-fifth ceiling, 29.4 against 125.5 and 17.7 against 34.1. In a separate joint comparison on 29 common stars and 665 points, the two-clock/event assignment gains 169.042 over treating every reading as a UT opening. Twenty-six stars improve. The widths are local to a +/-120 min window. Long-baseline period evolution, plate zero points, exposure averaging and shared scans limit a literal timing interpretation.

The ledger contains 42 held, 18 missed and 12 untested entries, classified as 56 prospective, 15 mixed and one question. Protocol 3 already knew the first 19 percent MPC trend. Protocol 6 followed inspection of about 7,700 colour terms. Local sidecar digests establish internal continuity, without independent time attestation. My review uses the frozen measurements, targeted public counterparts and independent recalculations. I did not rescan all negatives, reread all original envelopes, integrate every orbit anew or carry out the incomplete all-field experiment.


## 7. Live Gate V0

**Provisional negative screen.** I found zero competing public diagnoses of these Chinese time conventions or the list colour exchange in the material searched. I counted overlap by affected release, series and fault. Earlier work clearly has priority for related dating methods and for corrections at other archives.

I refetched all 24 distinct [page receipts](bundle_p2_v3/receipts/pages.csv) from 23:43:41 to 23:44:07 UTC on 28 December 2026. All returned HTTP 200. Seventeen were byte-identical. The seven changed responses were the site index, the main commit API, three pull-request responses and both NADC HTML pages. I screened current contents. The [hunt response](https://skydex.org/hunts.txt?id=misdated-historical-images) was 6,461 bytes, SHA-256 `e916ac5e6eca7bf9c68bb6888be2f309d2153f6259cdfd5b6a304087dcec3c4f`. Its ten submission URLs equal the ten in the receipts and all ten appear in [the gate report](bundle_p2_v3/GATE_V0_REPORT.md) and the schema requirements.

| Hunt entries checked | Target overlap |
|---|---|
| [Seven cameras](https://skydex.org/seven-plate-cameras-wrong-times.md), [POSS-II](https://skydex.org/poss2-plate-dates-and-times.md), [POSS-I blue](https://skydex.org/poss1-blue-plate-timestamp-audit.md) | 0 |
| [Harvard](https://skydex.org/harvard-plate-dates-and-times.md), [Harvard FA](https://skydex.org/harvard-fa-plate-times-1949-1954.md), [Victoria](https://skydex.org/victoria-plate-spectra-dates-and-times.md) | 0 |
| [Lunar photographs](https://skydex.org/early-moon-photographs-wrong-dates.md), [Tartu Juno](https://skydex.org/tartu-juno-plate-1995-midpoint.md), [HDAP Heidelberg](https://skydex.org/hdap-heidelberg-catalogue-timing-audit.md), [APPLAUSE](https://skydex.org/applause-plate-archive-wrong-times.md) | 0 |

I checked the [index](https://skydex.org/llms.txt), the open PR and newest 200 PRs across states. I streamed [SkyDex commit 4a9f1438](https://github.com/macrogrants/skydex/tree/4a9f14384ea4b8a62eab0354144399c925490416), screening 5,841 Markdown files and 10,272 CSV files under `findings/code/` by release, field, plate and site terms. Nine files with keyword hits yielded no competing diagnosis. I repeated 26 structured [searches](bundle_p2_v3/receipts/searches.csv), including both quoted Zenodo DOIs. I checked 97 returned records before deduplication, 41 Zenodo, 13 DataCite, 30 Crossref, two arXiv and 11 GitHub. I supplemented these with targeted English and Chinese web searches. The remaining 14 ranked web queries are not claimed as identical replays.

I checked the [NADC notice](https://nadc.china-vo.org/article/20240319110129), [guide](https://nadc.china-vo.org/article/20251208154507), [Shang et al.](https://www.raa-journal.org/issues/all/2024/v24n5/202405/P020240523544807767403.pdf), [Ma et al.](https://arxiv.org/abs/2507.10270), [Yu et al.](https://arxiv.org/abs/2510.08643) and [Bloom's paper source](https://github.com/profjsb/blinddate/blob/main/paper/blinddate.tex). [Xu et al., arXiv:2604.04714](https://arxiv.org/abs/2604.04714) discuss astrometric registration and substituting an approximate 1950 epoch for 237 plates lacking epochs. This addresses missing years, a different issue from mixed clocks and shutter events. Xu is cited in the gate narrative. It is an additional literature check outside the 24 page receipts and is not enforced by `schema.py`. I checked the paper separately. These results cannot establish exhaustive priority, exclude private reports or show archive endorsement.

## 8. Custody and cold reproduction

### Independent file census

I reconstructed the sorted manifest bytes from regular files, relative paths, two ASCII spaces and LF, then compared the manifest itself to each externally supplied pin. I repeated the walks after the jobs. I found zero extra or missing files, caches, alternate data streams, multiply linked files, reparse points or case collisions. File identifiers, sizes, digests and modification times and directory identifiers and modification times agreed with the initial inventory across all three originals. This establishes unchanged observed state and content relative to the pins. It cannot attest to activity before the first observation.

| Original | Payloads + manifest | Bytes | SHA-256 of SHA256SUMS.txt |
|---|---:|---:|---|
| [v1](bundle_p2/SHA256SUMS.txt) | 371 + 1 = 372 | 67,836,518 | `40fc040e0428ba5ce0f02faa35b6067bae8afd6b959eceae28d8ab3acced7868` |
| [v2](bundle_p2_v2/SHA256SUMS.txt) | 375 + 1 = 376 | 69,736,361 | `07e6f707e19235e1ec93ba891c61317f122dfd9d4e5b862e11c77bc67b65afa1` |
| [v3](bundle_p2_v3/SHA256SUMS.txt) | 377 + 1 = 378 | 69,774,114 | `85e68718b825455ef07058f62a4f5fbafd54ef9e282cca52af3a9dc7c6a42139` |

The [entry point](bundle_p2_v3/verify_offline.py) independently hashes to `87be1b0c87596eb5a6e043aedebe3ef5dc2defd40862cc5303d6884b2b4734ff`. Target size is **66.542 MiB** including the manifest. All 170 non-NPZ files decoded as UTF-8. No U+2013 or U+2014 occurred. All five JSON files passed strict parsing with non-finite constants and duplicate keys rejected and finite-number serialization. `revision = 3`, `published = false` and `certified = false`. The 208 NPZ files are binary.

All 49 protocol files agree across all three trees. All 27 digest entries in 18 sidecars verified. All seven SVGs, 221 data files and 51 provenance files match v2 byte for byte. There are 21 analysis and verification Python modules and nine receipts. The only paths added since v2 are the SD2899 and T1930 receipts. No predecessor or target was edited or resealed.

### Suspended-start outer Win32 Job Objects

For each run I staged a separate verified copy and empty private temporary directory. I used 64-bit Windows CPython 3.12.0, NumPy 2.3.5 and SciPy 1.18.0, with `OPENBLAS_NUM_THREADS=1`. The invocation in each copy was

```text
python -I -B verify_offline.py --pin 85e68718b825455ef07058f62a4f5fbafd54ef9e282cca52af3a9dc7c6a42139
```

I created a fresh unnamed outer Job Object, started Python with `CREATE_SUSPENDED`, assigned the process to the job and confirmed one process active before resuming the primary thread. I polled `JobObjectBasicAccountingInformation` with a 25 ms sleep until `ActiveProcesses == 0`. Only then did I read `JobObjectExtendedLimitInformation.PeakJobMemoryUsed` and the exit code. This measures the process tree through drain. The second launch followed the first drain and copy check. Cold here means fresh processes, inputs and work directories. The OS file cache was left alone.

| Observation | Cold 1 | Cold 2 |
|---|---:|---:|
| Root PID | 41644 | 47784 |
| Start UTC, 28 Dec 2026 | 23:42:38.880 | 23:56:29.482 |
| Drained UTC | 28 Dec 23:56:24.861 | 29 Dec 00:07:00.550 |
| Elapsed to drain, seconds | 825.978 | 631.066 |
| Accounting polls | 32,091 | 24,549 |
| Total / active at drain | 3 / 0 | 3 / 0 |
| Peak job bytes | 359,346,176 | 359,034,880 |
| Peak MiB, limit 400.0 | 342.699 | 342.402 |
| Exit code / stderr bytes | 0 / 0 | 0 / 0 |
| Inner suite | 171/171 PASS | 171/171 PASS |
| Remaining temporary entries | 0 | 0 |

Each stdout contained 18,301 bytes, one initial manifest pass and 171 suite passes. The only line differences were elapsed seconds. Raw stdout SHA-256 values were `26fa8170bcd119691a14c5dd6e4fc242025230e7cfa5f5024759426b5ec520ee` and `d242c4aa25dd5251e63d55a6dafade0fa8ef1b32ea1446d5dbcbb28d97d3247e`. The private verifier repeated 164 stellar shear fits, 100 whole and quarter colour fits, 53 complete epoch lists, truncated-list consistency and 33 asteroid searches, as well as the product, role, damage and protocol checks.

**Sealed == Cold 1 == Cold 2 on 378/378 paths.** I distinguished preservation of staged files from actual regeneration. In two further scratch trees, one per cold copy, I staged only the 352 frozen payloads, excluding the manifest and all 25 products. I called `build.main`, `figure.main` and `make_docs.make` to generate 11 CSVs, the numbers JSON, seven SVGs, five Markdown documents and the verdict JSON from absent paths. Each recomputed manifest matched in memory before I copied the unchanged manifest into the scratch comparison tree. After both jobs drained I compared the complete path sets and file bytes directly across the seal, two cold copies and two reconstructed trees. No differences. The separate builds are outside the reported job measurements. The original observation and provenance inputs remain frozen inputs.

## 9. Minimal reproduction of the blocking difference

I ran the following standard-library calculation from a scratch copy of the v3 root. It reads two frozen CSVs and imports no bundle code. It prints pairs, linked files, linked pairs, partial files and wholly unlinked files. The first two lines are `10681 4068 6912 953 1880` and `10183 4027 6694 890 1726`. The last line gives 218 and the section 1 checksum. The five-character decoding here is scoped to the numbered records in this release.

```python
import csv, hashlib, re
from pathlib import Path

def read(name):
    with (Path("data") / name).open(encoding="utf-8", newline="") as stream:
        yield from csv.DictReader(stream)

raw, selected, links = set(), set(), set()
for p in read("plates.csv"):
    f, s = p["filename"], p["object"]
    for m in re.finditer(r"\(([0-9]+)\)", s):
        key = (f, int(m[1]))
        raw.add(key)
        if "Degree" not in s and (m.start() == 0 or re.match(r"[\s,;/+&]", s[m.start()-1])):
            selected.add(key)

alphabet = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
for r in read("published_positions.csv"):
    code = r["mpc_record"][:5].strip()
    if r["orbit_ra_deg"] and re.fullmatch(r"[A-Za-z0-9][0-9]{4}", code):
        links.add((r["filename"], alphabet.index(code[0])*10000 + int(code[1:])))

files = lambda keys: {f for f, n in keys}
for keys in (raw, selected):
    hit = keys & links
    partial = files(hit) & files(keys - links)
    print(len(keys), len(files(hit)), len(hit), len(partial), len(files(keys) - files(hit)))
lost = sorted((raw - selected) & links)
print(len(lost), hashlib.sha256("".join(f"{f},{n}\n" for f,n in lost).encode("ascii")).hexdigest())
```

## 10. Grade and disposition

**Falsifiable timing claim.** On genuinely held-out ordinary Beijing scans, converting the clock before adding half the exposure should give more moving-object recoveries than interpreting the unlabelled reading as a UT opening. On late Purple Mountain asteroid series, trail centres should fall nearer the stored reading than half an exposure later. Independent shutter logs or an unbiased series of new reductions favouring the uniform UT-opening model on those same regimes would overturn this interpretation.

**Impact and maturity.** S and [INFRA] follow from the changed time reference used by both astrometry and photometry. The benchmark is the Scale's Stripe 82 / MPC 705 case. A reusable catalogue alone would support A. Here the different readings change recoverable moving bodies, paired-camera coherence and joint phases in the public data. Complementary epochs, quantitative rivals, nulls and local reproduction support E2 for the timing claim. A new review of the same observations does not confer E3. That would require a separately documented external replication or a verified archive correction at the stated scope.

For the submitted product, excluding a known target changes whether its plate appears tested, partial or untested. This is precisely the identity safeguard left open in R2. The real omissions and incompatible counts prevent the full claim from passing E2. Successful replay shows that the discrepancy is reproducible.

**Bounded corrections for a successor**

1. Keep the three seals intact. Derive a single numbered-target census and every printed total from the same file-number keys. Retain the raw text and distinguish confirmed targets, field annotations and ambiguous tokens. Include Eros, T872, N78 and SN1577 as positive controls and DA2194 as a negative control. Check which keys changed, including the 218 missing links. A raw-token residual statistic is acceptable if explicitly labelled as such, with genuine coverage left open wherever classification is unresolved.
2. Keep the MPC residual subset separate from independent field tests. Show untested numbers on partially linked plates as well as wholly unlinked plates. Retain the T1930 warning and withheld time. R2 permits explicit delimitation. A new orbit survey of every plate is unnecessary for that route.
3. Put the literal SD2899 filenames and both numeric join units in the receipt and columns documentation as claimed. Generate the repair summary from the same values as the detailed report. Verify the corrected measurements and text, refresh the priority screen and repeat both drained checks under new external pins.

The timing result merits preservation. Revision 3 remains unpublished and uncertified.

VERDICT: ASTRA_NEEDS_FIX
