# Protocol 2: which clock is stored in START_O

Written on 28 December 2026, before the refraction clock had been run on any plate of Xinglong (BJ) or Purple Mountain (ZT). It was developed on the plates in `dev_list.json` (Shanghai, Yunnan and Qingdao). No plate image has been opened for asteroids so far.

## A. Star time from refraction (blind to the recorded date and time)
- The air lifts every star towards the zenith by about 58 arcsec times tan z. Across a plate this squeezes the field along the vertical by about 2.8e-4 times tan^2 z. Size and direction of the squeeze give the direction of the zenith, and with the known position of the field the sidereal time in the middle of the exposure.
- Input: the star list of the plate (pixel positions and Gaia positions), the latitude of the observatory. Program: `refr.py` (`measure`) and `hclock.py` (`blind`, `chi2`), both frozen with this text. The year of the plate enters only to move the stars by their proper motions (a year has no effect worth mentioning).
- Constants fixed on the development plates: refraction per observatory from its height, 1.3e-5 systematic error per component, 4 per cent of the predicted squeeze, formal errors times 1.4.
- Usable plate: at least 60 stars, smallest chi2 below 9, allowed range of star time narrower than 180 degrees.
- A clock is **accepted** by a plate if its chi2 is less than 9 above the best, **rejected** if it is 25 or more above (5 sigma), otherwise undecided.
- What it cannot do: tell one date from the next (4 minutes of star time per day).

## B. Clocks that are tried for START_O
UT; Beijing time (UT + 8 h); Beijing time on a 12-hour dial (evening hours without + 12); local sidereal time at the observatory; Chinese summer time (UT + 9 h) only inside its official dates 1986 to 1991. The middle of the exposure is START_O + EXP_O / 2.

## C. Decision for each plate
1. A block is one telescope with one series of plate names in one year (for Yunnan and Qingdao one night). Its clock is the one that at least 80 per cent of its deciding plates accept, and that keeps the Sun below the horizon and the field above it.
2. Plate **confirmed**: its own star time accepts the clock of the block and rejects UT. **Provisional**: usable star time that does not decide, or no usable star time, with the block decided. A plate that rejects the clock of its block and accepts exactly one other clock gets that one and is listed as an exception. A plate that rejects all clocks is listed as unexplained, without a corrected time.
3. A plate **passes** if its star time accepts UT. Passing plates are listed as well.

## D. Predictions for plates not yet looked at
1. Xinglong 60/90 cm Schmidt (BJ..03) and 40 cm (BJ..04): at least 95 per cent of the usable plates that decide accept Beijing time. At least 90 per cent of the plates that accept exactly one of UT and Beijing time accept Beijing time only.
2. Purple Mountain (ZT): at least 95 per cent of the deciding plates accept UT, at least 90 per cent of the plates that accept exactly one accept UT only.
3. Xinglong plates that the Sun and horizon test puts in UT (May and June 1965, 11 July 1975 DAP7, 8, 10, 11, 1978 DA1506, 1507, 1571, 1572, 1607, 1608, 27 to 29 May 1979 DA1904, 1905, 1906, 1909): all usable ones accept UT, and none accepts only Beijing time.
4. Shanghai, plates not in the development list: V series 1962 to 1990 UT, S series 1986 to 1991 sidereal time, 1.56 m telescope sidereal time, G series 1960 to 1964 Beijing time, each at least 90 per cent of the plates that accept exactly one clock.

## E. Published asteroid positions
Positions measured on these plates were published through the Minor Planet Center (stations 330, 327, 337, 286, 334), with UT to 0.0001 or 0.00001 day. A published position belongs to a plate if it lies inside the plate and within 36 hours of its recorded date. The published time is compared with the middle of the exposure under each clock. Match: within 3 minutes. Chance rate: the same count with all plates moved by 1, 2, 3, 5, 7 and 11 hours.

## F. Asteroids on the images
- Plates are drawn by hash from those with ecliptic latitude below 8 degrees and exposures of 10 to 90 minutes, in four groups: Xinglong 60/90 cm, Xinglong 40 cm, Shanghai 40 cm, Purple Mountain as control. Sampling may use the number of bright asteroids expected under UT and under Beijing time together, never which of the two fits.
- Search over all nights of at least 2 years around a moment moved by a random amount from the recorded one. Score as in Bloom (2026), own implementation.
- A date and time is reported only if at least one asteroid matches, the best night leads every other by at least 4 in log-likelihood, and the score is at least as high as that of all 15 scrambled lists.
- Prediction: at least 80 per cent of the drawn Xinglong and Shanghai plates that report give the corrected time within 20 minutes, none gives the recorded time read as UT, and the control plates give the recorded time.
