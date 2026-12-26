# Job-board applications: July-September 2026

This folder answers three planning questions from a student job-board applications file.

## How to re-run

From this folder:

```text
python analysis.py
```

Requirements: Python 3 and matplotlib.

The script:

1. Reads `data/job-board-applications.csv` and leaves that file unchanged
2. Writes `data/job-board-applications-cleaned.csv`
3. Writes result tables and `outputs/results.md`
4. Writes the chart `outputs/hires_per_100_by_source.png`

## What was cleaned

The raw file has 1,206 rows. After cleaning there are 1,200 unique applications.

| Issue | What was done | Rows affected |
| --- | --- | --- |
| Exact duplicate rows | Kept the first copy of each identical row | 6 rows removed |
| `work_mode` spelling | Standardized `Remote`, `Hybrid`, and `On-site` to `remote`, `hybrid`, `on_site` | 9 rows |
| Blank `source` | Labeled as `unknown` and kept in the file | 15 rows |
| Blank `days_to_first_reply` | Kept blank. Blank means no reply yet, not zero days | 234 rows after de-duplication |

Dates, stipends, step counts, and yes/no outcome flags were already consistent. Hired applications were always interviewed and shortlisted.

## Metric definitions

- **Hires per 100 applications** = hires / applications x 100. Ranking uses this rate, not raw hire counts.
- **Question 1** uses applications with a known source for the ranking. The 15 unknown-source rows are reported separately.
- **Finished all 4 steps** means `steps_done = 4`. **Did not finish** means `steps_done` of 0, 1, 2, or 3.
- **Paid** means `stipend_inr_month > 0`. **Unpaid** means `stipend_inr_month = 0`.
- **Reply speed** uses the median days to first reply among applications that received a reply. Mean is also reported.
- **Share that never heard back** = blank reply days / applications in that group.

## Files

- `analysis.py` — cleaning and the three answers
- `data/job-board-applications.csv` — original file
- `data/job-board-applications-cleaned.csv` — cleaned file
- `outputs/results.md` — full tables
- `outputs/hires_per_100_by_source.png` — chart for question 1
- `manager_note.md` — note for the planning meeting
- `team_note.md` — how the work was produced

## Tool use

An AI coding assistant wrote the first version of `analysis.py`, the chart, and a draft of the notes. Cleaning rules, metric definitions, and the final numbers were checked against the script output.
