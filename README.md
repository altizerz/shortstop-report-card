# Shortstop Report Card: the 2023 San Diego Padres

By Zach Altizer

What happens when you fill a lineup with shortstops? This project grades five 2023 Padres on their fielding and hitting.

![Report card chart](report_card.png)

## Results

| Player | Position | Fielding (OAA) | Hitting (wRC+) | wRC+ change from 2021–22 |
|---|---|---|---|---|
| Xander Bogaerts | SS | B (+3) | B (119) | -12 |
| Ha-Seong Kim | 2B | B (+6) | B (110) | +17 |
| Manny Machado | 3B | A (+12) | B (113) | -25 |
| Jake Cronenworth | 1B | C (-2) | C (91) | -22 |
| Fernando Tatis Jr. | RF | A (+10) | B (111) | -46 |

Tatis did not play in 2022, so his change is measured against 2021 alone.

**Verdict: the experiment passed.** Counting A as 4, B as 3 and C as 2, the group averaged 3.2 in fielding and 2.8 in hitting, a B in each. This class-average rule was chosen after seeing the player grades. Four of the five fielded above average, but four also hit worse than before.

## Grading scale

Set before looking at the results.

| Grade | Outs Above Average | wRC+ |
|---|---|---|
| A | 8 or more | 130 or more |
| B | 3 to 7 | 110 to 129 |
| C | -2 to 2 | 90 to 109 |
| D | -7 to -3 | 75 to 89 |
| F | -8 or less | under 75 |

## Run it

```
pip install -r requirements.txt
python report_card.py
python report_chart.py
```

## Files

- `report_card.py` loads the data and assigns grades.
- `report_chart.py` draws the chart.
- `hitting.csv` is the saved FanGraphs hitting data. Delete it to download again.
- `report_card.csv` and `report_card.png` are the outputs.

## Data and limits

- Fielding is from Baseball Savant and hitting is from FanGraphs.
- Two rows missing from the FanGraphs download (Kim 2021 and Cronenworth 2023) were copied by hand from their player pages. They are listed in `report_card.py`.
- The results do not show that position changes caused the hitting declines, or that the roster plan caused the 82–80 record.
- Hitting is compared with the whole league, not with players at the same position.
- Fielding rests on one measure and one season.
