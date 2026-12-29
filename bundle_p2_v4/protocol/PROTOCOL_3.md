# Protocol 3: start or middle of the exposure at Purple Mountain

Written on 28 December 2026. **What was already known when this was written:** the comparison of protocol 2, part E, with the first 19 per cent of the Minor Planet Center file. It showed that published times of Purple Mountain equal START_O itself on most plates since 1957, and START_O plus half the exposure on plates up to 1956. The archive describes START_O as "Beginning time of the first observation". No orbit had been compared with any of these positions.

## Question
Is the published time (and with it START_O since 1957) the true middle of the exposure, or did the publication repeat the same mistake?

## Test with orbits
- For every published position on a plate of Purple Mountain before 1990: own orbits (all planets, DE440, start values from JPL) give the place of the asteroid at the published time as seen from Purple Mountain. The part of the difference along the motion, divided by the speed, is the time error of the position. Only asteroids that move faster than 0.25 arcsec per minute and lie within 30 arcsec of the prediction are used.
- Groups: A, published time equals START_O within 0.6 min (EXP_O at least 10 min). B, published time equals START_O + EXP_O / 2 within 0.6 min and not START_O.
- Expectation if the published times are right: the median time error is within 1 minute of zero in both groups. If START_O in group A were the true start and the publication wrong, the median of group A would be at plus half the exposure (typically + 10 min).
- Decision: START_O is called the middle of the exposure for a telescope and year if the median time error of group A is nearer to zero than to EXP_O / 2 by more than 5 standard errors, and group A outnumbers group B by at least 10 to 1.

## Test with the double camera (telescope 09)
Two plates taken at the same time in the two tubes have different exposures (30 and 60 min). If START_O is the middle, START_O minus EXP_O / 2 agrees within 1 minute for the two. If it is the start, START_O itself agrees. The count of pairs (same field within 1 degree, START_O within 40 min) decides.

## Test with the object names
Where OBJECT names a numbered asteroid, the orbit must put it inside the plate at the recorded date. If it lies more than 1 degree outside the plate, the plate is listed as suspicious in date or place.

## The night of the change
For each telescope the last plate that fits only B and the first that fits only A give the change of convention.
