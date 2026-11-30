"""Draw Figure 1 from results.csv."""

import csv
import math

import matplotlib

matplotlib.use("Agg")
import matplotlib.patheffects as path_effects
import matplotlib.pyplot as plt

DPI = 96
TEXT = "#2E2D29"
STYLES = {
    "Repeated motif": ("Motif", "#8C1515", "///"),
    "Op. 36 row": ("Op. 36 row", "#007C92", "xx"),
    "Random notes": ("Random notes", "#767674", "..."),
}
WHISKER_BASELINES = {"Op. 36 row": "Random rows", "Random notes": "Random notes"}
CHANCE = math.log2(12)


def main():
    with open("results.csv", encoding="utf-8", newline="") as source:
        rows = list(csv.DictReader(source))
    models = {int(row["model_number"]): row["model"] for row in rows}
    order = sorted(models)
    scores = {(int(row["model_number"]), row["stimulus"]): row for row in rows}
    plt.rcParams.update({
        "font.size": 24, "font.family": "DejaVu Sans", "text.color": TEXT,
        "axes.labelcolor": TEXT, "xtick.color": TEXT, "ytick.color": TEXT,
        "axes.edgecolor": TEXT, "svg.fonttype": "none", "svg.hashsalt": "schoenberg-op36-listeners",
    })
    fig, ax = plt.subplots(figsize=(914 / DPI, 540 / DPI), dpi=DPI)
    fig.subplots_adjust(left=0.119, right=0.985, bottom=0.187, top=0.818)
    width = 0.235
    for offset, (stimulus, (label, color, hatch)) in enumerate(STYLES.items(), start=-1):
        data = [scores[i, stimulus] for i in order]
        heights = [float(row["mean_bits"]) for row in data]
        x = [i + offset * width for i in order]
        ax.bar(x, heights, width, label=label, color=color, edgecolor=TEXT, hatch=hatch, linewidth=0.7, zorder=2)
        if stimulus in WHISKER_BASELINES:
            baseline = [scores[i, WHISKER_BASELINES[stimulus]] for i in order]
            low = [float(row["p5_bits"]) for row in baseline]
            high = [float(row["p95_bits"]) for row in baseline]
            outline = [path_effects.withStroke(linewidth=3.5, foreground="white")]
            ax.vlines(x, low, high, color=TEXT, linewidth=1.5, zorder=4, path_effects=outline)
            if stimulus == "Op. 36 row":
                ax.scatter(x + x, low + high, s=27, facecolors="white", edgecolors=TEXT, linewidths=1.4, zorder=5)
            else:
                for center, lower, upper in zip(x, low, high, strict=True):
                    ax.hlines((lower, upper), center - width / 4, center + width / 4,
                              color=TEXT, linewidth=1.5, zorder=5, path_effects=outline)

    chance_line = ax.axhline(CHANCE, color=TEXT, linestyle=(0, (5, 3)), linewidth=1.4, zorder=3)
    ax.set_xlim(order[0] - 0.55, order[-1] + 0.55)
    ax.set_ylabel("Surprise (bits per note)", labelpad=8)
    ax.set_xticks(order, [models[i].rsplit(" ", 1)[0] + "\n" + models[i].rsplit(" ", 1)[1] for i in order])
    ax.tick_params(axis="x", length=0, pad=9)
    ax.tick_params(axis="y", length=4, pad=6)
    ax.yaxis.set_major_locator(matplotlib.ticker.MaxNLocator(nbins=5, integer=True))
    ax.set_ylim(bottom=0)
    ax.spines[["right", "top"]].set_visible(False)
    handles, labels = ax.get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=len(STYLES), frameon=False,
               columnspacing=0.85, handletextpad=0.4, borderaxespad=0.3)
    fig.legend([chance_line], [f"Chance {CHANCE:.2f}"], loc="upper center",
               bbox_to_anchor=(0.5, 0.914), frameon=False, handletextpad=0.4, borderaxespad=0)
    fig.savefig("figure1.svg", metadata={"Date": None})
    fig.savefig("figure1.png", dpi=DPI)
    plt.close(fig)


if __name__ == "__main__":
    main()
