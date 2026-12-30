"""Shortstop Report Card, part 1: fielding and hitting grades for the 2023 Padres.

Usage:  pip install pybaseball pandas
        python report_card.py
"""
import os
import sys

import pandas as pd
import requests

# name: (MLB player id, main 2023 position)
STUDENTS = {
    "Xander Bogaerts": (593428, "SS"),
    "Ha-Seong Kim": (673490, "2B"),
    "Manny Machado": (592518, "3B"),
    "Jake Cronenworth": (630105, "1B"),
    "Fernando Tatis Jr.": (665487, "RF"),
}
YEARS = [2021, 2022, 2023]

# Grading scale, fixed before seeing results: (lowest value for the grade, grade)
FIELDING_SCALE = [(8, "A"), (3, "B"), (-2, "C"), (-7, "D")]   # Outs Above Average
HITTING_SCALE = [(130, "A"), (110, "B"), (90, "C"), (75, "D")]  # wRC+, 100 = average


# Rows the FanGraphs feed skipped, copied from each player's FanGraphs page.
# (player id, season): (PA, wRC+)
BY_HAND = {
    (630105, 2023): (522, 91),   # Cronenworth
    (673490, 2021): (298, 71),   # Kim
}


def fill_gaps(table):
    """Add the hand-checked rows only where the data has nothing."""
    have = set(zip(table["player_id"], table["Season"]))
    rows = [{"player_id": i, "Season": y, "PA": pa, "wRC+": wrc}
            for (i, y), (pa, wrc) in BY_HAND.items() if (i, y) not in have]
    if rows:
        print(f"Added {len(rows)} hand-entered rows")
        table = pd.concat([table, pd.DataFrame(rows)], ignore_index=True)
    return table


def grade(value, scale):
    if pd.isna(value):
        return "-"
    return next((letter for floor, letter in scale if value >= floor), "F")


def fetch_season(year):
    """One season of FanGraphs batting data from the site's data feed."""
    response = requests.get(
        "https://www.fangraphs.com/api/leaders/major-league/data",
        params={"pos": "all", "stats": "bat", "lg": "all", "qual": 0, "type": 8,
                "season": year, "season1": year, "ind": 0, "month": 0,
                "pageitems": 5000, "pagenum": 1},
        timeout=60)
    response.raise_for_status()
    table = pd.DataFrame(response.json()["data"])
    ids = [player_id for player_id, _ in STUDENTS.values()]
    table = table[table["xMLBAMID"].isin(ids)]
    if table.empty:
        raise ValueError("no matching players returned")
    return table.rename(columns={"xMLBAMID": "player_id"})[["player_id", "PA", "wRC+"]].assign(Season=year)


def load_hitting():
    """Use hitting.csv if it is filled in, otherwise download and save it."""
    if os.path.exists("hitting.csv"):
        table = pd.read_csv("hitting.csv")
        if table[["PA", "wRC+"]].notna().all().all():
            print("Hitting data loaded from hitting.csv")
            return table
        sys.exit("Fill in every PA and wRC+ cell in hitting.csv, then run again.")
    try:
        table = pd.concat([fetch_season(year) for year in YEARS], ignore_index=True)
    except Exception as error:
        blank = [{"name": name, "player_id": player_id, "Season": year, "PA": None, "wRC+": None}
                 for name, (player_id, _) in STUDENTS.items() for year in YEARS
                 if not (name.startswith("Fernando") and year == 2022)]
        pd.DataFrame(blank).to_csv("hitting.csv", index=False)
        sys.exit(f"FanGraphs download failed: {error}\n"
                 "I made hitting.csv. Fill in PA and wRC+ from each player's FanGraphs "
                 "page, then run again.")
    table.to_csv("hitting.csv", index=False)
    return table


def load_fielding():
    """Outs Above Average for each student at the 2023 position."""
    from pybaseball import statcast_outs_above_average
    result = {}
    for name, (player_id, position) in STUDENTS.items():
        table = statcast_outs_above_average(2023, position, min_att=1)
        match = table.loc[table["player_id"] == player_id, "outs_above_average"]
        result[name] = match.iloc[0] if len(match) else float("nan")
    return result


def wrc_over(rows):
    """wRC+ across seasons, weighted by plate appearances."""
    if rows["PA"].sum() == 0:
        return float("nan")
    return (rows["wRC+"] * rows["PA"]).sum() / rows["PA"].sum()


def build_report(hitting, fielding):
    report = []
    for name, (player_id, position) in STUDENTS.items():
        rows = hitting[hitting["player_id"] == player_id]
        now = wrc_over(rows[rows["Season"] == 2023])
        before = wrc_over(rows[rows["Season"].isin([2021, 2022])])
        oaa = fielding[name]
        report.append({
            "student": name, "position": position,
            "oaa": oaa, "fielding": grade(oaa, FIELDING_SCALE),
            "wrc_plus": round(now, 0), "hitting": grade(now, HITTING_SCALE),
            "wrc_plus_2021_22": round(before, 0),
            "change": round(now - before, 0),
        })
    return pd.DataFrame(report)


if __name__ == "__main__":
    report = build_report(fill_gaps(load_hitting()), load_fielding())
    report.to_csv("report_card.csv", index=False)
    print(report.to_string(index=False))
