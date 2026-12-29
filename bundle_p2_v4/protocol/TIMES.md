# When the frozen files were written

The texts of amendment 1, protocol 4 and amendment 2 name times that I had estimated: 12:10, 12:20 and 12:15 UTC. The files themselves are up to 11 minutes older than that. The list in `file_times.txt` holds the times of the hash files on the disk and is the one to use. The order is the same, and no result depends on the difference:

- protocol 4 was written at 12:09:23, the first image of its list (SD2800) was read by the program after 12:18
- amendment 2 was written at 12:13:17, the new queue with the plates of Purple Mountain started after that
- these times come from the clock of one computer. Nobody outside has confirmed them.
- the cutting program for test 8 (`strips.py`, not frozen) was repaired at 15:58 UTC, 4 minutes after amendment 10 and after a first run on three scans had been seen. `RED_TEAM_AUDIT.md` says what that run gave. The test `shutter.py` is unchanged since 15:54:10.
