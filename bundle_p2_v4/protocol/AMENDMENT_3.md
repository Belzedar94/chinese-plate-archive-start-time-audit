# Amendment 3

Written on 28 December 2026, 12:30 UTC, with about 5,700 of 15,696 star lists measured. All of this was decided after seeing results.

1. **Labels.** 164 plates carry the clock in front of the time, for example `(ST)18:33:00` or `(bj)5:02:30`. My first program had skipped them. They are used as a control for the refraction clock, because there the archive itself names the clock. The other 13,800 times have no label.
2. **Night of 3 May 1986, Xinglong SD2735 to SD2740.** Refraction gave +4.0, +4.3 and +3.8 h on three plates before the envelopes were opened. The envelopes then showed the reason (15h written for 3h, read as universal time by the archive). All six plates get +4 h.
3. **Night of 2 June 1986, Xinglong SD2774 to SD2784.** The correction is the mean of the two plates with asteroids (SD2776 and SD2777). The refraction of the other plates of the night is the check.
4. **Dates after midnight.** The test with the plate numbers (`dates.py`) was changed after its first use: single evening plates and single contradictions gave false alarms (the envelope of SD1582 shows the archive to be right). A run of plates now needs at least four contradictions. The dates found this way are called likely and are counted apart. They are not part of the headline.
5. **Start or middle on single plates.** Where every published position of a plate agrees with one reading only, this overrides the rule for its series (18 plates of telescope 09 and plate T1293).
6. **Image tests.** The first three plates of protocol 4 on the 40 cm astrograph may not report. Their fields are large and the exposures short, so few asteroids are bright enough. They are counted as they come out.
7. **Sun and horizon.** On Xinglong, Yunnan and Qingdao plates whose block is not decided and that have no usable star time, the clock is taken from the Sun and the horizon if only one of universal time and Beijing time is possible. They are marked with this reason.
