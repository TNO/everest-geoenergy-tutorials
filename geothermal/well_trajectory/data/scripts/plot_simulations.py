
from __future__ import annotations

from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from resdata.summary import Summary


def _find_summary_base(evaluation_dir: Path) -> Path:
    """Return base path for Summary (without .UNSMRY extension)."""

    unsmry_files = sorted(evaluation_dir.rglob("*.UNSMRY"))
    if not unsmry_files:
        raise FileNotFoundError(f"No .UNSMRY file found under {evaluation_dir}")
    return unsmry_files[0].with_suffix("")


def read_results(filename: Path) -> pd.DataFrame:
    """Reading results from single experiment."""

    results = pd.read_fwf(
        filename,
        header=list(range(3)),
        skip_blank_lines=False,
        # Avoid wrongly inferred first-column width for this wrapped text table.
        infer_nrows=int(1e9),
    )

    results.columns = [
        "-".join([sc for sc in c if not str(sc).startswith("Unnamed")])
        for c in results.columns
    ]
    results.columns = results.columns.str.removeprefix("Constraint-")
    results.columns = results.columns.str.removeprefix("Scaled-Control-")
    results.columns = results.columns.str.removeprefix("Objective-")
    results.columns = results.columns.str.rstrip("-")

    batch_col = next((c for c in results.columns if c.startswith("Batch")), None)
    if batch_col is None:
        raise ValueError(f"Could not find batch column in {filename}")

    results[batch_col] = pd.to_numeric(results[batch_col], errors="coerce")
    results = results[results[batch_col].notna()].copy()
    results[batch_col] = results[batch_col].astype(int)

    return results


def plot_objective_evolution(
    results_path: Path,
    output_dir: Path,
    objective_xrange: tuple[float, float] | None = None,
    objective_yrange: tuple[float, float] | None = None,
) -> None:
    """Plot the evolution of the objective function over optimization batches."""
    df = read_results(results_path)

    batch_col = next((c for c in df.columns if c.startswith("Batch")), None)
    objective_col = "npv" if "npv" in df.columns else None
    if objective_col is None:
        objective_col = next((c for c in df.columns if "npv" in c.lower()), None)
    if batch_col is None or objective_col is None:
        raise ValueError(
            f"Could not find batch/objective columns in {results_path}. "
            f"Found columns: {list(df.columns)}"
        )

    current_best = float("-inf")
    accepted_batches = []
    accepted_values = []
    rejected_batches = []
    rejected_values = []

    for _, row in df.iterrows():
        obj = float(row[objective_col])
        batch = int(row[batch_col])
        if obj > current_best:
            current_best = obj
            accepted_batches.append(batch)
            accepted_values.append(obj)
        else:
            rejected_batches.append(batch)
            rejected_values.append(obj)

    csv_out = output_dir / "data" / "optimization" / "npv.csv"
    csv_out.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame({
        "batch": accepted_batches + rejected_batches,
        "npv": accepted_values + rejected_values,
        "accepted": [True] * len(accepted_batches) + [False] * len(rejected_batches),
    }).sort_values("batch").to_csv(csv_out, index=False)
    print(f"Saved {csv_out}")

    fig, ax = plt.subplots(figsize=(9, 5))
    ax.plot(
        accepted_batches,
        accepted_values,
        "--",
        color="tab:blue",
        lw=1.5,
        label="_nolegend_",
    )
    ax.plot(accepted_batches, accepted_values, "o", color="tab:blue", label="Accepted")
    ax.plot(rejected_batches, rejected_values, "o", color="tab:red", label="Rejected")
    ax.set_xlabel("Batch", fontsize=14)
    ax.set_ylabel("Average objective (NPV) [EUR]", fontsize=14)
    ax.tick_params(axis="both", labelsize=12)
    if objective_xrange is not None:
        ax.set_xlim(objective_xrange[0], objective_xrange[1])
    if objective_yrange is not None:
        ax.set_ylim(objective_yrange[0], objective_yrange[1])
    ax.legend(fontsize=12)
    fig.tight_layout()

    output_path = output_dir / "plots" / "optimization" / "npv.png"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=180)
    plt.close(fig)
    print(f"Saved {output_path}")


def _time_years(smry: Summary):
    """Return simulation dates from UNSMRY."""

    return pd.to_datetime(smry.dates)


def _load_keyword_series(evaluation_dir: Path, keyword: str):
    """Load time and keyword vectors for one evaluation directory."""

    base = _find_summary_base(evaluation_dir)
    smry = Summary(str(base))
    available = smry.keys()
    if keyword not in available:
        raise KeyError(f"Keyword {keyword} not available in {base}.UNSMRY")
    return _time_years(smry), smry.numpy_vector(keyword)


def _keyword_ylabel(keyword: str) -> str:
    """Return a display label with units for each keyword."""

    parts = keyword.split(":")
    prefix = parts[0]
    well = parts[1] if len(parts) > 1 else ""
    labels = {
        "WWPR": "production rate [m$^3$/d]",
        "WBHP": "pressure [bar]",
        "WTPCHEA": "production temperature [C]",
        "WTICHEA": "injection temperature [C]",
    }
    base_label = labels.get(prefix, keyword)
    if well:
        return f"{well} {base_label}"
    return base_label


def _plot_statistics(ax, series_list: list[pd.Series]) -> None:
    """Plot min-max band and mean/P25/P75 statistics for an ensemble."""

    if not series_list:
        return

    clean_series = []
    for s in series_list:
        s_sorted = s.sort_index()
        s_sorted = s_sorted.groupby(level=0).mean()
        clean_series.append(s_sorted)

    stack_df = pd.concat(clean_series, axis=1, join="inner").sort_index()
    if stack_df.empty:
        return

    v_min = stack_df.min(axis=1, skipna=True)
    v_max = stack_df.max(axis=1, skipna=True)
    v_p25 = stack_df.quantile(0.25, axis=1)
    v_p75 = stack_df.quantile(0.75, axis=1)
    v_mean = stack_df.mean(axis=1, skipna=True)
    x_values = stack_df.index

    ax.fill_between(x_values, v_min, v_max, color="0.7", alpha=0.25, zorder=1)
    ax.plot(x_values, v_p25, "--", color="0.25", lw=1.2, zorder=2)
    ax.plot(x_values, v_p75, "--", color="0.25", lw=1.2, zorder=2)
    ax.plot(x_values, v_mean, "-", color="black", lw=2.0, zorder=3)


def _plot_statistics_only(ax, series_list: list[pd.Series], color: str) -> None:
    """Plot only ensemble statistics using a color theme for one panel."""

    if not series_list:
        return

    clean_series = []
    for s in series_list:
        s_sorted = s.sort_index()
        s_sorted = s_sorted.groupby(level=0).mean()
        clean_series.append(s_sorted)

    stack_df = pd.concat(clean_series, axis=1, join="inner").sort_index()
    if stack_df.empty:
        return

    v_min = stack_df.min(axis=1, skipna=True)
    v_max = stack_df.max(axis=1, skipna=True)
    v_p25 = stack_df.quantile(0.25, axis=1)
    v_p75 = stack_df.quantile(0.75, axis=1)
    v_mean = stack_df.mean(axis=1, skipna=True)
    x_values = stack_df.index

    ax.fill_between(x_values, v_min, v_max, color=color, alpha=0.18, label="Min-Max")
    ax.plot(x_values, v_p25, "--", color=color, lw=1.2, label="P25")
    ax.plot(x_values, v_p75, "--", color=color, lw=1.2, label="P75")
    ax.plot(x_values, v_mean, "-", color=color, lw=2.0, label="Mean")


def plot_initial_vs_optimal(
    output_dir: Path,
    initial_pattern: Path,
    optimal_pattern: Path,
    realizations_to_plot: list[int],
    keys: list[str],
    keyword_ranges: dict[str, tuple[float, float]],
    time_range: tuple[str, str] | None = None,
    date_xticks: list[str] | None = None,
) -> None:
    """Plot side-by-side initial and optimal profiles for each requested keyword."""

    for keyword in keys:
        fig, axes = plt.subplots(1, 2, figsize=(14, 5), sharey=True)
        legend_handles = []
        legend_labels = []

        for r in realizations_to_plot:
            ini_eval = Path(str(initial_pattern).format(r=r))
            opt_eval = Path(str(optimal_pattern).format(r=r))

            t_ini, y_ini = _load_keyword_series(ini_eval, keyword)
            t_opt, y_opt = _load_keyword_series(opt_eval, keyword)

            axes[0].plot(t_ini, y_ini, alpha=0.8, label=f"realization-{r}")
            handle = axes[1].plot(t_opt, y_opt, alpha=0.8, label=f"realization-{r}")[0]
            legend_handles.append(handle)
            legend_labels.append(f"realization-{r}")

        for ax in axes:
            ax.set_xlabel("Date", fontsize=16)
            ax.tick_params(axis="both", labelsize=14)
            if date_xticks is not None:
                ax.set_xticks(pd.to_datetime(date_xticks))
            if time_range is not None:
                ax.set_xlim(mdates.date2num(pd.to_datetime(time_range[0])), mdates.date2num(pd.to_datetime(time_range[1])))
            ylim = keyword_ranges.get(keyword)
            if ylim is not None:
                ax.set_ylim(ylim[0], ylim[1])
        ylabel = _keyword_ylabel(keyword)
        axes[0].set_ylabel(ylabel, fontsize=16)
        axes[1].set_ylabel(ylabel, fontsize=16)
        axes[1].tick_params(axis="y", labelleft=True)
        fig.legend(
            legend_handles,
            legend_labels,
            loc="upper left",
            bbox_to_anchor=(0.78, 0.94),
            fontsize=13,
            frameon=True,
        )

        fig.tight_layout(rect=(0.0, 0.0, 0.78, 1.0))
        safe_keyword = keyword.replace(":", "_")
        out_path = output_dir / "plots" / "summaries" / f"{safe_keyword}.png"
        out_path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(out_path, dpi=180, bbox_inches="tight")
        plt.close(fig)
        print(f"Saved {out_path}")


def plot_initial_only_lines(
    output_dir: Path,
    initial_pattern: Path,
    realizations_to_plot: list[int],
    keys: list[str],
    keyword_ranges: dict[str, tuple[float, float]],
    time_range: tuple[str, str] | None = None,
    date_xticks: list[str] | None = None,
    enable_legend: bool = True,
    legend_keywords: set[str] | None = None,
) -> None:
    """Plot only initial-solution line profiles and save one figure per keyword."""

    for keyword in keys:
        fig, ax = plt.subplots(figsize=(7, 5))

        for r in realizations_to_plot:
            ini_eval = Path(str(initial_pattern).format(r=r))
            t_ini, y_ini = _load_keyword_series(ini_eval, keyword)
            ax.plot(t_ini, y_ini, alpha=0.8, label=f"realization-{r}")

        ax.set_xlabel("Date", fontsize=16)
        ax.tick_params(axis="both", labelsize=14)
        if date_xticks is not None:
            ax.set_xticks(pd.to_datetime(date_xticks))
        if time_range is not None:
            ax.set_xlim(mdates.date2num(pd.to_datetime(time_range[0])), mdates.date2num(pd.to_datetime(time_range[1])))
        ylim = keyword_ranges.get(keyword)
        if ylim is not None:
            ax.set_ylim(ylim[0], ylim[1])

        ax.set_ylabel(_keyword_ylabel(keyword), fontsize=16)
        show_legend = enable_legend and (
            legend_keywords is None or keyword in legend_keywords
        )
        if show_legend:
            ax.legend(loc="best", fontsize=12, frameon=True)

        fig.tight_layout()
        safe_keyword = keyword.replace(":", "_")
        out_path = output_dir / f"{safe_keyword}_initial.png"
        out_path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(out_path, dpi=180, bbox_inches="tight")
        plt.close(fig)
        print(f"Saved {out_path}")


def plot_initial_vs_optimal_statistics(
    output_dir: Path,
    initial_pattern: Path,
    optimal_pattern: Path,
    realizations_to_plot: list[int],
    keys: list[str],
    keyword_ranges: dict[str, tuple[float, float]],
    time_range: tuple[str, str] | None = None,
    date_xticks: list[str] | None = None,
) -> None:
    """Create additional plots with statistics only for initial and optimal ensembles."""

    for keyword in keys:
        fig, axes = plt.subplots(1, 2, figsize=(14, 5), sharey=True)
        ini_series = []
        opt_series = []

        for r in realizations_to_plot:
            ini_eval = Path(str(initial_pattern).format(r=r))
            opt_eval = Path(str(optimal_pattern).format(r=r))

            t_ini, y_ini = _load_keyword_series(ini_eval, keyword)
            t_opt, y_opt = _load_keyword_series(opt_eval, keyword)
            ini_series.append(pd.Series(np.asarray(y_ini, dtype=float), index=pd.to_datetime(t_ini)))
            opt_series.append(pd.Series(np.asarray(y_opt, dtype=float), index=pd.to_datetime(t_opt)))

        _plot_statistics_only(axes[0], ini_series, color="tab:red")
        _plot_statistics_only(axes[1], opt_series, color="tab:blue")

        # save ensemble statistics to CSV
        for label, series_list in (("initial", ini_series), ("optimal", opt_series)):
            stack = pd.concat(series_list, axis=1, join="inner").sort_index()
            stats = pd.DataFrame({
                "date": stack.index,
                "mean": stack.mean(axis=1),
                "p25": stack.quantile(0.25, axis=1),
                "p75": stack.quantile(0.75, axis=1),
                "min": stack.min(axis=1),
                "max": stack.max(axis=1),
            })
            safe_keyword = keyword.replace(":", "_")
            csv_out = output_dir / "data" / "summaries" / f"{safe_keyword}_{label}_stats.csv"
            csv_out.parent.mkdir(parents=True, exist_ok=True)
            stats.to_csv(csv_out, index=False)
            print(f"Saved {csv_out}")

        for ax in axes:
            ax.set_xlabel("Date", fontsize=16)
            ax.tick_params(axis="both", labelsize=14)
            if date_xticks is not None:
                ax.set_xticks(pd.to_datetime(date_xticks))
            if time_range is not None:
                ax.set_xlim(mdates.date2num(pd.to_datetime(time_range[0])), mdates.date2num(pd.to_datetime(time_range[1])))
            ylim = keyword_ranges.get(keyword)
            if ylim is not None:
                ax.set_ylim(ylim[0], ylim[1])

        yLabel = _keyword_ylabel(keyword)
        axes[0].set_ylabel(yLabel, fontsize=16)
        axes[1].set_ylabel(yLabel, fontsize=16)
        axes[1].tick_params(axis="y", labelleft=True)
        axes[0].legend(loc="lower right", fontsize=13, frameon=True)
        axes[1].legend(loc="lower right", fontsize=13, frameon=True)

        fig.tight_layout()
        safe_keyword = keyword.replace(":", "_")
        out_path = output_dir / "plots" / "summaries" / f"{safe_keyword}_stats.png"
        out_path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(out_path, dpi=180, bbox_inches="tight")
        plt.close(fig)
        print(f"Saved {out_path}")


def _run_case(
    root: Path,
    opt_batch: int,
    case_outdir: Path,
    initial_source_root: Path,
    initial_source_batch: int,
    write_initial_only: bool,
    initial_images_outdir: Path,
    realizations: list[int],
    keywords: list[str],
    keyword_ranges: dict[str, tuple[float, float]],
    objective_xrange: tuple[float, float] | None = None,
    objective_yrange: tuple[float, float] | None = None,
    time_range: tuple[str, str] | None = None,
    date_xticks: list[str] | None = None,
) -> None:
    """Generate optimization and initial-vs-optimal comparison plots for one experiment case."""
    results_opt = root / "optimization_output" / "results.txt"
    batch_ini = (
        initial_source_root
        / "simulation_output"
        / f"batch_{initial_source_batch}"
        / "realization-{r}"
        / "evaluation_0"
    )
    batch_opt = root / "simulation_output" / f"batch_{opt_batch}" / "realization-{r}" / "evaluation_0"

    case_outdir.mkdir(parents=True, exist_ok=True)
    (case_outdir / "data" / "optimization").mkdir(parents=True, exist_ok=True)
    (case_outdir / "data" / "summaries").mkdir(parents=True, exist_ok=True)
    (case_outdir / "plots" / "optimization").mkdir(parents=True, exist_ok=True)
    (case_outdir / "plots" / "summaries").mkdir(parents=True, exist_ok=True)
    (case_outdir / "plots" / "trajectories").mkdir(parents=True, exist_ok=True)
    plot_objective_evolution(
        results_opt,
        case_outdir,
        objective_xrange=objective_xrange,
        objective_yrange=objective_yrange,
    )

    plot_initial_vs_optimal(
        output_dir=case_outdir,
        initial_pattern=batch_ini,
        optimal_pattern=batch_opt,
        realizations_to_plot=realizations,
        keys=keywords,
        keyword_ranges=keyword_ranges,
        time_range=time_range,
        date_xticks=date_xticks,
    )
    plot_initial_vs_optimal_statistics(
        output_dir=case_outdir,
        initial_pattern=batch_ini,
        optimal_pattern=batch_opt,
        realizations_to_plot=realizations,
        keys=keywords,
        keyword_ranges=keyword_ranges,
        time_range=time_range,
        date_xticks=date_xticks,
    )
    if write_initial_only:
        plot_initial_only_lines(
            output_dir=initial_images_outdir,
            initial_pattern=batch_ini,
            realizations_to_plot=realizations,
            keys=keywords,
            keyword_ranges=keyword_ranges,
            time_range=time_range,
            date_xticks=date_xticks,
            enable_legend=True,
            legend_keywords={"WTICHEA:INJ2"},
        )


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
    initial_images_dir = (
        script_dir.parents[3]
        / "docs"
        / "source"
        / "geothermal"
        / "well_trajectory"
        / "appendix"
        / "images"
    )

    _realizations = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
    _keywords = ["WWPR:PRD2", "WBHP:PRD2", "WTPCHEA:PRD2", "WTICHEA:INJ2"]
    _keyword_ranges: dict[str, tuple[float, float]] = {
        "WBHP:PRD2": (218.0, 242.0),
        "WTPCHEA:PRD2": (68.0, 102.0),
    }

    # Update these paths to point to your experiment output directories.
    # Defaults match the case_name in the two EVEREST configs of this tutorial.
    _EVEREST_OUTPUT = script_dir.parent / "well_trajectory" / "everest" / "output"
    _UNCONSTRAINED_ROOT = _EVEREST_OUTPUT / "WELLTRAJECTORY_EXP"
    _CONSTRAINED_ROOT = _EVEREST_OUTPUT / "WELLTRAJECTORY_EXP_CONSTRAINTS_8"

    # Initial guess source can be chosen independently from optimization case.
    # For this tutorial setup we use batch_0 from the unconstrained case.
    _INITIAL_SOURCE_ROOT = _UNCONSTRAINED_ROOT
    _INITIAL_SOURCE_BATCH = 0

    # unconstrained
    _run_case(
        root=_UNCONSTRAINED_ROOT,
        opt_batch=9,
        case_outdir=results_base / "unconstrained",
        initial_source_root=_INITIAL_SOURCE_ROOT,
        initial_source_batch=_INITIAL_SOURCE_BATCH,
        write_initial_only=True,
        initial_images_outdir=initial_images_dir,
        realizations=_realizations,
        keywords=_keywords,
        keyword_ranges=_keyword_ranges,
    )

    # constrained
    _run_case(
        root=_CONSTRAINED_ROOT,
        opt_batch=7,
        case_outdir=results_base / "constrained",
        initial_source_root=_INITIAL_SOURCE_ROOT,
        initial_source_batch=_INITIAL_SOURCE_BATCH,
        write_initial_only=False,
        initial_images_outdir=initial_images_dir,
        realizations=_realizations,
        keywords=_keywords,
        keyword_ranges=_keyword_ranges,
    )
