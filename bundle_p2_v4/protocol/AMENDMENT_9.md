# Amendment 9

Written on 28 December 2026 (time in `file_times.txt`) after a reviewer without our notes had counted the tables again. The reviewer confirmed the clocks and the middle on telescopes 09, 10 and 11 as groups, and found faults on single plates and in the text. Points 1 to 5 were decided with the numbers in sight. Points 6 and 7 are tests on scans that nobody here has looked at.

## Rules that change

1. **Start readings against the series.** A published time at START_O + half the exposure can also be the end of the asteroid's line on a plate whose START_O is the middle. So on a plate whose series holds the middle, such a match alone no longer makes a "start". If the same plate also has a time at START_O - half the exposure, both ends of the line were measured and START_O is the middle. If not, start or middle stays open.
2. **Second exposures.** On telescope 09 most published times lie at START_O + half the exposure + 25 minutes on the shorter plate of a pair (45 minutes or less) and at START_O + half the exposure - 5 minutes on the longer one. We explain this by a second exposure of 10 minutes on the shorter plate, 20 minutes after the first one, which ends together with the longer plate. On two scans that had been used before (ZT8409SN3434001 and ZT8409SN3474001) we looked and saw both marks: a line of 30 minutes whose middle is START_O, and a short mark 37 to 40 minutes later. If START_O were the start, the same habit would put the time at START_O + exposure + 25 or - 5. A position that fits the second exposure and no plate at START_O itself counts as a published position that shows the middle, if test 6 holds.
3. **All observatories.** The rule for published positions had been used for Purple Mountain only. It now holds for all. The times of the comet plates of Qingdao and Xinglong are checked with JPL Horizons before they are used. Plates of the Qingdao comet series (73f and Ha) without a position of their own are "start or middle open".
4. **Sun and horizon.** "Shown on the plate" needs a corrected time with the Sun down and the field above the horizon.
5. **Exchanged neighbours in the filter table.** The exchange of the times is used only if it lowers the sum of the two refraction values by 9 or more and both plates then accept their time. Otherwise only filter and emulsion count as exchanged and the time stays open.

## Test 6: lines on scans of telescope 09

Six scans, drawn by the SHA-256 of "trail " + file name (`draw_9.json`): the first four of the list `short` and the first two of the list `long`. A scan that cannot be read or matched with the stars is replaced by the next one of its list, and this is said. Program: `trails.py`, frozen with this text. Its limits were set on the six scans of Purple Mountain that had been used before.

Predictions:

- 6a. On every scan with at least two lines the middle of the line lies nearer to START_O than to START_O + half the exposure, and the median over the scans lies within 4 minutes of START_O.
- 6b. On the short plates at least half of the asteroids with a line show the second mark. On the long plates at most one in ten shows a mark at that place.
- 6c. At places moved by 5 arcmin fewer than 3 per cent show a line.

## Test 7: telescopes 10 and 11 around the change

Ten scans: the three of `N_before`, the first four of `N_after`, the first three of `T_before`. The date is taken from the archive. The program looks for the minute at which the known asteroids fit best, from 30 minutes before START_O to 30 minutes after START_O + half the exposure. A plate counts if at least two asteroids match and the score is higher than with all 15 scrambled lists.

Predictions:

- 7a. Before the change the found minute lies nearer to START_O + half the exposure, after it nearer to START_O, as weighted means of the two groups.
- 7b. The two weighted means, in units of half an exposure, differ by at least 3 times their joint error.

If 7a fails for telescope 10 after the change, its plates without a position of their own lose the word "middle".
