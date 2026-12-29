# Protocol 1: star motions and star colours on every plate of the Chinese plate archive

Written on 28 December 2026 before any fitted date or colour was compared with the records of the whole archive. Three plates had been used to test that the program runs (BJ8303SD1714001, SH6201V62020001, YN8105279001).

## Data
- Archive: "Digitized Data of China Astronomical Plates: Image and Astrometric Catalog", DOI 10.12149/100742, 15,696 plates, served by the National Astronomical Data Center (China-VO).
- For every plate the archive gives a star list (`.out`): pixel position, brightness on the plate, and the Gaia DR2 star it was matched to with position, proper motion and G, BP, RP.

## Year from star motions
- For each plate: pixel positions, transformed by a third-order polynomial with terms for brightness and colour, must match the Gaia positions moved to the year of the plate. The year is the only other unknown (`code/pmfit.py`). The program does not read the date in the file.
- The same fit is made on the four quarters of each plate that hold at least 400 stars.
- The errors are calibrated on the whole archive: robust scatter of (fitted year minus recorded year) in units of the formal error, for each telescope.
- **A plate is flagged** if the fitted year differs from the recorded one by more than 1 year and more than 4 calibrated errors, and at least two quarters (or, with fewer than 3 usable quarters, a second fit with a second-order polynomial) differ in the same direction by more than 2 of their own calibrated errors.

## Filter from star colours
- For each plate the brightness on the plate is a smooth function of G plus k times (BP minus RP). k is large for blue plates, near zero for visual ones and negative for red ones.
- The range of k for each kind of emulsion and filter is taken from the plates themselves (median and robust scatter of each recorded combination with at least 20 plates).
- **A plate is flagged** if its k lies more than 5 calibrated errors outside the range of its recorded combination and inside the range of another one, with at least 100 stars. Plates with 40 to 99 stars are called uncertain. Fewer than 40: no answer.

## Expectations written down before
1. At least 95 of 100 plates with a usable fit agree with their recorded year within 1 year or 4 errors.
2. The pairs of plates whose file name and date disagree in the year (92 plates) contain at least 20 real errors, and the star motions decide which of the two years is right wherever they differ by 2 years or more.
3. Fewer than 1 in 100 flagged plates among those with a formal error below 0.3 years will turn out to be right after all when the envelope is read.
