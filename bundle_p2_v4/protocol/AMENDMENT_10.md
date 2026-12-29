# Amendment 10

Written on 28 December 2026 (time in `file_times.txt`), before the pixels of the scans named below were looked at.

**What happened with test 6.** On the drawn short plates the line and the short mark of slow asteroids run into one spot. The program of amendment 9 took such a spot for one line. On SN2912 the median of two spots lies nearer to the reading "start", and on the four short plates only 4 of 11 lines show a separate mark. So predictions 6a and 6b are missed. By rule 2 of amendment 9 the positions on second exposures do not count as evidence on the plate itself. Three scans could not be matched with the stars (SN3120, SN2867, SN2809).

**New test 8.** It uses pixels and not a list of spots. The brightness along the path of each asteroid is a record of the open shutter. For every plate the profiles of all asteroids with a published position and an orbit are compared with a line of the recorded length whose middle lies d minutes after START_O, d from -40 to +60. On short plates of telescope 09 (45 minutes or less) a second exposure of 10 minutes after a pause of 20 is part of the line. Program: `shutter.py`, frozen with this text. It was written and tried on one scan, ZT8409SN3474001, which had been looked at before (d = +1, ln L of the middle 119 above the start). That scan does not count.

Scans:

- telescope 09, short: ZT7209SN1034001, ZT6609SN595001, ZT8209SN3096001 (the rest of the list `short` of `draw_9.json`)
- telescope 09, long: ZT7909SN2339001, ZT8109SN2893001 (the next of the list `long`; reserve ZT8309SN3125001)
- telescope 11, 20 minutes, at least three known asteroids, order by the SHA-256 of "trail " + name (`draw_10.json`): before the change the first three of `T_before`, after it the first three of `T_after`, the next ones as reserve.

A plate counts if at least three strips could be cut out. A scan that cannot be read or matched is replaced by the next of its list.

Predictions:

- 8a. On every scan of telescope 09 the best middle lies within 5 minutes of START_O, and ln L of the middle (best within 4 minutes of START_O) is at least 4 above the start (best within 4 minutes of START_O + half the exposure).
- 8b. On every short scan the second exposure raises ln L by at least 4. On the long ones a second exposure after the end does not raise it.
- 8c. Telescope 11: the sum of ln L (middle minus start) is below -4 before the change and above +4 after it.
- 8d. On every scan ln L on the path is higher than on four paths 14 and 26 arcsec beside it.

If 8a and 8b hold, positions that fit the second exposure count as published positions that show the middle on the plate itself. If not, these plates stay "by its series".
