#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Wed Dec 16 17:10:42 2026

@author: madelinezhang
"""

import argparse
import glob
import os
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
from matplotlib.animation import FuncAnimation, FFMpegWriter, PillowWriter
import cartopy.crs as ccrs
from netCDF4 import Dataset

filepath = "/gs/bs/tga-guc-lab/users/madeline/simulations/dust_test/outputs/sens_exp/mp28-chem300-dust1/"
outdir   = "qnifa-qnwfa_anim"
runname  = "mp28-chem300-dust1"
os.makedirs(outdir, exist_ok=True)

files = sorted(glob.glob(os.path.join(filepath, "wrfout_d01_*")))
if not files:
    raise FileNotFoundError(f"No wrfout_d01_* files found in {filepath}")

g = 9.81
LOG_SCALE = True   # False gives a linear colour scale, as in the dust script

# variable name -> plot title and colour map
aerosols = {
    "QNIFA": {"title": "Ice-friendly aerosol (QNIFA)",   "cmap": "YlOrBr"},
    "QNWFA": {"title": "Water-friendly aerosol (QNWFA)", "cmap": "YlGnBu"},
}

# ---------- Choose which variable(s) to run ----------
parser = argparse.ArgumentParser(description="Animate column-integrated aerosol from wrfout files")
parser.add_argument("variables", nargs="*", type=str.upper,
                    help="QNIFA and/or QNWFA (default: both)")
selected = parser.parse_args().variables or list(aerosols)
unknown = [name for name in selected if name not in aerosols]
if unknown:
    parser.error(f"unknown variable(s) {unknown}, choose from {list(aerosols)}")
aerosols = {name: aerosols[name] for name in selected}

def layer_dry_mass(ds, t):
    """Dry air mass per unit area in each model layer (kg/m2)."""
    v = ds.variables
    if all(name in v for name in ("MU", "MUB", "DNW")):
        mu = v["MU"][t] + v["MUB"][t]                      # (sn, we), Pa
        dnw = v["DNW"][t][:, None, None]                   # (bottom_top, 1, 1)
        if "C1H" in v and "C2H" in v:
            # Valid for hybrid and terrain-following vertical coordinates
            c1h = v["C1H"][t][:, None, None]
            c2h = v["C2H"][t][:, None, None]
            return -dnw * (c1h * mu[None, :, :] + c2h) / g
        return -dnw * mu[None, :, :] / g

    # Fallback: density from pressure and temperature, thickness from geopotential
    p = v["P"][t] + v["PB"][t]                             # Pa
    theta = v["T"][t] + 300.0                              # K
    temp = theta * (p / 1.0e5) ** (287.04 / 1004.5)        # K
    rho = p / (287.04 * temp)                              # kg/m3 (moist effect ignored)
    z_stag = (v["PH"][t] + v["PHB"][t]) / g
    return rho * np.diff(z_stag, axis=0)

# ---------- Load every time step from every file ----------
fields = {name: [] for name in aerosols}
tstrings = []
lats = lons = None

for f in files:
    with Dataset(f) as ds:
        missing = [name for name in aerosols if name not in ds.variables]
        if missing:
            raise KeyError(f"{missing} not found in {f}")
        if lats is None:
            lats = ds.variables["XLAT"][0]
            lons = ds.variables["XLONG"][0]
        times = ds.variables["Times"][:]
        for i in range(ds.dimensions["Time"].size):
            tstrings.append("".join(c.decode() for c in times[i]).replace("_", " "))
            mass = layer_dry_mass(ds, i)
            for name in aerosols:
                # #/kg * kg/m2 -> #/m2, summed over layers
                column = np.sum(ds.variables[name][i] * mass, axis=0)
                fields[name].append(np.asarray(column))

# ---------- Animate and save each variable ----------
def animate(name, info):
    data = fields[name]
    vmax = max(float(np.nanmax(d)) for d in data)

    if vmax <= 0:
        print(f"{name} is zero everywhere, check the run setup")
        norm = mcolors.Normalize(vmin=0, vmax=1)
        plot_data = data
    elif LOG_SCALE:
        smallest = min(float(np.min(d[d > 0])) for d in data if np.any(d > 0))
        vmin = max(smallest, vmax * 1e-4)          # show at most 4 decades
        norm = mcolors.LogNorm(vmin=vmin, vmax=max(vmax, vmin * 10))
        plot_data = [np.clip(d, vmin, None) for d in data]
    else:
        norm = mcolors.Normalize(vmin=0, vmax=vmax)
        plot_data = data

    print(f"{name}: {len(data)} frames, max {vmax:.3e} m-2")

    fig = plt.figure(figsize=(9, 7))
    ax = plt.axes(projection=ccrs.PlateCarree())

    mesh = ax.pcolormesh(lons, lats, plot_data[0],
                         cmap=info["cmap"], norm=norm,
                         shading="gouraud",
                         transform=ccrs.PlateCarree())
    ax.coastlines()
    ax.gridlines(draw_labels=True, linewidth=0.3)

    cbar = fig.colorbar(mesh, ax=ax, orientation="vertical", shrink=0.8, pad=0.05)
    cbar.set_label("Column-integrated number (m$^{-2}$)")

    heading = f"{info['title']} column burden"
    title = ax.set_title(f"{heading}\n{tstrings[0]}")

    def update(k):
        mesh.set_array(plot_data[k].ravel())
        title.set_text(f"{heading}\n{tstrings[k]}")
        return mesh, title

    anim = FuncAnimation(fig, update, frames=len(data), interval=200, blit=False)

    outbase = os.path.join(outdir, f"{runname}_{name}_anim")
    try:
        # MP4 (needs ffmpeg): smaller and smoother
        anim.save(outbase + ".mp4", writer=FFMpegWriter(fps=5, bitrate=3000), dpi=150)
        print(f"Saved {outbase}.mp4")
    except Exception as e:
        # GIF (no ffmpeg needed)
        print(f"MP4 failed ({e}), writing GIF instead")
        anim.save(outbase + ".gif", writer=PillowWriter(fps=5), dpi=100)
        print(f"Saved {outbase}.gif")

    plt.close(fig)

for name, info in aerosols.items():
    animate(name, info)