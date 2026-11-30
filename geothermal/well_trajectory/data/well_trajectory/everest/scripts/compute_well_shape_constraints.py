#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script to calculate well shape and length constraints.
"""

import os
import glob
import math
import json
import dataclasses
import numpy as np
import pandas as pd
import lasio as li
import argparse
from pathlib import Path
import yaml


@dataclasses.dataclass
class Well:
    name: str
    kickoff_depth: float = 0

    def __post_init__(self):
        """Read well deviation file and calculate well shape and length constraints"""
        self.trajectory = self._read_dev()
        self.trajectory = self._calculate_azimuths_and_inclinations(self.trajectory)
        self.trajectory = self._angle_changes(self.trajectory)
        self.trajectory_coarse = self._calculate_trajectory_coarse(self.trajectory)
        self.trajectory_coarse = self._calculate_step_out(self.trajectory_coarse)
        self.trajectory_coarse = self._calculate_buildrate(self.trajectory_coarse)
        self.trajectory_coarse = self._calculate_turnrate(
            self.trajectory_coarse, self.kickoff_depth
        )
        self.trajectory_coarse = self._calculate_doglegs(self.trajectory_coarse)
        self._read_las()
        self._calculate_lengths()

    def _check_dev(self):
        """Check if well deviation file exists and it is formated correctly"""
        self.filename_dev = f"wellpaths/{self.name}.dev"
        if not os.path.exists(self.filename_dev):
            raise ValueError(f"File {self.filename_dev} does not exist.")
        with open(self.filename_dev, "r") as f:
            next(f)  # skip the first row
            next(f)  # skip the second row
            first_line = f.readline()
            columns = first_line.split()
            if len(columns) < 4:
                raise ValueError(
                    "File must have at least 4 columns separated with whitespace."
                )

    def _read_dev(self) -> pd.DataFrame:
        """Read well deviation file (ResInsight format)"""
        self._check_dev()
        if not os.path.exists(self.filename_dev):
            raise ValueError(f"File {self.filename_dev} does not exist.")
        with open(self.filename_dev, "r") as f:
            trajectory = pd.read_csv(
                self.filename_dev,
                header=None,
                sep="\\s+",
                skiprows=2,
                skipfooter=2,
                engine="python",
            )
            trajectory.columns = ["X", "Y", "TVDMSL", "MDMSL"]
            return trajectory

    def _calculate_trajectory_coarse(self, trajectory):
        """Calculate trajectory every 30 meters"""
        trajectory_coarse = trajectory[trajectory["MDMSL"] % 30 == 0].copy()
        if trajectory_coarse.empty:
            self.trajectory_coarse_found = False
        elif trajectory_coarse.shape[0] < 2:
            self.trajectory_coarse_found = False
        elif not (
            trajectory_coarse.iloc[0]["MDMSL"] == 0
            and trajectory_coarse.iloc[1]["MDMSL"] == 30
        ):
            self.trajectory_coarse_found = False
        else:
            self.trajectory_coarse_found = True
        if not self.trajectory_coarse_found:
            trajectory_coarse = trajectory.copy()
        return trajectory_coarse

    def write_csv(self, filename, trajectory):
        """Write well trajectory to csv file"""
        from tabulate import tabulate
        def to_fwf(df, fname):
            content = tabulate(df.values.tolist(), list(df.columns), tablefmt="plain")
            open(fname, "w").write(content)
        to_fwf(trajectory, filename)

    def _num_points(self, trajectory):
        """Return number of points in well trajectory"""
        return trajectory.shape[0]

    def _get_xyz(self, trajectory) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Return x, y and z coordinates of well trajectory"""
        x = np.asarray(trajectory["X"].values)
        y = np.asarray(trajectory["Y"].values)
        z = np.asarray(trajectory["TVDMSL"].values)
        return x, y, z

    def _calculate_diffs(self, trajectory) -> np.ndarray:
        """Calculate differences between consecutive points in the well trajectory"""
        x, y, z = self._get_xyz(trajectory)
        return np.array([x[1:] - x[:-1], y[1:] - y[:-1], z[1:] - z[:-1]])

    def _radians_to_degrees(self, radians):
        """Convert radians to degrees"""
        return radians * 180 / math.pi

    def _degrees_to_radians(self, degrees):
        """Convert degrees to radians"""
        return degrees * math.pi / 180

    def _calculate_inclinations(self, diffs, trajectory) -> pd.DataFrame:
        """Calculate inclination for each consecutive points of well trajectory"""
        vec_z = np.array([0, 0, 1])
        inclinations = np.empty(self._num_points(trajectory), dtype=np.float64)
        inclinations[:-1] = np.arctan2(
            np.linalg.norm(np.cross(diffs, vec_z, axis=0), axis=0),
            np.dot(vec_z, diffs),
        )
        inclinations[-1] = inclinations[-2]
        trajectory.loc[:, "INCL"] = self._radians_to_degrees(inclinations)
        return trajectory

    def _calculate_azimuth(self, diffs, abs_diffs, index) -> float:
        """Calculate azimuth for a given two consecutive points of well trajectory"""
        EPSILON = 1e-5
        if (abs_diffs[0][index] > EPSILON) & (abs_diffs[1][index] > EPSILON):
            azimuth = np.arctan2(
                np.dot([1, 0, 0], diffs[:, index]), np.dot([0, 1, 0], diffs[:, index])
            )
        elif (
            (abs_diffs[0][index] < EPSILON)
            & (abs_diffs[1][index] >= EPSILON)
            & (diffs[1, index] <= 0)
        ):
            azimuth =  math.pi
        elif (
            (abs_diffs[0][index] >= EPSILON)
            & (abs_diffs[1][index] < EPSILON)
            & (diffs[0, index] > 0)
        ):
            azimuth =  math.pi / 2
        elif (
            (abs_diffs[0][index] >= EPSILON)
            & (abs_diffs[1][index] < EPSILON)
            & (diffs[0, index] <= 0)
        ):
            azimuth =  3 * math.pi / 2
        else:
            azimuth =  0.0
        
        return azimuth

    def _calculate_azimuths(self, diffs, trajectory):
        """Calculate azimuths for each consecutive points of well trajectory"""
        azimuths = np.zeros(self._num_points(trajectory), dtype=np.float64)
        abs_diffs = np.abs(diffs)
        for i in range(self._num_points(trajectory) - 1):
            azimuths[i] = self._calculate_azimuth(diffs, abs_diffs, i)
        azimuths[-1] = azimuths[-2]
        trajectory.loc[:, "AZIM"] = self._radians_to_degrees(azimuths)
        return trajectory

    def _calculate_azimuths_and_inclinations(self, trajectory) -> pd.DataFrame:
        """Calculate azimuths and inclinations for each consecutive points of well trajectory"""
        diffs = self._calculate_diffs(trajectory)
        trajectory = self._calculate_inclinations(diffs, trajectory)
        trajectory = self._calculate_azimuths(diffs, trajectory)
        return trajectory

    @property
    def max_inclination(self) -> float:
        """Calculate maximum inclination along the well"""
        return float(np.max(self.trajectory_coarse["INCL"]))

    @property
    def max_abs_azimuth(self) -> float:
        """Calculate maximum absolute azimuth along the well"""
        return float(np.max(abs(self.trajectory_coarse["AZIM"])))

    def _calculate_step_out(self, trajectory):
        """Calculate stepout at every point of well trajectory"""
        trajectory["STEPOUT"] = np.sqrt(
            (trajectory["X"] - trajectory.iloc[0]["X"]) ** 2
            + (trajectory["Y"] - trajectory.iloc[0]["Y"]) ** 2
        )
        return trajectory

    @property
    def max_stepout(self) -> float:
        """Calculate maximum stepout along the well"""
        return float(np.max(abs(self.trajectory_coarse["STEPOUT"])))

    @property
    def max_true_vertical_depth(self) -> float:
        """Calculate maximum true vertical depth"""
        return float(np.max(self.trajectory["TVDMSL"]))

    def _calculate_buildrate(self, trajectory) -> pd.DataFrame:
        """Calculate build rate for each consecutive points of well trajectory"""
        inclinations = trajectory["INCL"].values
        buildrates = np.empty(len(inclinations), dtype=np.float64)
        buildrates[0] = 0.0
        # assumed trajectory resolution of 30 meters (trajectory_coarse)
        buildrates[1:] = abs(inclinations[1:] - inclinations[:-1])
        trajectory.loc[:, "BUR"] = buildrates
        return trajectory

    @property
    def max_buildrate(self) -> float:
        """Calculate maximum build rate along the well"""
        return float(np.max(abs(self.trajectory_coarse["BUR"])))

    def _calculate_turnrate(self, trajectory, kickoff_depth: float) -> pd.DataFrame:
        """Calculate build rate for each consecutive points of well trajectory"""
        def same_sign(a, b):
            return (a * b) >= 0
        azimuths = trajectory["AZIM"].values
        turnrates = np.empty(len(azimuths), dtype=np.float64)
        turnrates[0] = 0.0
        # assumed trajectory resolution of 30 meters (trajectory_coarse)
        for i, idx in enumerate(trajectory.index[1:]):
            if trajectory.loc[idx, "TVDMSL"] <= kickoff_depth:
                turnrates[i+1] = 0
            else: 
                if same_sign(azimuths[i+1],azimuths[i]):
                    turnrates[i+1] = abs(azimuths[i+1] - azimuths[i]) 
                else:
                    diff1 = abs(azimuths[i+1]) + abs(azimuths[i+1]) 
                    diff2 = 360 - diff1
                    turnrates[i+1] = min(diff1,diff2)
        trajectory.loc[:, "TR"] = turnrates
        return trajectory

    @property
    def max_turnrate(self) -> float:
        """Calculate maximum turn rate along the well"""
        return float(np.max(abs(self.trajectory_coarse["TR"])))

    def _calculate_dogleg_angles(self, trajectory) -> np.ndarray:
        """Calculate dogleg angles for each consecutive points of well trajectory"""
        inclinations = self._degrees_to_radians(trajectory["INCL"].values)
        azimuths = self._degrees_to_radians(trajectory["AZIM"].values)
        angles = np.empty(len(inclinations), dtype=np.float64)
        angles[0] = 0.0
        angles[1:] = 2 * np.arcsin(
            np.sqrt(
                np.sin((inclinations[1:] - inclinations[:-1]) / 2) ** 2
                + np.sin(inclinations[:-1])
                * np.sin(inclinations[1:])
                * (np.sin((azimuths[1:] - azimuths[:-1]) / 2) ** 2)
            )
        )
        return angles

    def _calculate_interval_lengths(self, trajectory) -> np.ndarray:
        """Calculate interval lengths for each consecutive points of well trajectory"""
        return trajectory["MDMSL"].values[1:] - trajectory["MDMSL"].values[:-1]

    def _calculate_doglegs(self, trajectory):
        """Calculate dogleg severities for each consecutive points of well trajectory"""
        dogleg_angles = self._calculate_dogleg_angles(trajectory)
        interval_lengths = self._calculate_interval_lengths(trajectory)
        severities = np.empty(len(dogleg_angles), dtype=np.float64)
        severities[0] = 0.0
        severities[1:] = (
            30.48
            * self._radians_to_degrees(dogleg_angles[1:])
            / interval_lengths[: len(dogleg_angles) - 1]
        )
        trajectory.loc[:, "DLS"] = severities
        return trajectory

    @property
    def max_dogleg_severity(self) -> float:
        """Calculate maximum dogleg severity along the well"""
        return float(np.max(self.trajectory_coarse["DLS"]))

    def _angle_changes(self, trajectory):
        """Calculate angle changes between consecutive points of well trajectory"""
        inclinations = self._degrees_to_radians(trajectory["INCL"].values)
        azimuths = self._degrees_to_radians(trajectory["AZIM"].values)
        angle_changes = np.empty(len(inclinations), dtype=np.float64)
        angle_changes[0] = 0.0
        angle_changes[1:] = np.arccos(
            np.cos(inclinations[1:] - inclinations[:-1])
            - np.sin(inclinations[:-1])
            * np.sin(inclinations[1:])
            * (1 - np.cos(azimuths[1:] - azimuths[:-1]))
        )
        angle_changes = self._radians_to_degrees(angle_changes)
        trajectory.loc[:, "AC"] = angle_changes
        return trajectory

    def _check_las(self):
        """Check if LAS file exists"""
        filenames_las = glob.glob(f"{self.name}-*.las")
        # we expect only one file or no file for each well
        if filenames_las:
            self.filename_las = filenames_las[0]
        else:
            self.filename_las = ""

    def _read_las(self):
        self._check_las()
        if self.filename_las:
            with open(self.filename_las, "r") as f:
                logs = li.read(self.filename_las)
                self.logs = logs.df().reset_index()

    def _calculate_lengths(self):
        """Calculate lengths from log data"""
        if self.filename_las:
            # las file exists
            if not self.logs.empty:
                # well in the reservoir
                md_begin = self.logs.loc[self.logs.index[0], "DEPTH"]
                md_end = self.logs.loc[self.logs.index[-1], "DEPTH"]
                # md_begin and md_end are float64
                self.length = round(md_end, 2)  # type: ignore
                self.length_in_reservoir = round(md_end - md_begin, 2)  # type: ignore
            else:
                self.length = self.trajectory["MDMSL"].max()
                self.length_in_reservoir = 0
        else:
            self.length = self.trajectory["MDMSL"].max()
            self.length_in_reservoir = None

    @property
    def extended_reach_ratio(self) -> float:
        return self.max_stepout / self.max_true_vertical_depth

    def _meters_to_feet(self, meters):
        return meters * 3.2808399

    @property
    def ddi(self) -> float:
        """Calculate Directional Difficulty Index (DDI) of well trajectory"""
        # DDI is represented with variables in feet
        measured_depth_max = self._meters_to_feet(self.trajectory_coarse["MDMSL"].max())
        # stepout_max also known as maximum of along hole displacement (AHD)
        stepout_max = self._meters_to_feet(self.trajectory_coarse["STEPOUT"].max())
        # angle_changes_sum is turtuosity (T)
        angle_changes_sum = self._meters_to_feet(self.trajectory_coarse["AC"].sum())
        vertical_depth_max = self._meters_to_feet(
            self.trajectory_coarse["TVDMSL"].max()
        )
        return np.log10(
            measured_depth_max * stepout_max * angle_changes_sum / vertical_depth_max
        )

    def plot_trajectories(
        self,
        trajectories,
        depths=[0, 1e18],
        color_by="DLS",
        filename="trajectory.html",
    ):
        """Plot trajectory in 3D"""
        import plotly.graph_objects as go

        fig = go.Figure()
        for i, trajectory in enumerate(trajectories):
            t = trajectory.copy()
            t = t[t["TVDMSL"] >= depths[0]]
            t = t[t["TVDMSL"] <= depths[1]]
            x, y, z = t["X"], t["Y"], t["TVDMSL"]
            if "DLS" in t:
                fig.add_trace(
                    go.Scatter3d(
                        x=x,
                        y=y,
                        z=z,
                        mode="markers",
                        marker=dict(
                            color=t[color_by],
                            colorscale="cividis",
                            opacity=0.5,
                            colorbar=dict(
                                title=color_by,
                                x=1.1,
                                y=0.5,
                                thicknessmode="fraction",
                                # thickness=0.02,
                                len=0.5,
                            ),
                        ),
                    )
                )
            else:
                fig.add_trace(
                    go.Scatter3d(
                        x=x,
                        y=y,
                        z=z,
                        mode="markers",
                        marker=dict(
                            color="gray",
                            opacity=0.8,
                        ),
                    )
                )

        fig.update_layout(
            scene=dict(
                xaxis_title="X",
                yaxis_title="Y",
                zaxis_title="Z",
                zaxis=dict(autorange="reversed"),
                aspectmode="data",
            ),
            width=800,
            height=1000,
        )
        fig.write_html(filename)


def write_constraint(value, filename):
    with open(filename, "w") as f:
        f.write(str(value))


# Extract well names and kickoffs depths from welltrajectory_config file:
@dataclasses.dataclass
class WellConfig:
    name: str
    platform: str | None = None


@dataclasses.dataclass
class PlatformConfig:
    name: str
    k: float | None = None


def load_well_trajectory_config(
    config_path: Path,
) -> tuple[list[WellConfig], list[PlatformConfig]]:
    if not config_path.exists():
        raise FileNotFoundError(f"Config file {config_path} does not exist.")

    with open(config_path, "r") as f:
        data = yaml.safe_load(f) or {}

    wells_data = data.get("wells")
    if not wells_data:
        raise ValueError(f"Config file {config_path} has no 'wells' entries.")

    wells = [
        WellConfig(name=w["name"], platform=w.get("platform")) for w in wells_data
    ]
    platforms = [
        PlatformConfig(name=p["name"], k=p.get("k"))
        for p in data.get("platforms") or []
    ]
    return wells, platforms


def kickoff_depths_from_config(
    wells: list[WellConfig], platforms: list[PlatformConfig]
) -> dict[str, float]:
    """Kickoff depth per well, taken from its platform's 'k' field.

    Wells with no platform, an unknown platform, or a platform with no/null 'k',
    default to a kickoff depth of 0.0.
    """
    platforms_by_name = {p.name: p for p in platforms}
    kickoff_depths = {}
    for well in wells:
        platform = platforms_by_name.get(well.platform) if well.platform else None
        k = platform.k if platform is not None else None
        kickoff_depths[well.name] = float(k) if k not in (None, "") else 0.0
    return kickoff_depths


def build_argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Calculate well trajectory shape and length constraints for Everest.",
    )
    parser.add_argument(
        "-c",
        "--config",
        type=Path,
        default=Path("well_trajectory_config.yml"),
        help="Everest well trajectory config yaml file containing 'wells:' and "
        "'platforms:' lists (default: well_trajectory_config.yml).",
    )
    return parser


def write_constraint(value, filename):
    with open(filename, "w") as f:
        f.write(str(value))


args = build_argument_parser().parse_args()

wells, platforms = load_well_trajectory_config(args.config)
wellnames = [w.name for w in wells]
kickoff_depths = kickoff_depths_from_config(wells, platforms)

lengths = {}
for name in wellnames:
    print("Well: ", name)
    well = Well(name=name, kickoff_depth=kickoff_depths[name])
    if well.trajectory_coarse_found:
        write_constraint(well.max_inclination, f"max_inclination_{well.name}")
        write_constraint(well.max_abs_azimuth, f"max_abs_azimuth_{well.name}")
        write_constraint(well.max_dogleg_severity, f"max_dogleg_severity_{well.name}")
        write_constraint(well.max_stepout, f"max_stepout_{well.name}")
        write_constraint(well.extended_reach_ratio, f"extended_reach_ratio_{well.name}")
        write_constraint(well.max_buildrate, f"max_buildrate_{well.name}")
        write_constraint(well.max_turnrate, f"max_turnrate_{well.name}")
        write_constraint(well.ddi, f"ddi_{well.name}")
        print(f"{name} - maximum inclination for : {well.max_inclination}")
        print(f"{name} - maximum absolute azimuth: {well.max_abs_azimuth}")
        print(f"{name} - maximum dogleg severity: {well.max_dogleg_severity}")
        print(f"{name} - maximum step out:", well.max_stepout)
        print(f"{name} - extended reach drilling ratio:", well.extended_reach_ratio)
        print(f"{name} - maximum build rate:", well.max_buildrate)
        print(f"{name} - maximum turn rate:", well.max_turnrate)
        print(f"{name} - directional Difficulty Index:", well.ddi)

    write_constraint(well.length, f"length_{well.name}")
    write_constraint(well.length_in_reservoir, f"length_in_reservoir_{well.name}")
    print(f"{name} - well length:", well.length)
    print(f"{name} - well length in reservoir:", well.length_in_reservoir)
    lengths[name] = well.length
    well.write_csv(f"{well.name}.csv", well.trajectory_coarse)

with open(f"lengths.json", "w") as f:
    json.dump(lengths, f, indent=4)

# well.plot_trajectories(
#     trajectories=[
#         well.trajectory_coarse,
#     ],
#     # depths=[0, 500],
#     filename=f"{well.name}.html",
# )
