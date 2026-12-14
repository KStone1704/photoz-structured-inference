"""Rebuild the README figures and check headline aggregates."""

import csv
from pathlib import Path
from statistics import mean

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
BLUE = "#176C91"
TEAL = "#217B6B"
SLATE = "#64748B"
OCHRE = "#A95C26"


def read(name):
    with (ROOT / "results" / (name + ".csv")).open(newline="") as handle:
        return list(csv.DictReader(handle))


def average(table, metric, **filter_values):
    rows = [row for row in table if all(row[k] == v for k, v in filter_values.items())]
    return mean(float(row[metric]) for row in rows)


def bars(ax, title, names, values, colors, axis, limit, fmt=".3f"):
    ax.set_title(title, loc="left", fontsize=12, fontweight="bold", pad=12)
    chart = ax.barh(names, values, color=colors, height=0.58, zorder=3)
    ax.bar_label(chart, labels=[format(x, fmt) for x in values], padding=4, fontsize=9)
    ax.invert_yaxis()
    ax.set_xlim(0, limit)
    ax.set_xlabel(axis)
    ax.grid(axis="x", color="#DDE4EC", zorder=0)
    ax.tick_params(axis="y", length=0)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color("#B4C1CD")


def save(fig, name):
    path = ROOT / "figures" / (name + ".svg")
    fig.savefig(path, facecolor="white",
                metadata={"Date": None, "Creator": "photoz-structured-inference"})
    plt.close(fig)
    svg = path.read_text()
    path.write_text("\n".join(line.rstrip() for line in svg.splitlines()) + "\n")


def check(value, published, tolerance=5e-6):
    assert abs(value - published) <= tolerance, (value, published)


def main():
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10,
                         "text.color": "#172E43", "axes.labelcolor": "#172E43",
                         "xtick.color": "#385269", "ytick.color": "#172E43",
                         "svg.hashsalt": "photoz", "svg.fonttype": "none"})
    comp = read("composition")
    capacity = read("state_capacity")
    routes = read("routes")
    weak = read("weak_labels")
    cores = [average(comp, "crps", method=method) for method in ("single", "frozen", "pair")]
    cores.append(average(capacity, "crps", model="coldFree"))
    route = [average(routes, "crps", model=k) for k in ("mlp", "soft", "hardvq")]
    faint = [average(weak, "crps", role="test", arm=k) for k in ("W", "near", "teacher", "no")]
    for actual, expected in zip(cores + route + faint, [
        .07382, .05539, .04109, .03668, .02439, .02506, .02763, .05988, .09298, .09145, .09222
    ], strict=True):
        check(actual, expected)
    for i in map(str, range(8)):
        assert average(capacity, "crps", i=i, model="coldFree") < average(comp, "crps", i=i, method="pair")
        assert average(comp, "crps", i=i, method="pair") < average(comp, "crps", i=i, method="frozen")
        assert average(routes, "crps", i=i, model="mlp") < average(routes, "crps", i=i, model="hardvq")
    check(average(comp, "crps", method="t5"), .02404)
    check(average(read("compression"), "crps", method="cdf", bits="7"), .02518)
    check(average(read("physical_geometry"), "crps", kind="physical", pen="3.0"), .03881)

    fig, ax = plt.subplots(1, 3, figsize=(13.0, 3.0), layout="constrained")
    bars(ax[0], "Spectral dictionaries", ["Single atoms", "Frozen pairs", "Joint pairs", "Independent states"],
         cores, [SLATE, SLATE, BLUE, TEAL], "CRPS", .095)
    bars(ax[1], "Predictive routing", ["Continuous MLP", "Soft gate", "Hard VQ"], route,
         [TEAL, BLUE, SLATE], "CRPS", .037)
    bars(ax[2], "Faint reference test", ["Actual proxy", "Local shuffle", "Teacher", "No labels"], faint,
         [TEAL, SLATE, SLATE, SLATE], "CRPS", .118)
    save(fig, "prediction")

    transfer = read("population_transfer")
    fig, ax = plt.subplots(1, 2, figsize=(10.4, 3.4), layout="constrained")
    kinds = ("stack", "loo", "color64", "pair")
    positions = range(len(kinds))
    for source, offset, color in [("local", -0.18, TEAL), ("external", 0.18, SLATE)]:
        values = [average(transfer, "kl", source=source, model=k, budget="1500") for k in kinds]
        ax[0].barh([p + offset for p in positions], values, height=0.32, label=source.capitalize(), color=color)
    ax[0].set(yticks=positions, yticklabels=["Raw stack", "LOO shrinkage", "64 color cells", "Pair code"],
              xlabel="Fixed-group KL (bits)", xlim=(0, .24))
    ax[0].set_title("Calibration provenance", loc="left", fontsize=12, fontweight="bold", pad=15)
    ax[0].invert_yaxis()
    ax[0].legend(loc="lower right", bbox_to_anchor=(1, 1.00), frameon=False, ncols=2,
                 fontsize=8, columnspacing=0.8, handlelength=1.1)
    ax[0].grid(axis="x", color="#DDE4EC")
    ax[0].set_axisbelow(True)
    ax[0].spines[["top", "right", "left"]].set_visible(False)
    check(average(transfer, "kl", source="local", model="color64", budget="1500"), .14048)
    check(average(read("population_inversion"), "kl", control="observed", anchor="t5", penalty="0.0"), 5.70180)
    methods = ("fixedS", "sharedS", "biasedS", "independentS")
    joint = read("joint_coverage")
    coverage = [100 * mean(row["mean"] == "True" for row in joint if row["method"] == k) for k in methods]
    assert all(
        abs(x - y) < 1e-10 for x, y in zip(coverage, [56, 94.5, 53, 98.5], strict=True)
    )
    bars(ax[1], "Shared selection uncertainty", ["Fixed slope", "Shared slope", "Biased slope", "Independent slopes"],
         coverage, [SLATE, TEAL, OCHRE, SLATE], "Simultaneous mean coverage (%)", 112, ".1f")
    ax[1].axvline(95, color="#132B40", linestyle="--", linewidth=0.9, zorder=4)
    save(fig, "population")

    selection = read("selection_replay")
    history = average(selection, "oldTV", case="known")
    corrected = average(selection, "tv", case="known")
    check(history, .20002)
    check(corrected, .05240)
    fig, ax = plt.subplots(1, 2, figsize=(10.4, 2.75), layout="constrained")
    bars(ax[0], "Known selection", ["Original logit solver", "Corrected simplex solver"],
         [history, corrected], [OCHRE, TEAL], "Mean total variation", .26, ".5f")
    worlds = read("selection_worlds")
    bars(ax[1], "Unknown selection, identical observables", ["World 1", "World 2", "World 3"],
         [100 * float(row["rare"]) for row in worlds], [BLUE] * 3, "True missing-class fraction (%)", 43, ".0f")
    save(fig, "identification")
    print("Checked headline aggregates and matched-scene comparisons. Rebuilt three figures.")


if __name__ == "__main__":
    main()
