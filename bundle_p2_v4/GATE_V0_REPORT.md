# Gate V0: has anyone reported this before?

**Outcome (provisional negative screen, 29 December 2026 UTC):** No earlier public report diagnosing the mixed clocks, exposure-midpoint convention in `START_O`, or swapped `phot_r_mean_mag`/`phot_b_mean_mag` star-list columns of the Chinese plate archive (`10.12149/100742` & `10.12149/103032`) was located in the scope searched.

Live passes on 28 December 2026 (10:48, 11:51, 14:13, 16:21, 21:33, 23:09 UTC) and refreshed on **2026-12-29 at 00:19 UTC** (revision 4, covering all 10 hunt entries listed in `hunts.txt`). `receipts/pages.csv` records URL, UTC timestamp, byte size, SHA-256, and archive-mention line count for all 24 fetched pages (including all 10 SkyDex hunt submissions, the user-guide FITS table `100010654245248128.fits`, and the printed RAA 2024 PDF). `receipts/searches.csv` records all 40 structured API and web queries (0 server failures; both quoted Zenodo DOI queries `"10.12149/100742"` and `"10.12149/103032"`, plus `phot_r_mean_mag` and `START_O TIMESYS plates`, succeeded cleanly with HTTP 200).

| Where | What we looked for | Result |
| --- | --- | --- |
| SkyDex hunt `misdated-historical-images` | all entries listed in hunts.txt | 10 entries, none on this archive |
| https://skydex.org/llms.txt | the archive, its observatories, its DOIs | 0 lines |
| SkyDex repository | open pull requests and newest 200 PRs of any state | 0 lines |
| Color Blind Date++ (`profjsb/blinddate`) | file list and README | 0 lines |
| Papers on the archive | clock conventions, start vs middle, or colour-column swap | none (Shang et al. 2024 RAA 24, 055010 / arXiv:2403.09094; Ma et al. arXiv:2507.10270; Yu et al. 2025 arXiv:2510.08643; Xu et al. arXiv:2604.04714) |
| The archive's guide for users and release note | the same | none |
| Crossref | 3 searches | 0 earlier reports |
| DataCite | 6 searches | 0 earlier reports |
| GitHub repositories | 4 searches | 0 earlier reports |
| Web search | 14 searches | 0 earlier reports |
| Zenodo | 8 searches | 0 earlier reports |
| arXiv | 5 searches | 0 earlier reports |

Linked SkyDex hunt entries screened: `applause-plate-archive-wrong-times`, `early-moon-photographs-wrong-dates`, `harvard-fa-plate-times-1949-1954`, `harvard-plate-dates-and-times`, `hdap-heidelberg-catalogue-timing-audit`, `poss1-blue-plate-timestamp-audit`, `poss2-plate-dates-and-times`, `seven-plate-cameras-wrong-times`, `tartu-juno-plate-1995-midpoint`, `victoria-plate-spectra-dates-and-times`.

**Scope and limitations:**
- **Overlap with Bloom 2026 (`profjsb/blinddate`):** 0 shared target series (Bloom 2026 covers Digitized Sky Survey and Harvard plates; no exhaustive cross-archive plate-ID intersection is claimed).
- **Overlap with SkyDex:** 0 visible entries or screened PRs on the Chinese archive.
- **Unrelated Zenodo datasets noted:** multi-exposure plate catalogue (`10.5281/zenodo.23262731`) and star-pattern dataset (`10.5281/zenodo.21403901`) address different samples and problems.
- **Provisional boundary:** Indexing gaps, nonpublic observatory logs, mutable web pages, translated titles, and incomplete full-text search coverage limit any negative priority screen. We do not claim absolute priority or that archive staff were unaware of envelope conventions.

**Contextual comparator:** Plates of the Ulugh Beg Astronomical Institute in Uzbekistan, digitized by the same Shanghai laboratory with the same header schema, populate `TIMESYS` explicitly as `"UT, Time system of observation"` (`MNRAS 547, stag335`, Table A1).
