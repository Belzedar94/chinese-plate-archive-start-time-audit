# Protocol 5: pulsating stars as a clock, and what the wrong times do to the published light curves

Written on 28 December 2026 before any light curve of a pulsating star from these plates had been opened. One light curve had been looked at to learn the format (a supergiant in M31, source 368598530045220096), and one table of a single plate.

## Why
The archive has a second data release, "Photometric Catalogs of Single-exposure Plates and Variable Candidates", DOI 10.12149/103032, described in arXiv:2507.10270. It holds light curves of about 2.8 million variable candidates. Each point carries `observation date` and `exposure start`, copied from the plate records without a time system. An RR Lyrae star runs through its light curve in about half a day, so its brightness is a clock that has nothing to do with refraction or asteroids.

## Stars (chosen without any brightness from the plates)
- RR Lyrae stars of type RRab in Gaia DR3 (VizieR I/358/vrrlyr), mean G below 14.8, range in G above 0.5 mag, declination above -40 degrees.
- Error of the Gaia period, carried back to 1984 (11,500 days), below 3 hours.
- At least 6 plates of Xinglong, or at least 6 plates of Purple Mountain, with date, start time, position and an exposure of at most 65 min, and the star within 95 per cent of the half width of the field.
- Light curve: file `vars/<Gaia source id>` of the release. Stars without a file are left out and counted.

## Points
- Band B, brightness `MAG_CORR`, `FIT SIGMA` at most 0.4 mag, one point per plate.
- Xinglong: all plates without a label, except the 18 with a cause of their own (SD2735 to 2740, SD2774 to 2784, SD2800).
- Purple Mountain: series SN, series T from 2 April 1957, series N from plate N604.
- A star counts for a group if it has at least 5 points there.

## Model
- Shape of the light curve: the G light curve of the same star from its Gaia Fourier numbers (R21, phi21, R31, phi31, missing third term taken as zero), brightest at the Gaia epoch, Gaia period. Range on the plates: 0.8 to 2.0 times the range in G, mean brightness free.
- Error of a point: `FIT SIGMA` and 0.10 mag together, Student distribution with 4 degrees of freedom.
- Each star may be early or late by an amount of its own (error of the Gaia period, real changes of the period): normal with the error of the period carried to the mean date of its plates, and 0.03 days, added in squares. One star in ten may be off by anything.
- Time of a point: DATE_O and START_O read as universal time, plus the shift that is tested, plus the light travel time to the Sun, plus 60 s for the time scale. For Xinglong half the exposure is added. For Purple Mountain it is not added (START_O taken as the middle).
- One common shift for all stars of a group, from -12 to +12 hours in steps of 5 minutes. The sum of the log likelihoods over all stars decides.

## Predictions
1. Xinglong: the best common shift lies within 20 minutes of -480 minutes (Beijing time) and beats a shift of zero (universal time) by at least 50 in ln L.
2. Purple Mountain: the best common shift lies within 20 minutes of zero and beats -480 minutes by at least 50 in ln L.
3. With the brightnesses of each star exchanged at random between its plates (10 trials per group), no shift stands out: the best value stays below one fifth of the true one, both counted from the mean over all shifts.
4. Effect on the published light curves: for stars with at least 4 points from each of the two observatories, all points of a star together, one delay per star as above. The corrected times (Xinglong minus 480 minutes) beat the times as published (all read as universal time, start plus half the exposure) in the sum of ln L by at least 30, and on at least 70 per cent of these stars.

The result is reported whatever it is. Shanghai has too few bright stars on enough plates. A test there would be an extra without a prediction.
