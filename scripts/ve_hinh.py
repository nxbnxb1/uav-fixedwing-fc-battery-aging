"""Vẽ các hình chính cho bài báo từ kết quả đã lưu trong ket_qua/ (hình 1 bay lại ba chuyến). Kết quả: ket_qua/hinh_*.png.

Hình 1: công suất FC và SOC theo thời gian, ba cách bay, nguồn già, gió đo thật.
Hình 2: chi phí mỗi chuyến so với quy hoạch động (ket_qua/so_voi_toi_uu.txt).
Hình 3: pin được mất tối đa bao nhiêu % thì còn cất cánh được, theo nhiệt độ (ket_qua/ban_do_cat_canh.txt).
Hình 4: chi phí mỗi năm theo tần suất bay (ket_qua/lich_thay_linh_kien.txt và _61.txt).
"""
import os
import re
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.dirname(__file__))
import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

G = os.path.join(os.path.dirname(__file__), "..", "ket_qua")
CHU, PHU, LUOI = "#191919", "#666666", "#e6e6e6"
XANH, CAM, NGOC = "#257de0", "#f47230", "#00b894"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": "#bdbdbd", "axes.labelcolor": PHU, "text.color": CHU,
                     "xtick.color": PHU, "ytick.color": PHU, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                     "grid.color": LUOI, "grid.linewidth": 0.8, "axes.axisbelow": True, "lines.linewidth": 2, "lines.solid_capstyle": "round",
                     "legend.frameon": False, "axes.titlesize": 10, "axes.titlelocation": "left"})


def doc(ten):
    return open(os.path.join(G, ten), encoding="utf-8").read()


def luu(fig, ten):
    fig.savefig(os.path.join(G, ten), dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def moc(ax, y, chu, x=0.0, ha="left"):
    ax.axhline(y, color=PHU, lw=1.5, ls=(0, (4, 2.7)), zorder=1)
    ax.annotate(chu, (x, y), xycoords=("axes fraction", "data"), xytext=(2 if ha == "left" else -2, 3), textcoords="offset points", ha=ha, color=PHU, fontsize=8)


def hinh1():
    import do_chac as dc
    import so_voi_toi_uu as st
    from uavsim import ems, run_mission
    from uavsim.do_muc_gia import P_max_fc, P_pin_theo_chuyen
    h, ke, y = dc.ho_so("RAAVEN mạnh", 2.0, 0.0), dc.ho_so("êm", 2.0, 0.0), st.he("già")
    Pm, Q = P_max_fc(dc.P, y.fc_dV, y.fc_kho), y.bat_aging.Q()
    Pp, R, _ = P_pin_theo_chuyen(dc.P, ke, Q, Pm)
    ht = ke["phase"] == "hanh_trinh"
    kh = (ke["t"][ht][-1] / 3600, Q * dc.P.bat.n_series * 3.6, 0.6 * ke["P_load"][ht].mean())
    CB = [("Bám tải", CAM, ems.ChiaTai(P_pin=0.0)),
          ("FC êm, gánh 220 W, chừa 35%", NGOC, ems.ChiaTai(P_pin=220.0, tau=60.0, hoi=True, SOC_giu=0.35)),
          ("FC êm, gánh tính theo chuyến", XANH, ems.ChiaTai(P_pin=Pp, tau=60.0, hoi=True, SOC_giu=R, het_suc=True, ke_hoach=kh))]
    fig, ax = plt.subplots(4, 1, figsize=(7, 7.4), sharex=True, gridspec_kw={"height_ratios": [1, 1, 1, 1.5], "hspace": 0.32})
    for k, (ten, mau, e) in enumerate(CB):
        o, r = run_mission(st.he("già"), h, e)
        t = o["t"] / 60
        ax[k].plot(t, dc.P.fc.eta_dc * o["P_fc"], color=mau, lw=1.0)
        ax[k].set_ylim(0, 900)
        ax[k].set_ylabel("W")
        ax[k].set_title(f"{ten}: công suất fuel cell (H₂ {r['H2_g']:.0f} g)")
        moc(ax[k], Pm, f"tối đa còn lại {Pm:.0f} W", 1.0, "right")
        ax[3].plot(t, 100 * o["soc"], color=mau, label=ten)
        ax[3].annotate(f"{100 * o['soc'][-1]:.0f}%", (t[-1], 100 * o["soc"][-1]), xytext=(5, -3), textcoords="offset points", fontsize=8)
    moc(ax[3], 30, "mức thấp nhất cho phép 30%")
    ax[3].set(ylim=(15, 102), xlabel="Thời gian bay (phút)", ylabel="%")
    ax[3].set_title("Mức pin còn lại")
    ax[3].legend(loc="upper right", fontsize=8)
    luu(fig, "hinh_1_chuyen_bay_nguon_gia.png")


def hinh2():
    kq, ca = {}, None
    for l in doc("so_voi_toi_uu.txt").split("\n"):
        if l.startswith("nguồn "):
            ca = l.strip(); kq[ca] = {}
        elif m := re.match(r"\s+(\S+)\s+([\d.]+) \(", l):
            kq[ca][m[1]] = float(m[2])
    CA = [("Mới, 1 giờ", "nguồn mới, RAAVEN mạnh, 1 h"), ("Già, 1 giờ", "nguồn già, RAAVEN mạnh, 1 h"), ("Mới, 2 giờ", "nguồn mới, RAAVEN mạnh, 2 h"),
          ("Già vừa, 2 giờ", "nguồn già vừa, RAAVEN mạnh, 2 h"), ("Già, 2 giờ", "nguồn già, RAAVEN mạnh, 2 h")]
    CB = [("A", "Bám tải", CAM, "o", 0), ("E", "FC êm, gánh 220 W", NGOC, "s", -0.16), ("E*v", "FC êm, gánh tính theo chuyến", XANH, "D", 0.16)]
    fig, ax = plt.subplots(figsize=(7, 3.2))
    for i, (_, k) in enumerate(CA):
        v = kq[k]
        ax.plot([v["DP"], v["A"]], [i, i], color="#d0d0d0", lw=1.5, zorder=1)
        ax.plot([v["DP"]] * 2, [i - 0.28, i + 0.28], color=CHU, lw=2, zorder=3, label="Tối ưu, biết trước tải" if i == 0 else None)
        for c, ten, mau, d, le in CB:
            ax.plot(v[c], i + le, d, color=mau, ms=7, mec="white", mew=1.2, zorder=4, label=ten if i == 0 else None)
        ax.annotate(f"+{100 * (v['A'] / v['DP'] - 1):.0f}%", (v["A"], i), xytext=(8, -3), textcoords="offset points", fontsize=8)
        ax.annotate(f"+{100 * (v['E*v'] / v['DP'] - 1):.0f}%", (v["E*v"], i + 0.16), xytext=(8, -4), textcoords="offset points", fontsize=8)
    ax.set_yticks(range(len(CA)), [c[0] for c in CA]); ax.invert_yaxis()
    ax.set(xlim=(0, 6.8), ylim=(len(CA) - 0.4, -0.6), xlabel="USD mỗi chuyến (H₂ + hao mòn do bay); % là phần đắt hơn mức tối ưu")
    ax.grid(axis="y", visible=False)
    ax.legend(loc="upper center", bbox_to_anchor=(0.45, 1.24), ncol=2, fontsize=8)
    luu(fig, "hinh_2_so_voi_toi_uu.png")


def hinh3():
    d = doc("ban_do_cat_canh.txt").split("\n1. ")[0]
    T = [int(x) for x in re.search(r"\(°C\):\s+(.*)", d)[1].split()]
    v = {}
    for ten in ("bay luôn", "sấy 25 °C", "siêu tụ"):
        s = re.search(rf"^   {ten}\s+((?:(?:–|>40|\d+)\s*)+)$", d, re.M)[1].split()
        v[ten] = [None if x == "–" else (40.0 if x == ">40" else float(x)) for x in s]
        assert len(v[ten]) == len(T)
    fig, ax = plt.subplots(figsize=(7, 3.4))
    for ten, nhan, mau, x, y in (("bay luôn", "Bay luôn", CAM, 15.8, 14), ("siêu tụ", "Có siêu tụ", NGOC, 1.3, 14), ("sấy 25 °C", "Sấy pin tới 25 °C", XANH, -9, 36.5)):
        p = [(a, b) for a, b in zip(T, v[ten]) if b is not None]
        x0 = [a for a, _ in p]; y0 = [b for _, b in p]
        ax.plot(x0, y0, color=mau, marker="o", ms=5, mec="white", mew=0.8, zorder=3)
        ax.annotate(nhan, (x, y), color=CHU, fontsize=9)
    moc(ax, 20, "ngưỡng thay thông dụng 20%", 1.0, "right")
    ax.axhspan(30, 41.5, color="#f4f4f4", zorder=0)
    ax.annotate("ngoại suy, ngoài vùng có số đo tin cậy", (-9, 31), xycoords="data", ha="left", color=PHU, fontsize=8)
    ax.set(xlim=(-10.5, 35.5), ylim=(0, 41.5), xlabel="Nhiệt độ ngoài trời (°C)", ylabel="Dung lượng pin đã mất tối đa (%)")
    ax.set_yticks([0, 10, 20, 30, 40], ["0", "10", "20", "30", "≥ 40"])
    luu(fig, "hinh_3_cat_canh_khi_pin_gia.png")


def hinh4():
    def lay(tep):
        d = doc(tep).split("2. LỊCH THAY")[1].split("3. ĐỘ NHẠY")[0]
        o = {}
        for k in re.split(r"\n\n", d):
            m = re.search(r"(mỗi \S+ \d chuyến); FC 6000 USD", k)
            if m:
                o[m[1]] = {t: float(re.search(rf"^\s+{t}\s+tốt nhất trong vùng có số đo\s+(\d+)", k, re.M)[1])
                           for t in ("bám tải", "FC êm, dự trữ cố định 35%", "FC êm, dự trữ theo mức già")}
        return o
    a, b = lay("lich_thay_linh_kien_61.txt"), lay("lich_thay_linh_kien.txt")
    CB = [("bám tải", "Bám tải", CAM), ("FC êm, dự trữ cố định 35%", "FC êm, luôn chừa 35%", NGOC), ("FC êm, dự trữ theo mức già", "FC êm, chừa theo mức già", XANH)]
    TS = [("mỗi tuần 1 chuyến", "1 chuyến/tuần"), ("mỗi ngày 1 chuyến", "1 chuyến/ngày"), ("mỗi ngày 4 chuyến", "4 chuyến/ngày")]
    fig, ax = plt.subplots(figsize=(7, 3.6))
    for i, (k, _) in enumerate(TS):
        for j, (c, ten, mau) in enumerate(CB):
            lo, hi = sorted((a[k][c] / 1000, b[k][c] / 1000))
            y = i + (j - 1) * 0.25
            ax.plot([lo, hi], [y, y], color=mau, lw=7, solid_capstyle="butt", zorder=3, label=ten if i == 0 else None)
            ax.annotate(f"{lo:.1f}–{hi:.1f}".replace(".", ","), (hi, y), xytext=(5, -3), textcoords="offset points", fontsize=8)
    ax.set_yticks(range(3), [t for _, t in TS]); ax.set_ylim(2.55, -0.55)
    ax.set(xlim=(0, 13.2), xlabel="Nghìn USD mỗi năm (thay linh kiện + H₂)\nKhoảng: fuel cell già 61 đến 96 µV/cell mỗi ngày khi cất kho")
    ax.grid(axis="y", visible=False)
    ax.legend(loc="upper center", bbox_to_anchor=(0.45, 1.13), ncol=3, fontsize=8)
    luu(fig, "hinh_4_chi_phi_moi_nam.png")


if __name__ == "__main__":
    for f in (hinh2, hinh3, hinh4, hinh1):
        f()
        print("xong", f.__name__, flush=True)
