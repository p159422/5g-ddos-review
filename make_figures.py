"""Draw every data figure of the review from data/openalex_counts.json.
Run from the review folder:  python scripts/make_figures.py
Needs numpy, scipy and matplotlib.

Writes figures/<name>.pdf and figures/<name>.png for paper Figs. 4-15.
Figs. 1-3 are not drawn here: Fig. 1 is an image (figures/fig_architecture.png,
see scripts/fix_fig1_label.py), and Figs. 2-3 are TikZ code inside main.tex."""
import json, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path
from matplotlib.path import Path as MPath
from matplotlib.patches import PathPatch, Wedge
from matplotlib.lines import Line2D
from scipy.cluster.hierarchy import linkage, dendrogram, leaves_list

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "figures"; OUT.mkdir(exist_ok=True)
D = json.load(open(ROOT / "data" / "openalex_counts.json"))
plt.rcParams.update({"font.size": 9, "axes.labelsize": 9, "axes.titlesize": 9, "xtick.labelsize": 7, "ytick.labelsize": 7,
                     "legend.fontsize": 8, "axes.spines.top": False, "axes.spines.right": False, "savefig.bbox": "tight",
                     "savefig.dpi": 400, "pdf.fonttype": 42, "axes.titlelocation": "left"})
def letter(ax, s): ax.text(-0.18, 1.02, s, transform=ax.transAxes, fontweight="bold", fontsize=10, ha="left", va="bottom")
def save(fig, name):
    fig.savefig(OUT / f"{name}.pdf"); fig.savefig(OUT / f"{name}.png", dpi=300); plt.close(fig)
years = D["years"]; core = np.array(D["core_by_year"], float); x = np.array(years)

# Paper Fig. 4 (fig_growth): growth by type with log-linear fit, and mean citations by year
T = D["types_core_by_year"]
yl = np.log(core); b, a = np.polyfit(x - 2019, yl, 1)
r2 = 1 - np.sum((yl - (a + b*(x-2019)))**2) / np.sum((yl - yl.mean())**2)
fig, axs = plt.subplots(1, 2, figsize=(7.0, 2.5), gridspec_kw=dict(wspace=0.42))
ax = axs[0]; bot = np.zeros(8)
for lab, col, h, name in (("article", "#4C72B0", None, "Journal articles"), ("conference-paper", "#8FAADC", "//", "Conference papers"), ("review", "#DD8452", None, "Reviews")):
    v = np.array(T[lab]); ax.bar(x, v, bottom=bot, color=col, width=0.7, hatch=h, edgecolor="white", lw=0.4, label=name); bot += v
xx = np.linspace(2019, 2026, 100); ax.plot(xx, np.exp(a + b*(xx-2019)), color="#C44E52", lw=1.6, label="Exponential fit")
for xi, ci in zip(x, core): ax.text(xi, ci + 4, f"{int(ci)}", ha="center", va="bottom", fontsize=7)
ax.text(2018.7, 262, f"ln(ŷ) = {a:.2f} + {b:.2f}·(year − 2019),  R² = {r2:.2f}\n≈ {(np.exp(b)-1)*100:.0f}% more papers each year", fontsize=7, va="top")
ax.legend(loc="upper left", bbox_to_anchor=(0.0, 0.8), frameon=False, fontsize=7)
ax.set_ylim(0, 270); ax.set_xticks(x); ax.set_xticklabels([str(v)[2:] for v in x])
ax.set_xlabel("Publication year (20xx; 2026 to 13 Dec)"); ax.set_ylabel("Number of papers"); ax.set_title("Fast growth since 2024"); letter(ax, "a")
ax = axs[1]; CC = D["core_citations_by_year"]; mc = CC["mean"]; md = CC["median"]
ax.plot(x, mc, "-o", color="#55A868", ms=4, label="Mean")
ax.plot(x, md, "--s", color="#8172B2", ms=3.5, label="Median")
for xi, ci in zip(x, mc): ax.text(xi, ci + 4, f"{ci:.0f}", ha="center", fontsize=7)
ax.legend(loc="upper right", frameon=False, fontsize=7)
ax.set_xticks(x); ax.set_xticklabels([str(v)[2:] for v in x]); ax.set_ylim(0, 115)
ax.set_xlabel("Publication year (20xx)"); ax.set_ylabel("Citations per paper"); ax.set_title("Newer papers are not yet cited much"); letter(ax, "b")
save(fig, "fig_growth"); print(f"fit a={a:.3f} b={b:.3f} R2={r2:.3f}")

# Paper Fig. 5 (fig_countries): countries and venues with mean FWCI
C = {k: v for k, v in D["countries_core"].items() if not k.startswith("_")}; S = {k: v for k, v in D["sources_core"].items() if not k.startswith("_")}
fig, axs = plt.subplots(1, 2, figsize=(7.0, 3.0), gridspec_kw=dict(wspace=1.5))
cmap = plt.cm.viridis_r; norm = plt.Normalize(0, 10)
for ax, dd, title, let, fac in ((axs[0], list(C.items())[:12], "Countries (74 in total)", "a", 2.0), (axs[1], list(S.items())[:12], "Venues (271 in total)", "b", 1.8)):
    yy = np.arange(len(dd))[::-1]; n = [v[0] for _, v in dd]
    ax.barh(yy, n, color=[cmap(norm(v[1])) for _, v in dd], height=0.65)
    for yi, (k, v) in zip(yy, dd): ax.text(v[0] + max(n)*0.02, yi, f"{v[0]} ({v[1]:.1f})", va="center", fontsize=7)
    ax.set_yticks(yy); ax.set_yticklabels([k for k, _ in dd]); ax.set_xlim(0, max(n)*fac); ax.set_xlabel("Papers in the corpus"); ax.set_title(title)
    ax.text(-0.75 if let == "b" else -0.38, 1.02, let, transform=ax.transAxes, fontweight="bold", fontsize=10)
sm = plt.cm.ScalarMappable(cmap=cmap, norm=norm); cb = fig.colorbar(sm, ax=axs, fraction=0.025, pad=0.02); cb.set_label("Mean FWCI (in brackets)", fontsize=8)
save(fig, "fig_countries")

# Paper Fig. 8 (fig_heatmap): clustered heatmap, methods x year
M = D["methods_by_year"]; yrs = [2020, 2021, 2022, 2023, 2024, 2025, 2026]
names = [k for k, v in M.items() if v["total"] >= 8]
mat = np.array([[M[k].get(str(y), 0) / core[years.index(y)] * 100 for y in yrs] for k in names])
Z = linkage(mat, "average", metric="euclidean")
fig = plt.figure(figsize=(7.16, 3.3))
axd = fig.add_axes([0.02, 0.12, 0.13, 0.74]); axh = fig.add_axes([0.30, 0.12, 0.56, 0.74]); axc = fig.add_axes([0.88, 0.12, 0.015, 0.74])
dn = dendrogram(Z, orientation="left", ax=axd, color_threshold=0, above_threshold_color="#444444", no_labels=True); axd.axis("off")
order = dn["leaves"]; mo = mat[order]
im = axh.imshow(mo, aspect="auto", cmap="YlGnBu", vmin=0, vmax=max(30, mo.max()), origin="lower")
axh.set_yticks(range(len(order))); axh.set_yticklabels([names[i] for i in order]); axh.set_xticks(range(len(yrs))); axh.set_xticklabels(yrs)
for i in range(mo.shape[0]):
    for j in range(mo.shape[1]):
        axh.text(j, i, f"{mo[i, j]:.0f}", ha="center", va="center", fontsize=7, color="white" if mo[i, j] > 18 else "black")
for s in axh.spines.values(): s.set_visible(False)
axh.tick_params(length=0); cb = fig.colorbar(im, cax=axc); cb.set_label("Share of that year's papers (%)", fontsize=8)
axh.set_title("Which AI methods the papers use, year by year"); axh.set_xlabel("Publication year")
save(fig, "fig_heatmap")

# Paper Fig. 10 (fig_chord): chord diagram
CO = D["method_context_cooccurrence"]; meth = CO["methods"]; ctx = CO["contexts"]; C = np.array(CO["counts"], float)
nodes = meth + ctx; nm, nc = len(meth), len(ctx)
tot = np.concatenate([C.sum(1), C.sum(0)]); gap = 0.025*2*np.pi
span = (2*np.pi - gap*len(nodes)) * tot / tot.sum()
starts = np.cumsum(np.concatenate([[0], span[:-1] + gap])) + np.pi/2
mcol = plt.cm.tab10(np.arange(nm)); cols = list(mcol) + ["#7F7F7F"]*nc
fig = plt.figure(figsize=(3.5, 3.5)); ax = fig.add_axes([0.17, 0.17, 0.66, 0.66]); ax.set_xlim(-1.1, 1.1); ax.set_ylim(-1.1, 1.1); ax.axis("off"); ax.set_aspect("equal")
pt = lambda t, r=1.0: (r*np.cos(t), r*np.sin(t)); cursor = starts.copy()
for i in range(len(nodes)):
    ax.add_patch(Wedge((0, 0), 1.08, np.degrees(starts[i]), np.degrees(starts[i]+span[i]), width=0.08, color=cols[i], lw=0))
    tm = starts[i] + span[i]/2; ang = np.degrees(tm) % 360; flip = 90 < ang < 270; x0, y0 = pt(tm, 1.13)
    ax.text(x0, y0, nodes[i], rotation=ang + 180 if flip else ang, rotation_mode="anchor", ha="right" if flip else "left", va="center",
            fontsize=7, fontweight="bold" if i >= nm else "normal", clip_on=False)
for i in range(nm):
    for j in range(nc):
        w = C[i, j]
        if w == 0: continue
        a0 = cursor[i]; a1 = a0 + span[i]*w/tot[i]; cursor[i] = a1
        k = nm + j; b0 = cursor[k]; b1 = b0 + span[k]*w/tot[k]; cursor[k] = b1
        v = [pt(a0), (0, 0), pt(b1)]; codes = [MPath.MOVETO, MPath.CURVE3, MPath.CURVE3]
        for t in np.linspace(b1, b0, 8)[1:]: v.append(pt(t)); codes.append(MPath.LINETO)
        v += [(0, 0), pt(a1)]; codes += [MPath.CURVE3, MPath.CURVE3]
        for t in np.linspace(a1, a0, 8)[1:]: v.append(pt(t)); codes.append(MPath.LINETO)
        ax.add_patch(PathPatch(MPath(v, codes), facecolor=cols[i], edgecolor="none", alpha=0.55 if w >= 5 else 0.1))
save(fig, "fig_chord")

# Paper Fig. 11 (fig_network): method-setting network (links with >= 15 shared papers)
MT = {k: D["methods_by_year"][{"Federated": "Federated", "Explainable AI": "Explainable AI"}.get(k, k)]["total"] for k in meth}
CT = {"SDN": 84, "NFV/slicing": 45, "Edge/fog": 169, "IIoT": 120, "6G": 67, "Vehicular/UAV": 43, "Mitigation": 172, "Privacy": 123}
mo_ = leaves_list(linkage(C/C.sum(1, keepdims=True), "average")); co_ = leaves_list(linkage((C/C.sum(0, keepdims=True)).T, "average"))
fig = plt.figure(figsize=(3.5, 3.6)); ax = fig.add_axes([0, 0, 1, 1]); ax.axis("off"); ax.set_xlim(-0.75, 1.75); ax.set_ylim(-0.6, 9.6)
ym = {i: 9 - r*9/(nm-1) for r, i in enumerate(mo_)}; yc = {j: 9 - r*9/(nc-1) for r, j in enumerate(co_)}
for i in range(nm):
    for j in range(nc):
        if C[i, j] >= 15: ax.plot([0, 1], [ym[i], yc[j]], color=mcol[i], lw=C[i, j]/9, alpha=0.6, zorder=1, solid_capstyle="butt")
for i in range(nm):
    ax.scatter(0, ym[i], s=MT[meth[i]]*1.6, color=mcol[i], edgecolor="white", lw=0.6, zorder=3); ax.text(-0.08, ym[i], meth[i], ha="right", va="center", fontsize=7)
for j in range(nc):
    ax.scatter(1, yc[j], s=CT[ctx[j]]*1.6, marker="s", color="#8C8C8C", edgecolor="white", lw=0.6, zorder=3); ax.text(1.08, yc[j], ctx[j], ha="left", va="center", fontsize=7, fontweight="bold")
for w, i, j in sorted([(C[i, j], i, j) for i in range(nm) for j in range(nc)], reverse=True)[:4]:
    ax.text(0.8, ym[i] + 0.8*(yc[j]-ym[i]), f"{int(w)}", fontsize=7, ha="center", va="center", color=mcol[i]*np.array([0.7, 0.7, 0.7, 1]),
            bbox=dict(boxstyle="round,pad=0.12", fc="white", ec=mcol[i], lw=0.6), zorder=4)
ax.text(0, 9.45, "AI method", ha="center", fontsize=7, color="#555555"); ax.text(1, 9.45, "Setting or goal", ha="center", fontsize=7, color="#555555")
save(fig, "fig_network")

# Paper Fig. 12 (fig_circular): circular dendrogram of terms by timing
allt = {}
for grp in ("methods_by_year", "contexts_by_year", "evaluation_by_year"):
    for k, v in D[grp].items():
        if v["total"] >= 8 and k not in ("Simulation", "Testbed/real-world"): allt[k] = v
tn = list(allt)
P = np.array([[allt[k].get(str(y), 0)/core[years.index(y)] for y in yrs] for k in tn]); P = P/P.sum(1, keepdims=True)
late = np.array([(allt[k].get("2025", 0) + allt[k].get("2026", 0))/allt[k]["total"] for k in tn])
band = lambda s: 2 if s >= 0.75 else (1 if s >= 0.5 else 0)
bcol = {0: "#4C72B0", 1: "#7F7F7F", 2: "#C44E52"}; tcol = {0: "#3B5B8C", 1: "#555555", 2: "#A33A3E"}
blab = {0: "Under 50% of its papers in 2025–26 (older focus)", 1: "50–74% in 2025–26 (grows with the field)", 2: "75% or more in 2025–26 (new focus)"}
dn = dendrogram(linkage(P, "average"), no_plot=True); leaves = dn["leaves"]; n = len(leaves)
fig = plt.figure(figsize=(5.4, 6.0)); ax = fig.add_axes([0.21, 0.30, 0.58, 0.58*5.4/6.0], projection="polar"); ax.axis("off")
ic = np.array(dn["icoord"]); dc = np.array(dn["dcoord"]); hmax = dc.max()
th = lambda xv: 2*np.pi*(xv - 5)/(10*n); rr = lambda h: 1 - h/hmax*0.85
for xs, hs in zip(ic, dc):
    t = th(np.array(xs)); r_ = rr(np.array(hs))
    ax.plot([t[0], t[1]], [r_[0], r_[1]], color="#555555", lw=0.8); ax.plot([t[2], t[3]], [r_[2], r_[3]], color="#555555", lw=0.8)
    tt = np.linspace(t[1], t[2], 30); ax.plot(tt, [r_[1]]*30, color="#555555", lw=0.8)
for pos, li in enumerate(leaves):
    t = th(5 + 10*pos); deg = np.degrees(t) % 360; flip = 90 < deg < 270; bd = band(late[li])
    ax.scatter([t], [1.0], s=16, color=bcol[bd], zorder=3)
    ax.text(t, 1.07, f"{tn[li]} ({round(late[li]*100)}%)", rotation=deg + 180 if flip else deg, rotation_mode="anchor", ha="right" if flip else "left", va="center", fontsize=7, color=tcol[bd])
fig.legend(handles=[Line2D([], [], marker="o", ls="", color=bcol[c], label=blab[c]) for c in (2, 1, 0)], loc="lower center", ncol=1, frameon=False, fontsize=7, bbox_to_anchor=(0.5, 0.005))
save(fig, "fig_circular")

# Paper Fig. 14 (fig_reporting): reporting terms
R = D["reporting_terms"]
lab = ["Accuracy", "Runtime or\ncomputing cost", "Detection delay", "Real 5G testbed\nor 5G software", "Statistical tests"]
cnt = [v for k, v in R.items() if not k.startswith("_")]
fig, ax = plt.subplots(figsize=(3.3, 2.2)); yy = np.arange(len(lab))[::-1]
ax.barh(yy, np.array(cnt)/565*100, color=["#4C72B0"] + ["#C44E52"]*4, height=0.62)
for yi, c in zip(yy, cnt): ax.text(c/565*100 + 1.2, yi, f"{c} ({c/565*100:.1f}%)", va="center", fontsize=7)
ax.set_yticks(yy); ax.set_yticklabels(lab); ax.set_xlim(0, 90); ax.set_xlabel("Share of the 565 papers (%)"); ax.set_title("What abstracts report")
save(fig, "fig_reporting")

# Paper Fig. 15 (fig_datasets): datasets and testing
E = D["evaluation_by_year"]
dsn = ["Edge-IIoT(set)", "CICDDoS2019", "CIC-IDS2017", "TON_IoT", "CICIoT2023", "UNSW-NB15", "BoT-IoT", "NSL-KDD/KDD99", "5G-NIDD", "InSDN"]
dyear = {"Edge-IIoT(set)": 2022, "CICDDoS2019": 2019, "CIC-IDS2017": 2017, "TON_IoT": 2020, "CICIoT2023": 2023, "UNSW-NB15": 2015, "BoT-IoT": 2019, "NSL-KDD/KDD99": 2009, "5G-NIDD": 2022, "InSDN": 2020}
vals = [E[k]["total"] for k in dsn]
fig, axs = plt.subplots(1, 2, figsize=(7.0, 2.7), gridspec_kw=dict(width_ratios=[1.35, 1], wspace=0.6))
ax = axs[0]; yy = np.arange(len(dsn))[::-1]
ax.barh(yy, vals, color=["#C44E52" if k == "5G-NIDD" else "#4C72B0" for k in dsn], height=0.65)
for yi, v in zip(yy, vals): ax.text(v + 1, yi, f"{v}", va="center", fontsize=7)
ax.set_yticks(yy); ax.set_yticklabels([f"{k} ({dyear[k]})" for k in dsn]); ax.set_xlabel("Papers naming the dataset"); ax.set_xlim(0, 70)
ax.set_title("Public datasets used (release year)"); ax.text(16, yy[dsn.index("5G-NIDD")], "← the only one recorded on a real 5G network", fontsize=7, color="#A33A3E", va="center"); letter(ax, "a")
ax = axs[1]; keys = ["Zero-day/unseen", "Testbed/real-world", "Simulation"]
early = [sum(E[k].get(str(y), 0) for y in range(2019, 2025)) for k in keys]; late_ = [sum(E[k].get(str(y), 0) for y in (2025, 2026)) for k in keys]
xi = np.arange(3); w = 0.38
ax.bar(xi - w/2, early, w, color="#8C8C8C", label="2019–2024 (222 papers)"); ax.bar(xi + w/2, late_, w, color="#4C72B0", hatch="//", edgecolor="white", label="2025–2026 (343 papers)")
for i in range(3):
    ax.text(xi[i]-w/2, early[i]+1, str(early[i]), ha="center", fontsize=7); ax.text(xi[i]+w/2, late_[i]+1, str(late_[i]), ha="center", fontsize=7)
ax.set_xticks(xi); ax.set_xticklabels(["Zero-day/\nunseen", "Testbed/\nreal-world", "Simulation"]); ax.set_ylabel("Papers"); ax.set_ylim(0, 100)
ax.legend(frameon=False, fontsize=7, loc="upper left"); ax.set_title("How the papers test their models"); letter(ax, "b")
save(fig, "fig_datasets")

# Paper Fig. 6 (fig_impact): use versus impact by method
MI = {k: v for k, v in D["method_impact"].items() if not k.startswith("_") and k != "ALL"}
pos = {"CNN": (97, 3.85), "LSTM/GRU": (108, 3.45), "Tree ensemble": (126, 2.2), "Federated": (97, 5.45), "Blockchain": (98, 4.55), "Transformer": (36, 4.4),
       "Explainable AI": (60, 4.15), "Deep RL": (64, 2.05), "Adversarial": (50, 2.95), "SVM": (27, 1.6), "Autoencoder": (52, 1.4)}
fig, ax = plt.subplots(figsize=(3.3, 2.8))
ax.axhline(D["method_impact"]["ALL"][1], ls="--", color="#7F7F7F", lw=0.8, zorder=1); ax.text(22, 3.1, "corpus mean (3.0)", fontsize=7, color="#555555", va="bottom")
for k, (n, fw, med, oa) in MI.items():
    ax.scatter(n, fw, s=med*24, color="#C44E52" if fw > 4 else "#4C72B0", alpha=0.8, edgecolor="white", lw=0.6, zorder=3)
    ax.annotate(k, (n, fw), pos[k], fontsize=7, ha="center", va="center", arrowprops=dict(arrowstyle="-", lw=0.5, color="#888888", shrinkA=1, shrinkB=5), zorder=4)
ax.set_xlim(18, 140); ax.set_ylim(1, 6); ax.set_xlabel("Number of papers"); ax.set_ylabel("Mean FWCI (higher = more cited)"); ax.set_title("Use versus citation impact by method")
save(fig, "fig_impact")

# Paper Fig. 7 (fig_methodpairs): method pairs (lower triangle)
MM = D["method_method_cooccurrence"]; mn = MM["methods"]; P = np.array(MM["counts"], float)
tot = np.array([D["methods_by_year"][m]["total"] for m in mn], float)
order = dendrogram(linkage(P / tot[:, None], "average"), no_plot=True)["leaves"]
Po = P[np.ix_(order, order)]; L = len(mn); mask = ~np.tri(L, k=-1, dtype=bool)
fig, ax = plt.subplots(figsize=(3.2, 2.9))
im = ax.imshow(np.ma.masked_array(Po, mask), cmap="Blues", vmin=0, vmax=50)
for i in range(L):
    for j in range(i): ax.text(j, i, f"{int(Po[i, j])}", ha="center", va="center", fontsize=7, color="white" if Po[i, j] > 28 else "black")
lab = [mn[i] for i in order]
ax.set_xticks(range(L - 1)); ax.set_xticklabels(lab[:-1], rotation=55, ha="right"); ax.set_yticks(range(1, L)); ax.set_yticklabels(lab[1:])
ax.set_xlim(-0.5, L - 1.5); ax.set_ylim(L - 0.5, 0.5)
for sp in ax.spines.values(): sp.set_visible(False)
ax.tick_params(length=0); cb = fig.colorbar(im, ax=ax, fraction=0.045, pad=0.02); cb.set_label("Papers naming both", fontsize=8); ax.set_title("Which methods are combined")
save(fig, "fig_methodpairs")

# Paper Fig. 9 (fig_settings): settings and goals over time
CTX = D["contexts_by_year"]
def share(k): return np.array([CTX[k].get(str(y), 0)/core[years.index(y)]*100 for y in yrs])
fig, axs = plt.subplots(1, 2, figsize=(7.0, 2.6), gridspec_kw=dict(wspace=0.55))
groups = [("Where in the network", ["IoT", "Edge/fog", "IIoT", "SDN", "6G", "Network slicing", "NFV/VNF", "O-RAN/RAN"]),
          ("What the defence does", ["Mitigation", "Privacy", "Migration/placement/offloading", "Moving target defence"])]
styles = ["-", "--", "-.", ":"]; mk = ["o", "s", "^", "D", "v", "P", "X", "*"]
for ax, (title, keys), let in zip(axs, groups, "ab"):
    cols = plt.cm.tab10(np.arange(len(keys))); ends = []
    for i, k in enumerate(keys):
        sh = share(k); ax.plot(yrs, sh, ls=styles[i % 4], marker=mk[i], ms=3.5, color=cols[i], lw=1.2); ends.append((sh[-1], k, cols[i]))
    ends.sort(); prev = -99
    for v, k, c in ends:
        yv = max(v, prev + 4.2); prev = yv
        ax.text(2026.25, yv, {"Migration/placement/offloading": "Migration/placement", "Moving target defence": "MTD"}.get(k, k), color=c*np.array([0.75, 0.75, 0.75, 1]), fontsize=7, va="center")
    ax.set_xticks(yrs); ax.set_xticklabels([str(y)[2:] for y in yrs]); ax.set_xlim(2019.7, 2028.6); ax.set_xlabel("Publication year (20xx)")
    ax.set_ylabel("Share of that year's papers (%)"); ax.set_title(title); letter(ax, let)
save(fig, "fig_settings")

# Paper Fig. 13 (fig_timeline): dataset time line
ds = [("NSL-KDD/KDD99", 2009, 2009, 0.9), ("UNSW-NB15", 2015, 2015, -0.9), ("CIC-IDS2017", 2017, 2017, 0.9), ("CICDDoS2019", 2018.85, 2018.6, -0.9),
      ("BoT-IoT", 2019.15, 2018.9, 1.45), ("TON_IoT", 2019.85, 2020.5, 0.75), ("InSDN", 2020.15, 2020.7, -1.5), ("Edge-IIoT(set)", 2021.85, 2021.8, -0.9),
      ("5G-NIDD", 2022.15, 2021.9, 1.45), ("CICIoT2023", 2023, 2023.6, 0.75)]
fig, ax = plt.subplots(figsize=(7.0, 2.1)); ax.axhline(0, color="#999999", lw=1, zorder=1)
for name, xm, xl, yv in ds:
    n = E[name]["total"]; c = "#C44E52" if name == "5G-NIDD" else "#4C72B0"
    ax.plot([xm, xl], [0, yv*0.8], color="#BBBBBB", lw=0.8, zorder=1); ax.scatter(xm, 0, s=n*8, color=c, alpha=0.85, edgecolor="white", zorder=3)
    ax.text(xl, yv, f"{name}\n{n} papers", ha="center", va="center", fontsize=7, color="#A33A3E" if name == "5G-NIDD" else "#2F4F7F")
ax.set_xlim(2007.8, 2024.8); ax.set_ylim(-2.0, 2.0); ax.set_yticks([]); ax.spines["left"].set_visible(False)
ax.set_xticks(range(2009, 2025, 2)); ax.set_xlabel("Release year of the dataset"); ax.set_title("Public datasets the field relies on (marker area = corpus papers naming it)")
save(fig, "fig_timeline")
