# Protocol 6: filter and emulsion from the stars

Written on 28 December 2026 (time in `file_times.txt`).

**What had been seen before this was written.** The colour terms of about 7,700 plates, sorted by recorded filter, and the list of plates that stand out. The limits below were set where the histograms have gaps. So the list itself is not blind. The checks named under "Predictions" had not been done.

**Why a second look.** The first colour test of this work (part of protocol 1, no result) had read the two Gaia colours of the archive's star lists by their column names. The names are exchanged: `phot_r_mean_mag` holds the blue and `phot_b_mean_mag` the red brightness. So only about 1 star in 100 had been used. With the right columns every plate has thousands of stars.

**Method.** `colour.py`, idea from Color Blind Date++ (Bloom 2026), own program. Brightness on the plate = smooth function of G + k (BP - RP). k is measured on the brighter three quarters of the stars.

**Which plates.** Xinglong 60/90 cm telescope. It is the only one with filters of all kinds and a filter and emulsion in nearly every record. Classes by the record: blue (GG13 or GG385 on an O emulsion), yellow (GG11 or GG14 on a D emulsion), ultraviolet (UG2 on an O emulsion).

**Rule.** At least 400 stars. The record is called wrong if

- recorded blue and k below 0.80, or k above 1.90
- recorded yellow and k above 0.80
- recorded ultraviolet and k below 1.30 (from 1.30 to 1.90 nothing is claimed: crowded fields in the Milky Way lie there)

and if all four quarters of the plate, each measured by itself with at least 100 stars, lie on the same side of the limit (for the ultraviolet limits a quarter may miss by 0.15).

**Groups.** (a) copied records SD1454 to SD1458, (b) neighbours with exchanged records, (c) whole stretches of a night with k from 0.55 to 0.75, between blue and yellow, (d) single plates.

**Predictions**

1. At least 95 per cent of the flagged plates pass the test of the four quarters.
2. Stretch of 21/22 January 1983: all plates from 22:50 to 02:59 fail, all plates before (nights of 19 to 21 January) and after (from 03:19, and 23 January) pass. Stretch of 11/12 September 1980: all from 23:05 to 02:19 fail, those from 20:22 to 22:21 pass.
3. The envelopes of these two stretches, where they exist, say 103a-O and GG13 like the archive. The mistake was made at the telescope, with a box of plates of another emulsion, and not by the archive. (Known before: the envelope of SD1728 says so.)
4. Exchanged neighbours (SD875 and SD876, SD877 and SD878, SD629 and SD630, SD2854 and SD2855, SD1642 and SD1643): with the record of the other plate the sum of the refraction chi2 of the two scans is lower by more than 9 than with their own records on every pair for which the two star times differ by more than half an hour.
5. In the 79 plates of this telescope that have a class and whose star lists are not yet read, at most 4 are flagged.
