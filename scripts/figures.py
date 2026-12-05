"""Speedup, efficiency, Karp-Flatt va bieu do cho plot_results.py (viec C6).

Khong chay truc tiep file nay; dung:  python scripts/plot_results.py [thi nghiem ...]

Moc T1 (ke hoach muc 6: "ban tuan tu tot nhat, co cung muc vectorization voi ban song song"):
    - chi lay trong CUNG thi nghiem (cung phien do): so lieu giua cac phien khong so sanh duoc,
      vi trang thai may (nguon, nhiet) thay doi (docs/ket_qua_tile_shape.md, muc 5);
    - trong cac chuong trinh tuan tu (*_seq) cung bai toan, cung n, cung muc vectorization
      (variant bat dau bang "novec" hoac la "plain" -> vo huong; con lai -> simd),
      lay cau hinh co median t_compute nho nhat (moi block size, moi thu tu vong lap).

Voi cau hinh chay p thread, thoi gian median Tp (tai lieu ly thuyet, muc 3):
    speedup      S = T1 / Tp
    efficiency   E = S / p
    Karp-Flatt   e = (1/S - 1/p) / (1 - 1/p)   (p > 1): ti le phan "noi tiep" do duoc; e tang theo p
                 nghia la chi phi song song (dong bo, bang thong) tang, khong chi do phan tuan tu.
    S_self       T(cung chuong trinh, cung cau hinh, 1 thread) / Tp: kha nang mo rong cua rieng
                 ban song song, tach khoi chi phi cua no o 1 thread so voi ban tuan tu.
Thanh loi cua speedup: T1 / Tp_q3 den T1 / Tp_q1 (khoang IQR cua Tp; T1 lay median). Efficiency va
Karp-Flatt tinh tu hai dau mut do (e giam khi S tang, nen e_lo = e(S_hi), e_hi = e(S_lo)).
Moi bieu do deu dung thanh loi Q1-Q3 (tren t_compute, hoac tren tung pha o bieu do cac pha).
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

# Bang mau phan loai (thu tu co dinh, da kiem dinh mu mau tren nen sang), van ban mau xam.
SERIES = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#6250d6", "#e34948"]
SURFACE = "#fcfcfb"
TEXT = "#0b0b0b"
TEXT_2 = "#52514e"
GRID = "#e4e3df"
REF = "#9b9a96"          # duong tham chieu (ly tuong, so loi vat ly)
PHYSICAL_CORES = 6       # may do i7-9850H

SEQ_SUFFIX = "_seq"


def vec_class(variant: str) -> str:
    v = str(variant)
    return "scalar" if v.startswith("novec") or v == "plain" else "simd"


def is_sequential(program: str) -> bool:
    return str(program).endswith(SEQ_SUFFIX)


# ---------------------------------------------------------------- speedup

def compute_speedup(summary: pd.DataFrame) -> pd.DataFrame:
    """Them T1 va speedup cho moi cau hinh khong tuan tu. summary: ket qua cua summarize()."""
    s = summary.copy()
    s["vec"] = s["variant"].map(vec_class)
    seq = s[s["program"].map(is_sequential)]
    rows = []
    for _, r in s[~s["program"].map(is_sequential)].iterrows():
        base = seq[(seq["experiment"] == r["experiment"]) & (seq["problem"] == r["problem"]) &
                   (seq["n"] == r["n"]) & (seq["vec"] == r["vec"])]
        out = r.to_dict()
        if base.empty:
            out.update(t1=np.nan, baseline="")
        else:
            b = base.loc[base["t_compute_median"].idxmin()]
            out["t1"] = b["t_compute_median"]
            out["baseline"] = f"{b['program']} {b['variant']} b={b['block']}"
        p = int(r["threads"])
        tp = r["t_compute_median"]
        out["speedup"] = out["t1"] / tp
        out["speedup_lo"] = out["t1"] / r["t_compute_q3"]
        out["speedup_hi"] = out["t1"] / r["t_compute_q1"]
        out["efficiency"] = out["speedup"] / p
        out["karp_flatt"] = _karp_flatt(out["speedup"], p)
        out["karp_flatt_lo"] = _karp_flatt(out["speedup_hi"], p)
        out["karp_flatt_hi"] = _karp_flatt(out["speedup_lo"], p)
        same =s[(s["experiment"] == r["experiment"]) & (s["build"] == r["build"]) &
                 (s["program"] == r["program"]) & (s["variant"] == r["variant"]) & (s["n"] == r["n"]) &
                 (s["block"] == r["block"]) & (s["sched"] == r["sched"]) & (s["pinned"] == r["pinned"]) &
                 (s["threads"] == 1)]
        out["speedup_self"] = same["t_compute_median"].iloc[0] / tp if not same.empty else np.nan
        rows.append(out)
    cols = ["experiment", "build", "program", "problem", "variant", "n", "block", "threads", "sched", "pinned",
            "runs", "t_compute_median", "t1", "baseline", "speedup", "speedup_lo", "speedup_hi", "efficiency",
            "karp_flatt", "speedup_self", "karp_flatt_lo", "karp_flatt_hi"]
    return pd.DataFrame(rows, columns=cols)


def _karp_flatt(speedup: float, p: int) -> float:
    return (1 / speedup - 1 / p) / (1 - 1 / p) if p > 1 else np.nan


# ---------------------------------------------------------------- ve

def _style(ax, xlabel: str, ylabel: str) -> None:
    ax.set_facecolor(SURFACE)
    ax.grid(True, color=GRID, linewidth=0.8, linestyle="-")
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(GRID)
    ax.tick_params(colors=TEXT_2, labelsize=9)
    ax.set_xlabel(xlabel, color=TEXT_2, fontsize=9)
    ax.set_ylabel(ylabel, color=TEXT_2, fontsize=9)


def _new_figure(nrows: int, ncols: int, width: float, height: float):
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(nrows, ncols, figsize=(width, height), squeeze=False, facecolor=SURFACE)
    return fig, axes


def _save(fig, path: Path, title: str, subtitle: str, legend_rows: int = 0) -> Path:
    import textwrap

    import matplotlib.pyplot as plt
    h = fig.get_figheight()  # inch; dat tieu de theo inch de khong chong nhau o moi chieu cao
    lines = textwrap.wrap(subtitle, width=int(fig.get_figwidth() * 15))  # ~15 ky tu co 9 moi inch
    fig.text(0.01, 1 - 0.18 / h, title, ha="left", va="top", fontsize=12, color=TEXT, fontweight="bold")
    fig.text(0.01, 1 - 0.45 / h, "\n".join(lines), ha="left", va="top", fontsize=9, color=TEXT_2)
    top = 0.7 + 0.17 * (len(lines) - 1)
    fig.tight_layout(rect=(0, (0.1 + 0.25 * legend_rows) / h, 1, 1 - top / h))
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=150, facecolor=SURFACE)
    plt.close(fig)
    return path


def _line(ax, x, y, color, label, lo=None, hi=None):
    if lo is not None and hi is not None:
        yerr = np.vstack([np.asarray(y) - np.asarray(lo), np.asarray(hi) - np.asarray(y)])
        ax.errorbar(x, y, yerr=yerr, fmt="none", ecolor=color, elinewidth=1, capsize=2.5, alpha=0.8)
    ax.plot(x, y, color=color, linewidth=2, marker="o", markersize=6, markeredgecolor=SURFACE,
            markeredgewidth=1.5, label=label, solid_joinstyle="round", solid_capstyle="round")


def _series_label(r, with_block: bool = False) -> str:
    parts = [str(r["program"]), str(r["variant"])]
    if with_block:
        parts.append(f"b={int(r['block'])}")
    if r["build"] != "default":
        parts.append(f"build {r['build']}")
    if int(r["pinned"]):
        parts.append("ghim")
    return " ".join(parts)


def _plot_compare_bars(g: pd.DataFrame, labels: list[str], color: dict, exp: str, problem: str, n: int,
                       fig_dir: Path) -> Path:
    """Thi nghiem chi co 1-2 muc thread (vi du E4, E6, E7): cot nhom speedup, moi o mot (so thread, lich)."""
    groups = sorted({(int(t), s) for t, s in zip(g["threads"], g["sched"])})
    fig, axes = _new_figure(1, len(groups), max(8.0, 3.2 * len(groups)), 4.8)
    ymax = max(float(g["speedup_hi"].max()), 1.0) * 1.18
    for c, (p, sc) in enumerate(groups):
        ax = axes[0][c]
        d = g[(g["threads"] == p) & (g["sched"] == sc)].set_index("label")
        present = [lab for lab in labels if lab in d.index]
        x = np.arange(len(present))
        sv = d.loc[present, "speedup"].to_numpy()
        lo = d.loc[present, "speedup_lo"].to_numpy()
        hi = d.loc[present, "speedup_hi"].to_numpy()
        ax.bar(x, sv, width=0.6, color=[color[lab] for lab in present], edgecolor=SURFACE, linewidth=2)
        ax.errorbar(x, sv, yerr=np.vstack([sv - lo, hi - sv]), fmt="none", ecolor=TEXT_2, elinewidth=1, capsize=2.5)
        for xi, v, h in zip(x, sv, hi):
            ax.text(xi, h + ymax * 0.01, f"{v:.2f}".replace(".", ","), ha="center", va="bottom", fontsize=8,
                    color=TEXT)
        ax.axhline(p, color=REF, linewidth=1)
        ax.text(len(present) - 0.5, p, f"lý tưởng S = {p}", ha="right", va="bottom", fontsize=7, color=TEXT_2)
        ax.set_xticks(x)
        ax.set_xticklabels([""] * len(present))
        ax.set_ylim(0, max(ymax, p * 1.08))
        _style(ax, "", "Speedup S = T1 / Tp" if c == 0 else "")
        ax.set_title(f"{p} thread, lịch {sc}", fontsize=10, color=TEXT, loc="left")
    from matplotlib.patches import Patch
    handles = [Patch(facecolor=color[lab], label=lab) for lab in labels]
    ncol = min(3, len(labels))
    fig.legend(handles=handles, loc="lower center", ncol=ncol, frameon=False, fontsize=8, labelcolor=TEXT,
               bbox_to_anchor=(0.5, 0.0))
    base = g["baseline"].dropna().unique()
    sub = f"{problem}, n = {n}. Số trên cột: speedup (median). T1 = bản tuần tự nhanh nhất cùng thí nghiệm: " \
          f"{'; '.join(base)}. Thanh lỗi: IQR của Tp."
    return _save(fig, fig_dir / exp / f"compare_n{n}.png", f"{exp}: so sánh speedup", sub,
                 legend_rows=-(-len(labels) // ncol))


def plot_scaling(sp: pd.DataFrame, fig_dir: Path) -> list[Path]:
    """Moi (thi nghiem, n): luoi 3 hang (speedup, efficiency, Karp-Flatt) x cot theo lich."""
    out = []
    if sp.empty:
        return out
    for (exp, problem, n), g in sp.groupby(["experiment", "problem", "n"]):
        if g["threads"].nunique() < 2:
            continue
        g = g.copy()
        # Cung chuong trinh chay nhieu block size (vi du E5: b = 48 va b = 32) thi tach thanh duong rieng.
        with_block = bool((g.groupby("program")["block"].nunique() > 1).any())
        g["label"] = g.apply(lambda r: _series_label(r, with_block), axis=1)
        labels = sorted(g["label"].unique())
        if len(labels) > len(SERIES):
            print(f"CANH BAO: {exp} n={n}: {len(labels)} duong, qua {len(SERIES)} mau; bo qua bieu do")
            continue
        color = {lab: SERIES[i] for i, lab in enumerate(labels)}   # mau theo doi tuong, co dinh
        if g["threads"].nunique() <= 2:
            out.append(_plot_compare_bars(g, labels, color, exp, problem, n, fig_dir))
            continue
        scheds = sorted(g["sched"].unique())
        fig, axes = _new_figure(3, len(scheds), max(8.0, 4.6 * len(scheds)), 9.6)
        pmax = int(g["threads"].max())
        for c, sc in enumerate(scheds):
            gs = g[g["sched"] == sc]
            ax_s, ax_e, ax_k = axes[0][c], axes[1][c], axes[2][c]
            ideal = np.arange(int(g["threads"].min()), pmax + 1)
            ax_s.plot(ideal, ideal, color=REF, linewidth=1, label="lý tưởng (S = p)")
            ax_e.axhline(1.0, color=REF, linewidth=1)
            for lab in labels:
                d = gs[gs["label"] == lab].sort_values("threads")
                if d.empty:
                    continue
                x = d["threads"].to_numpy()
                _line(ax_s, x, d["speedup"], color[lab], lab, d["speedup_lo"], d["speedup_hi"])
                _line(ax_e, x, d["efficiency"], color[lab], lab, d["speedup_lo"] / x, d["speedup_hi"] / x)
                k = d[d["threads"] > 1]
                if not k.empty:
                    _line(ax_k, k["threads"].to_numpy(), k["karp_flatt"], color[lab], lab,
                          k["karp_flatt_lo"], k["karp_flatt_hi"])
            for ax in (ax_s, ax_e, ax_k):
                if pmax > PHYSICAL_CORES:
                    ax.axvline(PHYSICAL_CORES, color=REF, linewidth=1)
                ticks = sorted(g["threads"].unique())
                ax.set_xticks(ticks)
            ymax = max(float(gs["speedup_hi"].max()), 1.0)
            ax_s.set_ylim(0, max(ymax * 1.15, min(pmax, ymax * 2)))
            if pmax > PHYSICAL_CORES:
                ax_s.text(PHYSICAL_CORES, ax_s.get_ylim()[1] * 0.97, f" {PHYSICAL_CORES} lõi vật lý",
                          color=TEXT_2, fontsize=8, va="top")
            ax_e.set_ylim(0, max(1.15, float(gs["efficiency"].max()) * 1.15))
            kf = pd.concat([gs["karp_flatt_lo"], gs["karp_flatt_hi"]]).dropna()
            if not kf.empty:
                ax_k.set_ylim(min(0.0, float(kf.min()) * 1.15), max(0.05, float(kf.max()) * 1.15))
            ax_e.set_xlim(ax_s.get_xlim())
            ax_k.set_xlim(ax_s.get_xlim())
            _style(ax_s, "", "Speedup S = T1 / Tp")
            _style(ax_e, "", "Efficiency E = S / p")
            _style(ax_k, "Số thread p", "Karp–Flatt e")
            ax_s.set_title(f"lịch {sc}", fontsize=10, color=TEXT, loc="left")
        handles, names = axes[0][0].get_legend_handles_labels()
        ncol = min(3, len(names))
        fig.legend(handles, names, loc="lower center", ncol=ncol, frameon=False, fontsize=8,
                   labelcolor=TEXT, bbox_to_anchor=(0.5, 0.0))
        base = g["baseline"].dropna().unique()
        sub = f"{problem}, n = {n}. T1 = bản tuần tự nhanh nhất cùng thí nghiệm: {'; '.join(base)}. " \
              f"Thanh lỗi (cả ba hàng): Q1–Q3 của Tp."
        out.append(_save(fig, fig_dir / exp / f"scaling_n{n}.png", f"{exp}: tăng tốc theo số thread", sub,
                         legend_rows=-(-len(names) // ncol)))
    return out


def plot_block_sweep(s: pd.DataFrame, fig_dir: Path) -> list[Path]:
    """GFLOP/s theo block size, moi n mot duong (chuong trinh tuan tu quet b, vi du E3)."""
    out = []
    for (exp, build, program, variant), g in s.groupby(["experiment", "build", "program", "variant"]):
        if not is_sequential(program) or g["block"].nunique() < 3:
            continue
        ns = sorted(g["n"].unique())
        if len(ns) > len(SERIES):
            continue
        fig, axes = _new_figure(1, 1, 8.0, 5.0)
        ax = axes[0][0]
        bs = sorted(int(b) for b in g["block"].unique() if b not in ns)   # b = n ve o cot rieng
        x_whole = bs[-1] * 2                                              # cot "b = n" o mep phai
        for i, n in enumerate(ns):
            d = g[(g["n"] == n) & (g["block"] < n)].sort_values("block")
            flop = 2.0 * float(n) ** 3
            y = flop / d["t_compute_median"] / 1e9
            lo = flop / d["t_compute_q3"] / 1e9
            hi = flop / d["t_compute_q1"] / 1e9
            best = d.loc[y.idxmax()]
            _line(ax, d["block"].to_numpy(), y.to_numpy(), SERIES[i],
                  f"n = {n} (nhanh nhất ở b = {int(best['block'])})", lo.to_numpy(), hi.to_numpy())
            ax.plot([best["block"]], [y.max()], marker="o", markersize=11, markerfacecolor="none",
                    markeredgecolor=SERIES[i], markeredgewidth=1.5)
            whole = g[(g["n"] == n) & (g["block"] >= n)]
            if not whole.empty:
                gw = flop / whole["t_compute_median"].iloc[0] / 1e9
                ax.plot([x_whole], [gw], marker="o", markersize=6, color=SERIES[i], markeredgecolor=SURFACE,
                        markeredgewidth=1.5, linestyle="none")
        ax.set_xscale("log", base=2)
        ax.set_xticks(bs + [x_whole])
        ax.set_xticklabels([str(b) for b in bs] + ["b = n"], rotation=45)
        ax.axvline((bs[-1] * x_whole) ** 0.5, color=GRID, linewidth=1.5)   # vach ngan cot "b = n"
        ax.set_ylim(0, None)
        _style(ax, "Block size b (thang log2)", "GFLOP/s (median)")
        ax.legend(frameon=False, fontsize=8, labelcolor=TEXT, loc="upper right")
        title = f"{exp}: tốc độ theo block size"
        sub = f"{program} --variant {variant}, 1 thread. Vòng tròn rỗng: b nhanh nhất. Cột phải: b = n " \
              f"(không chia block). Thanh lỗi: IQR."
        suffix = "" if build == "default" else f"_{build}"
        out.append(_save(fig, fig_dir / exp / f"block_sweep_{program}_{variant}{suffix}.png", title, sub))
    return out


def _time_unit(tmax: float) -> tuple[float, str]:
    """He so va don vi de truc thoi gian de doc: s, ms hoac µs."""
    if tmax >= 1:
        return 1.0, "s"
    if tmax >= 1e-3:
        return 1e3, "ms"
    return 1e6, "µs"


def _fmt_time(t: float) -> str:
    k, unit = _time_unit(t)
    return f"{t * k:.3g} {unit}".replace(".", ",")


def plot_variant_bars(s: pd.DataFrame, fig_dir: Path) -> list[Path]:
    """Thoi gian theo bien the, moi n mot o (chuong trinh tuan tu co nhieu bien the, vi du E2)."""
    out = []
    for (exp, build, program), g in s.groupby(["experiment", "build", "program"]):
        if not is_sequential(program) or g["variant"].nunique() < 2 or g["block"].nunique() > 1:
            continue
        variants = sorted(g["variant"].unique())
        if len(variants) > len(SERIES):
            continue
        ns = sorted(g["n"].unique())
        fig, axes = _new_figure(1, len(ns), 3.6 * len(ns), 4.4)
        for c, n in enumerate(ns):
            ax = axes[0][c]
            d = g[g["n"] == n].set_index("variant").reindex(variants)
            x = np.arange(len(variants))
            k, unit = _time_unit(float(d["t_compute_q3"].max()))
            med = d["t_compute_median"].to_numpy()
            yerr = np.vstack([med - d["t_compute_q1"].to_numpy(), d["t_compute_q3"].to_numpy() - med]) * k
            ax.bar(x, med * k, width=0.6, color=[SERIES[i] for i in range(len(variants))], edgecolor=SURFACE,
                   linewidth=2)
            ax.errorbar(x, med * k, yerr=yerr, fmt="none", ecolor=TEXT_2, elinewidth=1, capsize=2.5)
            top = float(d["t_compute_q3"].max()) * k
            for xi, m, mx in zip(x, med, d["t_compute_q3"].to_numpy()):
                ax.text(xi, mx * k + top * 0.02, _fmt_time(m), ha="center", va="bottom", fontsize=7, color=TEXT,
                        rotation=0 if len(variants) <= 6 else 90)
            ax.set_xticks(x)
            ax.set_xticklabels(variants, fontsize=9)
            ax.set_ylim(0, top * 1.15)
            _style(ax, "", f"t_compute ({unit}, median)")
            ax.set_title(f"n = {n}", fontsize=10, color=TEXT, loc="left")
        suffix = "" if build == "default" else f"_{build}"
        out.append(_save(fig, fig_dir / exp / f"variants_{program}{suffix}.png", f"{exp}: thời gian theo biến thể",
                         f"{program}, 1 thread. Mỗi ô một kích thước, trục y riêng. Thanh lỗi: Q1–Q3 (IQR) "
                         f"của các lần chạy."))
    return out


def _num(v: float, digits: int) -> str:
    return f"{v:.{digits}f}".replace(".", ",")


def plot_phases(s: pd.DataFrame, fig_dir: Path) -> list[Path]:
    """Tich vo huong, n lon nhat cua moi thi nghiem: cot chong cac pha (median), moi bien the mot o.

    Thanh loi cua tung pha la Q1-Q3 cua chinh pha do, dat o dinh doan cua no. Tong cac median khong bang
    dung median t_total (lech vai ms do phan ngoai ba pha, vi du cap phat), nen so tren cot la median t_total.
    """
    out = []
    phases = [("t_init", "khởi tạo (t_init)"), ("t_compute", "tính toán (t_compute)"), ("t_io", "I/O (t_io)")]
    need = [f"{p}_{q}" for p, _ in phases for q in ("median", "q1", "q3")]
    if any(c not in s.columns for c in need):
        return out
    for exp, g in s[s["problem"] == "dot"].groupby("experiment"):
        n = int(g["n"].max())
        g = g[(g["n"] == n) & (g["build"] == "default")]
        variants = sorted(g["variant"].unique())
        shown = [(p, name) for p, name in phases if float(g[f"{p}_q3"].max()) > 0]   # bo pha luon bang 0
        fig, axes = _new_figure(1, len(variants), max(8.0, 4.8 * len(variants)), 4.8)
        ymax = float(g["t_total_q3"].max()) * 1e3 * 1.16
        for c, v in enumerate(variants):
            ax = axes[0][c]
            d = g[g["variant"] == v].copy()
            d["seq"] = d["program"].map(is_sequential)
            d = d.sort_values(["seq", "threads"], ascending=[False, True])
            x = np.arange(len(d))
            bottom = np.zeros(len(d))
            whiskers = []
            for i, (p, name) in enumerate(shown):
                med = d[f"{p}_median"].to_numpy() * 1e3
                ax.bar(x, med, bottom=bottom, width=0.6, color=SERIES[i], edgecolor=SURFACE, linewidth=2,
                       label=name if c == 0 else None)
                top = bottom + med
                whiskers.append((top, med - d[f"{p}_q1"].to_numpy() * 1e3, d[f"{p}_q3"].to_numpy() * 1e3 - med))
                bottom = top
            for top, down, up in whiskers:          # ve sau moi doan cot de khong bi doan tren che
                ax.errorbar(x, top, yerr=np.vstack([down, up]), fmt="none", ecolor=TEXT, elinewidth=1,
                            capsize=2.5, zorder=4)
            share = d["t_compute_median"].to_numpy() / d["t_total_median"].to_numpy()
            for xi, tot, sh in zip(x, d["t_total_median"].to_numpy() * 1e3, share):
                ax.text(xi, ymax * 0.955, f"{tot:.0f} ms\ntính {sh * 100:.0f}%", ha="center", va="top",
                        fontsize=7, color=TEXT)
            ax.set_xticks(x)
            ax.set_xticklabels(["tuần tự" if sq else f"{int(t)} thread" for sq, t in zip(d["seq"], d["threads"])],
                               fontsize=8)
            ax.set_ylim(0, ymax)
            _style(ax, "", "Thời gian (ms, median)" if c == 0 else "")
            ax.set_title(f"biến thể {v}", fontsize=10, color=TEXT, loc="left")
        handles, names = axes[0][0].get_legend_handles_labels()
        fig.legend(handles, names, loc="lower center", ncol=len(names), frameon=False, fontsize=8,
                   labelcolor=TEXT, bbox_to_anchor=(0.5, 0.0))
        dropped = [name for p, name in phases if (p, name) not in shown]
        note = f" {', '.join(dropped)} bằng 0 ở mọi lần chạy (dữ liệu sinh theo seed, không đọc file)." \
            if dropped else ""
        sub = (f"dot, n = {n}. Mỗi cột: median từng pha, xếp chồng; số trên cùng: median t_total và tỉ lệ "
               f"t_compute / t_total. Thanh lỗi: Q1–Q3 của từng pha.{note} Tăng tốc chỉ tính trên t_compute.")
        out.append(_save(fig, fig_dir / exp / f"phases_n{n}.png", f"{exp}: thời gian theo pha", sub,
                         legend_rows=1))
    return out


# Bac thang GFLOP/s (slide 16): moi bac la mot cau hinh do trong phien C7, them mot buoc toi uu.
LADDER = [
    ("ijk tuần tự", "c7_e2_loop", dict(program="mm_seq", variant="ijk", n=1500)),
    ("ikj tuần tự", "c7_e2_loop", dict(program="mm_seq", variant="ikj", n=1500)),
    ("chia block b = 48", "c7_e3_block", dict(program="mm_block_seq", variant="simd", n=2000, block=48)),
    ("tile 6 thread, ghim", "c7_e7_pin", dict(program="mm_par_2d", variant="simd", n=2000, block=48, threads=6,
                                              sched="static", pinned=1)),
]


def plot_gflops_ladder(s: pd.DataFrame, fig_dir: Path) -> list[Path]:
    """GFLOP/s qua tung buoc toi uu nhan ma tran (LADDER). Chi ve khi co du cac thi nghiem can."""
    rows = []
    for label, exp, cond in LADDER:
        d = s[s["experiment"] == exp]
        for k, v in cond.items():
            d = d[d[k] == v]
        if len(d) != 1:
            return []
        rows.append((label, exp, d.iloc[0]))
    flop = np.array([2.0 * float(r["n"]) ** 3 for _, _, r in rows])
    y = flop / np.array([r["t_compute_median"] for _, _, r in rows]) / 1e9
    lo = flop / np.array([r["t_compute_q3"] for _, _, r in rows]) / 1e9
    hi = flop / np.array([r["t_compute_q1"] for _, _, r in rows]) / 1e9
    x = np.arange(len(rows))
    fig, axes = _new_figure(1, 1, 8.0, 5.0)
    ax = axes[0][0]
    ax.bar(x, y, width=0.6, color=SERIES[0], edgecolor=SURFACE, linewidth=2)
    ax.errorbar(x, y, yerr=np.vstack([y - lo, hi - y]), fmt="none", ecolor=TEXT_2, elinewidth=1, capsize=2.5)
    ax.set_yscale("log")
    ax.set_ylim(min(y) / 2.2, max(hi) * 2.6)
    for i, (xi, v, h) in enumerate(zip(x, y, hi)):
        step = "" if i == 0 else f"\n×{_num(v / y[i - 1], 1)} so với bậc trước"
        ax.text(xi, h * 1.12, f"{_num(v, 2 if v < 10 else 1)} GFLOP/s{step}", ha="center", va="bottom",
                fontsize=8, color=TEXT)
    ax.set_xticks(x)
    ax.set_xticklabels([f"{label}\nn = {int(r['n'])}\n({exp})" for label, exp, r in rows], fontsize=8)
    from matplotlib.ticker import FuncFormatter
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: _num(v, 0) if v >= 1 else _num(v, 1)))
    _style(ax, "", "GFLOP/s (median, thang log)")
    ax.grid(False, axis="x")
    sub = (f"Nhân ma trận, 2n³ phép tính. Mỗi cột là một cấu hình đo trong phiên C7; n ghi dưới cột (hai bậc đầu "
           f"n = 1500 vì E2 không đo n = 2000). Từ bậc đầu tới bậc cuối: ×{_num(y[-1] / y[0], 0)}. "
           f"Thanh lỗi: Q1–Q3.")
    return [_save(fig, fig_dir / "c7_tong_hop" / "gflops_bac_thang.png", "Nhân ma trận: GFLOP/s qua từng bước "
                  "tối ưu", sub)]


def make_figures(summary: pd.DataFrame, speedup: pd.DataFrame, fig_dir: Path) -> list[Path]:
    import matplotlib
    matplotlib.use("Agg")
    paths = []
    paths += plot_variant_bars(summary, fig_dir)
    paths += plot_block_sweep(summary, fig_dir)
    paths += plot_scaling(speedup, fig_dir)
    paths += plot_phases(summary, fig_dir)
    paths += plot_gflops_ladder(summary, fig_dir)
    return paths
