from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


def _read_cashflow_metric(evaluation_dir: Path) -> dict[str, float]:
    """Read key economic metrics from cashflow.csv in one evaluation directory."""
    csv_path = evaluation_dir / "cashflow.csv"
    if not csv_path.exists():
        raise FileNotFoundError(f"No cashflow.csv in {evaluation_dir}")
    df = pd.read_csv(csv_path, index_col=0)
    return {
        "mean_power_MW": df["enPower[MW]"].mean(),
        "capex_euro": df["capex[euro]"].iloc[0],
    }


def plot_economics(
    output_dir: Path,
    initial_pattern: Path,
    optimal_pattern: Path,
    realizations_to_plot: list[int],
    data_dir: Path | None = None,
) -> None:
    """Box plots of key economic metrics comparing initial vs optimal ensemble."""
    metrics = [
        ("mean_power_MW", "Mean thermal power [MW]"),
        ("capex_euro", "CAPEX [EUR]"),
    ]
    ini_data: dict[str, list[float]] = {m[0]: [] for m in metrics}
    opt_data: dict[str, list[float]] = {m[0]: [] for m in metrics}

    for r in realizations_to_plot:
        ini_eval = Path(str(initial_pattern).format(r=r))
        opt_eval = Path(str(optimal_pattern).format(r=r))
        ini_metrics = _read_cashflow_metric(ini_eval)
        opt_metrics = _read_cashflow_metric(opt_eval)
        for key, _ in metrics:
            ini_data[key].append(ini_metrics[key])
            opt_data[key].append(opt_metrics[key])

    if data_dir is not None:
        data_dir.mkdir(parents=True, exist_ok=True)
        for key, _ in metrics:
            csv_path = data_dir / f"{key}.csv"
            pd.DataFrame({
                "realization": realizations_to_plot,
                "initial": ini_data[key],
                "optimal": opt_data[key],
            }).to_csv(csv_path, index=False)
            print(f"Saved {csv_path}")

    output_dir.mkdir(parents=True, exist_ok=True)
    for key, ylabel in metrics:
        fig, ax = plt.subplots(figsize=(5, 4))
        bp = ax.boxplot(
            [ini_data[key], opt_data[key]],
            tick_labels=["Initial", "Optimal"],
            patch_artist=True,
            medianprops=dict(color="black", lw=2),
        )
        for patch, color in zip(bp["boxes"], ["tab:red", "tab:blue"]):
            patch.set_facecolor(color)
        ax.set_ylabel(ylabel, fontsize=12)
        ax.tick_params(axis="both", labelsize=11)
        fig.tight_layout()
        out_path = output_dir / f"{key}.png"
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

    _realizations = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]

    cases = [
        {
            "root": _UNCONSTRAINED_ROOT,
            "opt_batch": 9,
            "outdir": results_base / "unconstrained",
        },
        {
            "root": _CONSTRAINED_ROOT,
            "opt_batch": 7,
            "outdir": results_base / "constrained",
        },
    ]

    for case in cases:
        root = case["root"]
        opt_batch = case["opt_batch"]
        outdir = case["outdir"]
        batch_ini = root / "simulation_output" / "batch_0" / "realization-{r}" / "evaluation_0"
        batch_opt = root / "simulation_output" / f"batch_{opt_batch}" / "realization-{r}" / "evaluation_0"
        (outdir / "plots" / "trajectories").mkdir(parents=True, exist_ok=True)
        plot_economics(
            output_dir=outdir / "plots" / "optimization",
            initial_pattern=batch_ini,
            optimal_pattern=batch_opt,
            realizations_to_plot=_realizations,
            data_dir=outdir / "data" / "optimization",
        )
