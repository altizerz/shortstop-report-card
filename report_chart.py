"""Shortstop Report Card, part 2: chart the results.

Usage:  python report_chart.py   (run report_card.py first)
Needs:  pip install matplotlib
"""
import matplotlib.pyplot as plt
import pandas as pd

card = pd.read_csv("report_card.csv")
names = [n.replace(" Jr.", "").split()[-1] + f" ({p})"
         for n, p in zip(card["student"], card["position"])]
y = list(range(len(card)))

fig, (field, bat) = plt.subplots(1, 2, figsize=(12, 5), sharey=True)

field.barh(y, card["oaa"], color=["#2e7d32" if v >= 0 else "#b2182b" for v in card["oaa"]])
field.bar_label(field.containers[0],
                [f"{v:+.0f}  {g}" for v, g in zip(card["oaa"], card["fielding"])], padding=4)
field.axvline(0, color="black", lw=1)
field.set_title("Fielding: Outs Above Average, 2023")
field.margins(x=0.2)
field.set_yticks(y, names)
field.invert_yaxis()

# Grey dot = 2021-22, navy dot = 2023.
for i, row in card.iterrows():
    bat.plot([row["wrc_plus_2021_22"], row["wrc_plus"]], [i, i], color="#bbbbbb", lw=2)
    bat.annotate(f"{row['wrc_plus']:.0f}  {row['hitting']}", (row["wrc_plus"], i),
                 textcoords="offset points", xytext=(0, 9), ha="center")
bat.scatter(card["wrc_plus_2021_22"], y, color="#999999", s=70, label="2021–22", zorder=3)
bat.scatter(card["wrc_plus"], y, color="#1f3b73", s=70, label="2023", zorder=3)
bat.axvline(100, color="black", lw=1, ls="--")
bat.set_title("Hitting: wRC+ (100 = league average)")
bat.margins(x=0.12, y=0.12)
bat.legend(loc="upper center", bbox_to_anchor=(0.5, -0.09), ncol=2, frameon=False)

for ax in (field, bat):
    ax.spines[["top", "right"]].set_visible(False)
fig.suptitle("Shortstop Report Card: 2023 San Diego Padres", fontsize=15)
fig.tight_layout()
fig.savefig("report_card.png", dpi=150)
print("Saved report_card.png")
