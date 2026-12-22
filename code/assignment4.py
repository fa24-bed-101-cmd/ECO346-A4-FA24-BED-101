# ECO346 Assignment 4 | FA24-BED-101 | run from the repository root
import numpy as np, pandas as pd, geopandas as gpd, mapclassify, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.colors import ListedColormap, Normalize

BASE = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"
gmap = gpd.read_file(BASE + "geo/pak_districts_pslm2019.gpkg").to_crs("EPSG:32642")
hh = pd.read_csv(BASE + "pslm_hh_subset.csv")
codes = pd.read_csv(BASE + "geo/pslm2019_district_codes.csv")

# Q1
v = hh.dropna(subset=["fies_raw", "hhweight"]).copy()
v["fi"] = (v.fies_raw >= 4).astype(float)
def wshare(d):
    return 100 * np.average(d.fi, weights=d.hhweight)
d = pd.DataFrame({"share": pd.Series({k: wshare(x) for k, x in v.groupby("dist_code")}),
                  "n": hh.groupby("dist_code").size(),
                  "n_valid": v.groupby("dist_code").size()}).rename_axis("dist_code").reset_index()
m = gmap.merge(d, on="dist_code", how="left")
print("Q1 districts:", len(d), "| units with value:", int(m.share.notna().sum()), "of", len(m),
      "| n<50:", int((d.n < 50).sum()), "| valid n<50:", int((d.n_valid < 50).sum()))
print(m[m.n < 50][["district", "share", "n", "n_valid"]].to_string(index=False))

# Q2
has = m.share.notna()
q = mapclassify.Quantiles(m.share[has], k=5)
f = mapclassify.FisherJenks(m.share[has], k=5)
for name, c, col in [("Quantile", q, "q"), ("Fisher-Jenks", f, "fj")]:
    m.loc[has, col] = c.yb + 1
    print(name, "min", round(m.share.min(), 2), "upper breaks", np.round(c.bins, 2), "counts", c.counts)

COL = plt.get_cmap("YlOrRd")(np.linspace(.08, .95, 5))
GRAY = "#bdbdbd"
SRC = "Source: PSLM 2019-20 | UTM zone 42N"

def base(ax, data):
    data[data.share.isna()].plot(ax=ax, color=GRAY, edgecolor="white", linewidth=.3)
    ax.set_axis_off()

def mark_small(ax):
    s = m[m.n < 50]
    if len(s):
        s.plot(ax=ax, facecolor="none", edgecolor="black", hatch="////", linewidth=.8)

def extra():
    return [Patch(color=GRAY, label="not surveyed"),
            Patch(facecolor="white", edgecolor="black", hatch="////", label="fewer than 50 households")]

def classed(ax, col, c, title):
    base(ax, m)
    for i in range(5):
        s = m[m[col] == i + 1]
        s.plot(ax=ax, color=COL[i], edgecolor="white", linewidth=.3)
    edges = [m.share.min()] + list(c.bins)
    h = [Patch(color=COL[i], label=f"{i+1}: {edges[i]:.1f}-{edges[i+1]:.1f}%") for i in range(5)]
    mark_small(ax)
    ax.legend(handles=h + extra(), loc="lower right", fontsize=8, title="Food-insecure households (%)", frameon=False)
    ax.set_title(title, fontsize=11)

def save(fig, name):
    fig.savefig("figures/" + name, bbox_inches="tight"); plt.close(fig)

fig, ax = plt.subplots(1, 2, figsize=(17, 9))
classed(ax[0], "q", q, "Food-insecure households, 2019-20: quantile classes\n" + SRC)
classed(ax[1], "fj", f, "Food-insecure households, 2019-20: Fisher-Jenks classes\n" + SRC)
save(fig, "q2_quantile_vs_fisherjenks.svg")

# Q3: Islamabad already has pslm_prov = 2 (Punjab)
names = {1: "Khyber Pakhtunkhwa", 2: "Punjab (incl. Islamabad)", 3: "Sindh", 4: "Balochistan"}
prov = gmap.dropna(subset=["dist_code"])[["dist_code", "pslm_prov"]]
vp = v.merge(prov, on="dist_code", how="left")
assert vp.pslm_prov.notna().all()
ps = pd.Series({k: wshare(x) for k, x in vp.groupby("pslm_prov")})
for k, s in ps.items():
    print("Q3", names[int(k)], round(s, 1))
m["prov_share"] = m.pslm_prov.map(ps)
norm = Normalize(0, m.share.max())
fig, ax = plt.subplots(1, 2, figsize=(16, 9))
for a, col, t in [(ax[0], "share", "District shares"), (ax[1], "prov_share", "Province shares")]:
    base(a, m)
    m[has].plot(ax=a, column=col, cmap="YlOrRd", norm=norm,
                edgecolor="white" if col == "share" else "face", linewidth=.3)
    a.set_title(f"{t} of food-insecure households, 2019-20\n{SRC}", fontsize=11)
    a.legend(handles=[extra()[0]], loc="lower right", frameon=False)
fig.colorbar(plt.cm.ScalarMappable(norm=norm, cmap="YlOrRd"), ax=ax, orientation="horizontal",
             shrink=.4, label="Food-insecure households (%)")
save(fig, "q3_district_vs_province.svg")
t = m[has].copy()
t["gap"] = t.share - t.prov_share
print(t.sort_values("gap")[["district", "pslm_prov", "share", "prov_share", "n"]].iloc[np.r_[0:5, -8:0]].to_string(index=False))
print(t.groupby("pslm_prov").share.agg(["min", "max"]))

# Q4
N = 101
code = codes.dist_code.iloc[(N - 1) % 126]
r = m[m.dist_code == code].iloc[0]
x = v[v.dist_code == code]
w = x.hhweight / x.hhweight.sum()
p = r.share / 100
neff = 1 / (w ** 2).sum()
se = 100 * np.sqrt(p * (1 - p) / neff)
print("Q4", r.district, code, round(r.share, 2), "n", r.n, "valid", r.n_valid, "q", r.q, "fj", r.fj,
      "approx 95% CI", round(r.share - 1.96 * se, 1), round(r.share + 1.96 * se, 1))

# Q5 redesign: dot plot with approximate 95% intervals (Kish effective n; ignores PSU clustering)
def interval(code):
    x = v[v.dist_code == code]
    w = x.hhweight / x.hhweight.sum()
    p = np.sum(w * x.fi); n = 1 / np.sum(w ** 2); z = 1.96
    mid = (p + z*z/(2*n)) / (1 + z*z/n)
    half = z * np.sqrt(p*(1-p)/n + z*z/(4*n*n)) / (1 + z*z/n)
    return 100*(mid-half), 100*(mid+half)
s = m[has].sort_values("share").reset_index(drop=True)
ci = np.array([interval(c) for c in s.dist_code])
s["lo"], s["hi"] = ci[:, 0], ci[:, 1]
nat = wshare(v)
print("National", round(nat, 1), "| intervals wholly above:", int((s.lo > nat).sum()),
      "below:", int((s.hi < nat).sum()), "overlap:", int(((s.lo <= nat) & (s.hi >= nat)).sum()))
fig, axes = plt.subplots(1, 2, figsize=(13, 14), sharex=True)
for a, part, start in [(axes[0], s.iloc[63:], 63), (axes[1], s.iloc[:63], 0)]:
    y = np.arange(len(part))
    a.hlines(y, part.lo, part.hi, color=[COL[int(i)-1] for i in part.q], linewidth=3)
    a.scatter(part.share, y, s=18, c=np.where(part.n < 50, "white", "black"), edgecolors="black", zorder=3)
    a.set_yticks(y, [f"{n} ({k})" + (" *" if n == r.district else "") for n, k in zip(part.district, part.n.astype(int))], fontsize=7)
    a.axvline(nat, color="gray", ls="--", lw=1)
    a.set_xlabel("Food-insecure households (%)")
    a.set_ylim(-1, 63)
axes[0].set_title("Higher half"); axes[1].set_title("Lower half")
fig.suptitle("Food insecurity by district with uncertainty, 2019-20 | Source: PSLM 2019-20\n"
             "Dot = weighted share; bar = approx. 95% interval; hollow = under 50 households; "
             f"(n) = households; * = focus district; dashed = all sampled ({nat:.1f}%)\n"
             "Not surveyed (not shown): Gilgit-Baltistan, AJK, five Balochistan districts", fontsize=10)
fig.tight_layout(rect=(0, 0, 1, .96))
save(fig, "q5_redesign_intervals.svg")
