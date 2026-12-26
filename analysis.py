"""
Job-board applications analysis, July-September 2026.

Run from the project folder:
    python analysis.py

Reads the original CSV, writes a cleaned copy, result tables, and one chart.
Uses only the Python standard library plus matplotlib.
"""

from __future__ import annotations

import csv
import math
import statistics
from pathlib import Path

import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
RAW_PATH = ROOT / "data" / "job-board-applications.csv"
CLEAN_PATH = ROOT / "data" / "job-board-applications-cleaned.csv"
OUT = ROOT / "outputs"

WORK_MODE_MAP = {
    "remote": "remote",
    "hybrid": "hybrid",
    "on_site": "on_site",
    "onsite": "on_site",
    "on-site": "on_site",
}

SOURCE_ORDER = ["referral", "email", "search", "college", "social", "unknown"]
KNOWN_SOURCES = ["referral", "email", "search", "college", "social"]
ROLE_ORDER = ["Software", "Data", "Design", "Marketing", "Finance", "Operations"]


def read_raw(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def clean_rows(raw_rows: list[dict[str, str]]) -> tuple[list[dict[str, str]], dict]:
    """Apply documented cleaning rules and return cleaned rows plus a log."""
    log = {
        "raw_rows": len(raw_rows),
        "exact_duplicate_rows_removed": 0,
        "work_mode_values_standardized": 0,
        "blank_source_set_to_unknown": 0,
        "blank_reply_days_kept": 0,
    }

    seen: set[tuple[str, ...]] = set()
    cleaned: list[dict[str, str]] = []

    for row in raw_rows:
        key = tuple(row[col] for col in row)
        if key in seen:
            log["exact_duplicate_rows_removed"] += 1
            continue
        seen.add(key)

        work_mode_raw = row["work_mode"].strip()
        work_mode_key = work_mode_raw.lower().replace(" ", "_")
        if work_mode_key not in WORK_MODE_MAP:
            raise ValueError(f"Unexpected work_mode: {work_mode_raw!r}")
        work_mode = WORK_MODE_MAP[work_mode_key]
        if work_mode != work_mode_raw:
            log["work_mode_values_standardized"] += 1

        source = row["source"].strip()
        if source == "":
            source = "unknown"
            log["blank_source_set_to_unknown"] += 1

        days = row["days_to_first_reply"].strip()
        if days == "":
            log["blank_reply_days_kept"] += 1

        cleaned.append(
            {
                "application_id": row["application_id"].strip(),
                "applied_on": row["applied_on"].strip(),
                "role_category": row["role_category"].strip(),
                "work_mode": work_mode,
                "stipend_inr_month": row["stipend_inr_month"].strip(),
                "source": source,
                "steps_done": row["steps_done"].strip(),
                "shortlisted": row["shortlisted"].strip().lower(),
                "interviewed": row["interviewed"].strip().lower(),
                "hired": row["hired"].strip().lower(),
                "days_to_first_reply": days,
            }
        )

    ids = [row["application_id"] for row in cleaned]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate application_id values remain after cleaning.")

    log["cleaned_rows"] = len(cleaned)
    return cleaned, log


def write_csv(path: Path, rows: list[dict], fieldnames: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def to_records(rows: list[dict[str, str]]) -> list[dict]:
    records = []
    for row in rows:
        stipend = int(row["stipend_inr_month"])
        days = row["days_to_first_reply"]
        records.append(
            {
                **row,
                "stipend": stipend,
                "paid": stipend > 0,
                "steps": int(row["steps_done"]),
                "shortlisted_flag": row["shortlisted"] == "yes",
                "interviewed_flag": row["interviewed"] == "yes",
                "hired_flag": row["hired"] == "yes",
                "replied": days != "",
                "days": int(days) if days != "" else None,
                "month": row["applied_on"][:7],
            }
        )
    return records


def hires_per_100(hires: int, applications: int) -> float:
    if applications == 0:
        return 0.0
    return 100.0 * hires / applications


def wilson_interval(successes: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return (0.0, 0.0)
    p = successes / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    margin = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return (max(0.0, centre - margin), min(1.0, centre + margin))


def two_proportion_pvalue(k1: int, n1: int, k2: int, n2: int) -> float:
    p1 = k1 / n1
    p2 = k2 / n2
    pooled = (k1 + k2) / (n1 + n2)
    se = math.sqrt(pooled * (1 - pooled) * (1 / n1 + 1 / n2))
    if se == 0:
        return 1.0
    z = (p1 - p2) / se
    return math.erfc(abs(z) / math.sqrt(2))


def summarize_group(rows: list[dict]) -> dict:
    applications = len(rows)
    hires = sum(row["hired_flag"] for row in rows)
    shortlisted = sum(row["shortlisted_flag"] for row in rows)
    return {
        "applications": applications,
        "hires": hires,
        "shortlisted": shortlisted,
        "hires_per_100": round(hires_per_100(hires, applications), 2),
        "shortlist_rate_pct": round(100.0 * shortlisted / applications, 2) if applications else 0.0,
    }


def question_1(records: list[dict]) -> dict:
    overall = []
    for source in SOURCE_ORDER:
        group = [row for row in records if row["source"] == source]
        if not group:
            continue
        stats = summarize_group(group)
        lo, hi = wilson_interval(stats["hires"], stats["applications"])
        overall.append(
            {
                "source": source,
                **stats,
                "hires_per_100_ci_low": round(100 * lo, 2),
                "hires_per_100_ci_high": round(100 * hi, 2),
            }
        )

    known = [row for row in overall if row["source"] != "unknown"]
    winner = max(known, key=lambda row: (row["hires_per_100"], row["hires"]))

    by_role = []
    role_winners = []
    for role in ROLE_ORDER:
        role_rows = []
        for source in SOURCE_ORDER:
            group = [
                row
                for row in records
                if row["role_category"] == role and row["source"] == source
            ]
            if not group:
                continue
            stats = summarize_group(group)
            item = {"role_category": role, "source": source, **stats}
            by_role.append(item)
            if source != "unknown":
                role_rows.append(item)
        role_winner = max(role_rows, key=lambda row: (row["hires_per_100"], row["hires"]))
        role_winners.append(
            {
                "role_category": role,
                "top_source": role_winner["source"],
                "hires_per_100": role_winner["hires_per_100"],
                "hires": role_winner["hires"],
                "applications": role_winner["applications"],
                "matches_overall_winner": role_winner["source"] == winner["source"],
            }
        )

    referral = next(row for row in known if row["source"] == "referral")
    email = next(row for row in known if row["source"] == "email")
    search = next(row for row in known if row["source"] == "search")

    return {
        "overall": overall,
        "winner": winner,
        "by_role": by_role,
        "role_winners": role_winners,
        "holds_for_every_role": all(row["matches_overall_winner"] for row in role_winners),
        "referral_vs_email_pvalue": round(
            two_proportion_pvalue(
                referral["hires"],
                referral["applications"],
                email["hires"],
                email["applications"],
            ),
            3,
        ),
        "referral_vs_search_pvalue": round(
            two_proportion_pvalue(
                referral["hires"],
                referral["applications"],
                search["hires"],
                search["applications"],
            ),
            3,
        ),
        "total_hires": sum(row["hired_flag"] for row in records),
        "known_source_applications": sum(1 for row in records if row["source"] != "unknown"),
    }


def question_2(records: list[dict]) -> dict:
    finished = [row for row in records if row["steps"] == 4]
    unfinished = [row for row in records if row["steps"] != 4]
    finished_stats = summarize_group(finished)
    unfinished_stats = summarize_group(unfinished)
    gap_pp = round(finished_stats["shortlist_rate_pct"] - unfinished_stats["shortlist_rate_pct"], 2)
    ratio = (
        finished_stats["shortlist_rate_pct"] / unfinished_stats["shortlist_rate_pct"]
        if unfinished_stats["shortlist_rate_pct"]
        else None
    )

    by_steps = []
    for steps in range(5):
        group = [row for row in records if row["steps"] == steps]
        stats = summarize_group(group)
        by_steps.append({"steps_done": steps, **stats})

    return {
        "finished_all_4": finished_stats,
        "did_not_finish_all_4": unfinished_stats,
        "gap_percentage_points": gap_pp,
        "times_higher": round(ratio, 2) if ratio is not None else None,
        "pvalue": two_proportion_pvalue(
            finished_stats["shortlisted"],
            finished_stats["applications"],
            unfinished_stats["shortlisted"],
            unfinished_stats["applications"],
        ),
        "by_steps": by_steps,
        "hires_without_all_4_steps": sum(
            1 for row in records if row["hired_flag"] and row["steps"] != 4
        ),
    }


def reply_stats(rows: list[dict]) -> dict:
    applications = len(rows)
    replied_days = [row["days"] for row in rows if row["replied"]]
    no_reply = applications - len(replied_days)
    return {
        "applications": applications,
        "replied": len(replied_days),
        "no_reply": no_reply,
        "no_reply_share_pct": round(100.0 * no_reply / applications, 2) if applications else 0.0,
        "median_days_if_replied": statistics.median(replied_days) if replied_days else None,
        "mean_days_if_replied": round(statistics.mean(replied_days), 2) if replied_days else None,
        "p25_days_if_replied": statistics.quantiles(replied_days, n=4)[0] if len(replied_days) >= 4 else None,
        "p75_days_if_replied": statistics.quantiles(replied_days, n=4)[2] if len(replied_days) >= 4 else None,
        "min_days_if_replied": min(replied_days) if replied_days else None,
        "max_days_if_replied": max(replied_days) if replied_days else None,
    }


def question_3(records: list[dict]) -> dict:
    paid = [row for row in records if row["paid"]]
    unpaid = [row for row in records if not row["paid"]]
    paid_stats = reply_stats(paid)
    unpaid_stats = reply_stats(unpaid)

    by_month = []
    for month in ["2026-07", "2026-08", "2026-09"]:
        for label, flag in [("paid", True), ("unpaid", False)]:
            group = [row for row in records if row["month"] == month and row["paid"] is flag]
            stats = reply_stats(group)
            by_month.append({"month": month, "pay": label, **stats})

    return {
        "paid": paid_stats,
        "unpaid": unpaid_stats,
        "median_gap_days": unpaid_stats["median_days_if_replied"] - paid_stats["median_days_if_replied"],
        "mean_gap_days": round(
            unpaid_stats["mean_days_if_replied"] - paid_stats["mean_days_if_replied"], 2
        ),
        "no_reply_gap_percentage_points": round(
            unpaid_stats["no_reply_share_pct"] - paid_stats["no_reply_share_pct"], 2
        ),
        "no_reply_pvalue": two_proportion_pvalue(
            unpaid_stats["no_reply"],
            unpaid_stats["applications"],
            paid_stats["no_reply"],
            paid_stats["applications"],
        ),
        "by_month": by_month,
        "gap_holds_every_month": all(
            next(row["no_reply_share_pct"] for row in by_month if row["month"] == month and row["pay"] == "unpaid")
            > next(row["no_reply_share_pct"] for row in by_month if row["month"] == month and row["pay"] == "paid")
            and next(row["median_days_if_replied"] for row in by_month if row["month"] == month and row["pay"] == "unpaid")
            > next(row["median_days_if_replied"] for row in by_month if row["month"] == month and row["pay"] == "paid")
            for month in ["2026-07", "2026-08", "2026-09"]
        ),
    }


def write_chart(q1: dict, path: Path) -> None:
    rows = [row for row in q1["overall"] if row["source"] != "unknown"]
    rows = sorted(rows, key=lambda row: row["hires_per_100"])
    labels = [row["source"] for row in rows]
    values = [row["hires_per_100"] for row in rows]
    colors = ["#1f4e79" if row["source"] == q1["winner"]["source"] else "#8aa4bf" for row in rows]

    fig, ax = plt.subplots(figsize=(9.2, 5.4))
    bars = ax.barh(labels, values, color=colors, height=0.62)
    ax.set_xlabel("Hires per 100 applications")
    ax.set_ylabel("Application source")
    ax.set_title("Referral brings the most hires per 100 applications")
    ax.set_xlim(0, max(values) + 4.5)
    ax.grid(axis="x", linestyle=":", alpha=0.5)
    ax.set_axisbelow(True)

    for bar, row in zip(bars, rows):
        ax.text(
            bar.get_width() + 0.15,
            bar.get_y() + bar.get_height() / 2,
            f"{row['hires_per_100']:.1f}   ({row['hires']} hires / {row['applications']} apps)",
            va="center",
            fontsize=9,
        )

    fig.text(
        0.125,
        0.02,
        "July-September 2026. Known sources only. Hire rate = hires / applications x 100. Source: job-board applications.",
        fontsize=8,
        color="#444444",
    )
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=160)
    plt.close(fig)


def format_pct(value: float) -> str:
    return f"{value:.1f}%"


def write_results_markdown(log: dict, q1: dict, q2: dict, q3: dict, path: Path) -> None:
    lines = [
        "# Analysis results",
        "",
        "All figures below come from `analysis.py` after the cleaning rules in the README.",
        "",
        "## Cleaning",
        "",
        f"- Raw rows: {log['raw_rows']}",
        f"- Exact duplicate rows removed: {log['exact_duplicate_rows_removed']}",
        f"- Cleaned rows: {log['cleaned_rows']}",
        f"- work_mode values standardized: {log['work_mode_values_standardized']}",
        f"- Blank source set to unknown: {log['blank_source_set_to_unknown']}",
        f"- Blank reply days kept as no reply: {log['blank_reply_days_kept']}",
        "",
        "## Question 1. Hires per 100 applications by source",
        "",
        f"Overall winner: **{q1['winner']['source']}** at **{q1['winner']['hires_per_100']:.1f}** hires per 100 applications "
        f"({q1['winner']['hires']} hires / {q1['winner']['applications']} applications).",
        "",
        "This ranking does **not** hold for every role category."
        if not q1["holds_for_every_role"]
        else "This ranking holds for every role category.",
        "",
        "| Source | Applications | Hires | Hires per 100 | 95% CI |",
        "| --- | ---: | ---: | ---: | --- |",
    ]
    for row in sorted(q1["overall"], key=lambda item: item["hires_per_100"], reverse=True):
        lines.append(
            f"| {row['source']} | {row['applications']} | {row['hires']} | {row['hires_per_100']:.2f} | "
            f"{row['hires_per_100_ci_low']:.2f} to {row['hires_per_100_ci_high']:.2f} |"
        )

    lines += [
        "",
        f"Referral vs email hire-rate p-value: {q1['referral_vs_email_pvalue']}. "
        f"Referral vs search hire-rate p-value: {q1['referral_vs_search_pvalue']}.",
        "",
        "### Top source inside each role category",
        "",
        "| Role | Top source | Hires per 100 | Hires | Applications | Same as overall winner? |",
        "| --- | --- | ---: | ---: | ---: | --- |",
    ]
    for row in q1["role_winners"]:
        lines.append(
            f"| {row['role_category']} | {row['top_source']} | {row['hires_per_100']:.2f} | "
            f"{row['hires']} | {row['applications']} | {'yes' if row['matches_overall_winner'] else 'no'} |"
        )

    lines += [
        "",
        "### Hires per 100 by role and source",
        "",
        "| Role | Source | Applications | Hires | Hires per 100 |",
        "| --- | --- | ---: | ---: | ---: |",
    ]
    for row in q1["by_role"]:
        lines.append(
            f"| {row['role_category']} | {row['source']} | {row['applications']} | "
            f"{row['hires']} | {row['hires_per_100']:.2f} |"
        )

    finished = q2["finished_all_4"]
    unfinished = q2["did_not_finish_all_4"]
    lines += [
        "",
        "## Question 2. Shortlist rate by application completeness",
        "",
        f"- Finished all 4 steps: {finished['shortlisted']} / {finished['applications']} = "
        f"**{finished['shortlist_rate_pct']:.1f}%** shortlisted.",
        f"- Did not finish all 4 steps: {unfinished['shortlisted']} / {unfinished['applications']} = "
        f"**{unfinished['shortlist_rate_pct']:.1f}%** shortlisted.",
        f"- Gap: **{q2['gap_percentage_points']:.1f} percentage points**. "
        f"The 4-step group is shortlisted **{q2['times_higher']:.1f} times** as often.",
        f"- Two-proportion p-value: {q2['pvalue']:.2e}.",
        f"- Hires that did not finish all 4 steps: {q2['hires_without_all_4_steps']}.",
        "",
        "| Steps done | Applications | Shortlisted | Shortlist rate |",
        "| ---: | ---: | ---: | ---: |",
    ]
    for row in q2["by_steps"]:
        lines.append(
            f"| {row['steps_done']} | {row['applications']} | {row['shortlisted']} | {row['shortlist_rate_pct']:.1f}% |"
        )

    paid = q3["paid"]
    unpaid = q3["unpaid"]
    lines += [
        "",
        "## Question 3. Paid vs unpaid reply speed and silence",
        "",
        "Paid means stipend_inr_month > 0. Unpaid means stipend_inr_month = 0. "
        "Blank days_to_first_reply means no reply. Median and mean use only applications that received a reply.",
        "",
        "| Group | Applications | Median days | Mean days | Never heard back | Share never heard back |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
        f"| Paid | {paid['applications']} | {paid['median_days_if_replied']} | {paid['mean_days_if_replied']} | "
        f"{paid['no_reply']} | {paid['no_reply_share_pct']:.1f}% |",
        f"| Unpaid | {unpaid['applications']} | {unpaid['median_days_if_replied']} | {unpaid['mean_days_if_replied']} | "
        f"{unpaid['no_reply']} | {unpaid['no_reply_share_pct']:.1f}% |",
        "",
        f"- Median reply gap: unpaid roles take **{q3['median_gap_days']} days** longer.",
        f"- Mean reply gap: unpaid roles take **{q3['mean_gap_days']} days** longer.",
        f"- Silence gap: unpaid roles are **{q3['no_reply_gap_percentage_points']:.1f} percentage points** more likely to never reply.",
        f"- No-reply p-value: {q3['no_reply_pvalue']:.2e}.",
        "- The paid/unpaid gap holds in July, August and September."
        if q3["gap_holds_every_month"]
        else "- The paid/unpaid gap does not hold in every month.",
        "",
        "### By month",
        "",
        "| Month | Group | Applications | Median days | Never heard back | Share never heard back |",
        "| --- | --- | ---: | ---: | ---: | ---: |",
    ]
    for row in q3["by_month"]:
        lines.append(
            f"| {row['month']} | {row['pay']} | {row['applications']} | {row['median_days_if_replied']} | "
            f"{row['no_reply']} | {row['no_reply_share_pct']:.1f}% |"
        )

    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    raw_rows = read_raw(RAW_PATH)
    cleaned_rows, log = clean_rows(raw_rows)
    fieldnames = list(cleaned_rows[0].keys())
    write_csv(CLEAN_PATH, cleaned_rows, fieldnames)

    records = to_records(cleaned_rows)
    q1 = question_1(records)
    q2 = question_2(records)
    q3 = question_3(records)

    write_csv(
        OUT / "q1_hires_per_100_by_source.csv",
        q1["overall"],
        [
            "source",
            "applications",
            "hires",
            "shortlisted",
            "hires_per_100",
            "shortlist_rate_pct",
            "hires_per_100_ci_low",
            "hires_per_100_ci_high",
        ],
    )
    write_csv(
        OUT / "q1_hires_per_100_by_role_and_source.csv",
        q1["by_role"],
        ["role_category", "source", "applications", "hires", "shortlisted", "hires_per_100", "shortlist_rate_pct"],
    )
    write_csv(
        OUT / "q2_shortlist_by_steps.csv",
        q2["by_steps"],
        ["steps_done", "applications", "hires", "shortlisted", "hires_per_100", "shortlist_rate_pct"],
    )
    write_csv(
        OUT / "q3_reply_by_pay_and_month.csv",
        q3["by_month"],
        [
            "month",
            "pay",
            "applications",
            "replied",
            "no_reply",
            "no_reply_share_pct",
            "median_days_if_replied",
            "mean_days_if_replied",
            "p25_days_if_replied",
            "p75_days_if_replied",
            "min_days_if_replied",
            "max_days_if_replied",
        ],
    )

    write_chart(q1, OUT / "hires_per_100_by_source.png")
    write_results_markdown(log, q1, q2, q3, OUT / "results.md")

    print("Cleaning")
    for key, value in log.items():
        print(f"  {key}: {value}")
    print()
    print("Q1 winner:", q1["winner"]["source"], q1["winner"]["hires_per_100"], "per 100")
    print("Q1 holds for every role:", q1["holds_for_every_role"])
    for row in q1["role_winners"]:
        print(f"  {row['role_category']}: {row['top_source']} ({row['hires_per_100']} per 100)")
    print()
    print(
        "Q2 shortlist:",
        q2["finished_all_4"]["shortlist_rate_pct"],
        "% vs",
        q2["did_not_finish_all_4"]["shortlist_rate_pct"],
        "%; gap",
        q2["gap_percentage_points"],
        "pp;",
        q2["times_higher"],
        "times",
    )
    print()
    print(
        "Q3 paid median/no-reply:",
        q3["paid"]["median_days_if_replied"],
        "days /",
        q3["paid"]["no_reply_share_pct"],
        "%",
    )
    print(
        "Q3 unpaid median/no-reply:",
        q3["unpaid"]["median_days_if_replied"],
        "days /",
        q3["unpaid"]["no_reply_share_pct"],
        "%",
    )
    print("Wrote cleaned data, tables, chart, and outputs/results.md")


if __name__ == "__main__":
    main()
