from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


CONSTRAINT_PREFIXES = (
    "max_inclination_",
    "max_dogleg_severity_",
    "max_stepout_",
    "extended_reach_ratio_",
    "ddi_",
    "length_",
    "length_in_reservoir_",
)


def _pick_evaluation_dir(batch_dir: Path, preferred_realization: int) -> tuple[Path, int]:
    preferred = batch_dir / f"realization-{preferred_realization}" / "evaluation_0"
    if preferred.exists():
        return preferred, preferred_realization

    all_reals = sorted(batch_dir.glob("realization-*"), key=lambda p: int(p.name.split("-")[-1]))
    if not all_reals:
        raise FileNotFoundError(f"No realization-* folders in {batch_dir}")

    fallback_eval = all_reals[0] / "evaluation_0"
    if not fallback_eval.exists():
        raise FileNotFoundError(f"No evaluation_0 in first realization under {batch_dir}")

    fallback_num = int(all_reals[0].name.split("-")[-1])
    return fallback_eval, fallback_num


def _read_constraints_from_eval(evaluation_dir: Path) -> dict[str, float]:
    values: dict[str, float] = {}

    for prefix in CONSTRAINT_PREFIXES:
        for p in sorted(evaluation_dir.glob(f"{prefix}*")):
            name = p.name
            text = p.read_text(encoding="utf-8").strip()
            if not text or text.lower() == "none":
                values[name] = float("nan")
                continue
            values[name] = float(text)

    if not values:
        raise FileNotFoundError(
            f"No constraint files found in {evaluation_dir}. "
            "Expected files like max_inclination_<WELL>."
        )

    return values


def build_constraints_table(root: Path, batches: list[int], preferred_realization: int) -> pd.DataFrame:
    sim_root = root / "simulation_output"
    rows: list[dict[str, float | int | str]] = []

    for batch in batches:
        batch_dir = sim_root / f"batch_{batch}"
        if not batch_dir.exists():
            raise FileNotFoundError(f"Batch folder does not exist: {batch_dir}")

        eval_dir, used_realization = _pick_evaluation_dir(batch_dir, preferred_realization)
        constraints = _read_constraints_from_eval(eval_dir)

        row: dict[str, float | int | str] = {
            "batch": batch,
            "used_realization": used_realization,
        }
        row.update(constraints)
        rows.append(row)

    df = pd.DataFrame(rows).sort_values("batch").reset_index(drop=True)
    return df


def plot_constraints(
    csv_path: Path,
    output_dir: Path,
    batch_initial: int = 0,
    batch_optimal: int = 9,
    ylim_overrides: dict[str, tuple[float, float]] | None = None,
    title: str | None = None,
) -> None:
    """Bar chart per metric showing initial vs optimal constraint values for each well."""
    df = pd.read_csv(csv_path)
    row_ini = df[df["batch"] == batch_initial].iloc[0]
    row_opt = df[df["batch"] == batch_optimal].iloc[0]

    # (column_prefix, y-axis label, constraint limit or None)
    metrics = [
        ("max_dogleg_severity", "Max dogleg severity [°/30m]", None),
        ("max_inclination", "Max inclination [°]", None),
        ("ddi", "DDI [-]", None),
        ("length", "Total length [m]", None),
        ("length_in_reservoir", "Length in reservoir [m]", None),
    ]
    wells = ["INJ2", "PRD2"]
    x = np.arange(len(wells))
    width = 0.35

    for prefix, ylabel, limit in metrics:
        fig, ax = plt.subplots(figsize=(5, 4))
        ini_vals = [row_ini[f"{prefix}_{w}"] for w in wells]
        opt_vals = [row_opt[f"{prefix}_{w}"] for w in wells]
        ax.bar(x - width / 2, ini_vals, width, label="Initial", color="tab:red", alpha=0.85)
        ax.bar(x + width / 2, opt_vals, width, label="Optimal", color="tab:blue", alpha=0.85)
        if limit is not None:
            ax.axhline(limit, color="black", linestyle="--", lw=1.5, label=f"Limit ({limit})")
        ax.set_xticks(x)
        ax.set_xticklabels(wells, fontsize=12)
        ax.set_ylabel(ylabel, fontsize=12)
        ax.tick_params(axis="y", labelsize=11)
        data_max = max(ini_vals + opt_vals)
        if ylim_overrides and prefix in ylim_overrides:
            # fixed range ensures both cases are on the same scale
            y_min, y_max = ylim_overrides[prefix]
        else:
            y_min = min(ini_vals + opt_vals)
            # ymax gives exactly 20% of the displayed range as headroom for the legend
            y_max = data_max + 0.25 * (data_max - y_min)
        ax.set_ylim(y_min, y_max)
        ax.legend(fontsize=10)
        fig.tight_layout()
        out_path = output_dir / f"{prefix}.png"
        fig.savefig(out_path, dpi=180)
        plt.close(fig)
        print(f"Saved {out_path}")


if __name__ == "__main__":
    script_dir = Path(__file__).resolve().parent
    results_base = (
        script_dir.parents[3]
        / "docs"
        / "source"
        / "geothermal"
        / "well_trajectory"
        / "well_trajectory"
        / "results"
    )

    # Update these paths to point to your experiment output directories.
    # Defaults match the case_name in the two EVEREST configs of this tutorial.
    _EVEREST_OUTPUT = script_dir.parent / "well_trajectory" / "everest" / "output"
    _UNCONSTRAINED_ROOT = _EVEREST_OUTPUT / "WELLTRAJECTORY_EXP"
    _CONSTRAINED_ROOT = _EVEREST_OUTPUT / "WELLTRAJECTORY_EXP_CONSTRAINTS_8"

    cases = [
        {
            "root": _UNCONSTRAINED_ROOT,
            "batches": [0, 9],
            "outdir": results_base / "unconstrained",
            "title": "Unconstrained optimization",
        },
        {
            "root": _CONSTRAINED_ROOT,
            "batches": [0, 7],
            "outdir": results_base / "constrained",
            "title": "Constrained optimization",
        },
    ]

    # shared ylims so unconstrained and constrained plots are directly comparable
    _ylim_overrides: dict[str, tuple[float, float]] = {
        "max_dogleg_severity": (0, 6),
        "max_inclination": (0, 55),
        "ddi": (4, 7),
        "length": (2850, 3020),
        "length_in_reservoir": (0, 320),
    }

    for case in cases:
        outdir = case["outdir"]
        data_dir = outdir / "data" / "optimization"
        plots_dir = outdir / "plots" / "optimization"
        (outdir / "plots" / "trajectories").mkdir(parents=True, exist_ok=True)
        data_dir.mkdir(parents=True, exist_ok=True)
        plots_dir.mkdir(parents=True, exist_ok=True)
        df = build_constraints_table(
            root=case["root"],
            batches=case["batches"],
            preferred_realization=1,
        )
        csv_path = data_dir / "constraints.csv"
        df.to_csv(csv_path, index=False)
        print(f"Saved {csv_path}")
        plot_constraints(
            csv_path=csv_path,
            output_dir=plots_dir,
            batch_initial=case["batches"][0],
            batch_optimal=case["batches"][-1],
            ylim_overrides=_ylim_overrides,
            title=case["title"],
        )
