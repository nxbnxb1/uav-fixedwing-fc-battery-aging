"""Vẽ các hình chính cho bài báo từ kết quả đã lưu trong ket_qua/ (hình 1 và 3 mô phỏng lại). Kết quả: ket_qua/hinh_*.png.
Mỗi hình được kiểm tra chữ đè nhau trước khi lưu; có đè thì báo lỗi.

Hình 1: công suất FC và SOC theo thời gian, ba cách bay, nguồn già, gió đo thật.
Hình 2: chi phí mỗi chuyến đắt hơn bao nhiêu % so với quy hoạch động (ket_qua/so_voi_toi_uu.txt).
Hình 3: vùng cất cánh được theo nhiệt độ và mức mất dung lượng (tính lại trên lưới mịn bằng ban_do_cat_canh.V_min).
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

from concurrent.futures import ProcessPoolExecutor  # noqa: E402

G = os.path.join(os.path.dirname(__file__), "..", "ket_qua")
DEN, DO, XANH = "#4d4d4d", "#b0563f", "#1f4e79"           # bám tải, phương án phụ, phương án đề xuất


def phong():
    """Phông có chân kiểu Times có đủ dấu tiếng Việt; không có thì dùng DejaVu Serif."""
    from matplotlib import font_manager as fm
    from matplotlib.ft2font import FT2Font
    for f in ("Times New Roman", "Liberation Serif", "Tinos", "TeX Gyre Termes", "STIXGeneral"):
        try:
            c = FT2Font(fm.findfont(f, fallback_to_default=False)).get_charmap()
        except ValueError:
            continue
        if all(ord(x) in c for x in "ếệặữợỹđơư₂"[:-1]):
            return f
    return "DejaVu Serif"


PHONG = phong()
plt.rcParams.update({"font.family": [PHONG, "DejaVu Serif"], "mathtext.fontset": "stix", "font.size": 9, "axes.labelsize": 9, "xtick.labelsize": 8,
                     "ytick.labelsize": 8, "legend.fontsize": 8, "axes.linewidth": 0.6, "axes.edgecolor": "black", "text.color": "black",
                     "xtick.direction": "in", "ytick.direction": "in", "xtick.top": True, "ytick.right": True, "xtick.major.width": 0.6,
                     "ytick.major.width": 0.6, "xtick.major.size": 3, "ytick.major.size": 3, "lines.linewidth": 1.1, "patch.linewidth": 0.6,
                     "hatch.linewidth": 0.5, "legend.frameon": False, "legend.handlelength": 2.2})


def doc(ten):
    return open(os.path.join(G, ten), encoding="utf-8").read()


def luu(fig, ten):
    """Lưu hình; dừng nếu có hai đoạn chữ đè nhau."""
    fig.canvas.draw()
    ve = fig.canvas.get_renderer()
    ch = [t for t in fig.findobj(matplotlib.text.Text) if t.get_visible() and t.get_text().strip()]
    o = [(t.get_text(), t.get_window_extent(ve)) for t in ch]
    de = [(a[0], b[0]) for i, a in enumerate(o) for b in o[i + 1:] if a[1].overlaps(b[1]) and a[0] != b[0]]
    assert not de, f"{ten}: chữ đè nhau {de}"
    fig.savefig(os.path.join(G, ten), dpi=300, bbox_inches="tight", pad_inches=0.04, facecolor="white")
    plt.close(fig)


def so(x, n=1):
    return f"{x:.{n}f}".replace(".", ",")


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
    CB = [("bám tải", DEN, "-", ems.ChiaTai(P_pin=0.0)),
          ("FC êm, chừa cố định 35%", DO, (0, (5, 1.5)), ems.ChiaTai(P_pin=220.0, tau=60.0, hoi=True, SOC_giu=0.35)),
          ("FC êm, gánh tính theo chuyến", XANH, "-", ems.ChiaTai(P_pin=Pp, tau=60.0, hoi=True, SOC_giu=R, het_suc=True, ke_hoach=kh))]
    fig, ax = plt.subplots(4, 1, figsize=(5.6, 5.8), sharex=True, gridspec_kw={"height_ratios": [1, 1, 1, 1.9], "hspace": 0.09})
    for k, (ten, mau, net, e) in enumerate(CB):
        o, r = run_mission(st.he("già"), h, e)
        t = o["t"] / 60
        ax[k].plot(t, dc.P.fc.eta_dc * o["P_fc"], color=mau, lw=0.5)
        ax[k].set(ylim=(0, 700), yticks=(0, 200, 400, 600))
        ax[k].text(0.015, 0.09, f"({'abc'[k]}) {ten}", transform=ax[k].transAxes)
        ax[3].plot(t, 100 * o["soc"], color=mau, ls=net, label=ten[0].upper() + ten[1:])
    ax[1].set_ylabel("Công suất fuel cell (W)")
    ax[3].axhline(30, color="black", lw=0.7, ls=":")
    ax[3].text(2, 25.5, "SOC tối thiểu cho phép")
    ax[3].text(0.015, 0.05, "(d)", transform=ax[3].transAxes)
    ax[3].set(xlim=(0, 126), ylim=(15, 102), yticks=range(20, 101, 20), xlabel="Thời gian bay (phút)", ylabel="SOC của pin (%)")
    ax[3].legend(loc="upper right")
    fig.align_ylabels(ax)
    luu(fig, "hinh_1_chuyen_bay_nguon_gia.png")


def hinh2():
    kq, ca = {}, None
    for l in doc("so_voi_toi_uu.txt").split("\n"):
        if l.startswith("nguồn "):
            ca = l.strip(); kq[ca] = {}
        elif m := re.match(r"\s+(\S+)\s+[\d.]+ \(\s*([+-][\d.]+)%", l):
            kq[ca][m[1]] = float(m[2])
    CA = [("Nguồn mới\n1 giờ", "nguồn mới, RAAVEN mạnh, 1 h"), ("Nguồn già\n1 giờ", "nguồn già, RAAVEN mạnh, 1 h"), ("Nguồn mới\n2 giờ", "nguồn mới, RAAVEN mạnh, 2 h"),
          ("Nguồn già vừa\n2 giờ", "nguồn già vừa, RAAVEN mạnh, 2 h"), ("Nguồn già\n2 giờ", "nguồn già, RAAVEN mạnh, 2 h")]
    CB = [("A", "Bám tải", "#8c8c8c", None), ("E", "FC êm, gánh cố định 220 W", "#e3c4b8", "////"), ("E*v", "FC êm, gánh tính theo chuyến", XANH, None)]
    fig, ax = plt.subplots(figsize=(5.6, 2.7))
    for j, (c, ten, mau, soc) in enumerate(CB):
        x = np.arange(len(CA)) + (j - 1) * 0.25
        v = [kq[k][c] for _, k in CA]
        ax.bar(x, v, 0.25, color=mau, hatch=soc, edgecolor="black", label=ten)
        for a, b in zip(x, v):
            ax.text(a, b + 1.5, so(b), ha="center", va="bottom", fontsize=7)
    ax.set_xticks(range(len(CA)), [c[0] for c in CA])
    ax.tick_params(axis="x", length=0)
    ax.set(xlim=(-0.55, len(CA) - 0.45), ylim=(0, 150), yticks=range(0, 151, 30), ylabel="Chi phí vượt mức tối ưu (%)")
    ax.legend(loc="upper right")
    luu(fig, "hinh_2_so_voi_toi_uu.png")


def _o(a):
    from ban_do_cat_canh import V_min
    return V_min(*a)


def hinh3():
    T, M = np.arange(0.0, 30.1, 2.0), np.arange(0.0, 30.1, 3.0)
    viec = [(m, t, c) for c in ("bay luôn", "siêu tụ") for m in M for t in T]
    with ProcessPoolExecutor() as ex:
        V = np.array(list(ex.map(_o, viec, chunksize=8))).reshape(2, len(M), len(T))
    muc = np.arange(2.0, 3.81, 0.2)
    fig, ax = plt.subplots(1, 2, figsize=(5.8, 2.7), sharey=True, gridspec_kw={"wspace": 0.08})
    for k, ten in enumerate(("(a) không siêu tụ", "(b) có siêu tụ 10S2P")):
        c = ax[k].contourf(T, M, np.clip(V[k], 2.0, 3.8), levels=muc, cmap="GnBu", alpha=0.9)
        d = ax[k].contour(T, M, V[k], levels=[2.6, 2.8, 3.2, 3.4, 3.6], colors="black", linewidths=0.5)
        def vi_tri(muc_V, m):                       # điểm trên đường mức ở mức mất dung lượng m
            v = V[k][int(m / 3)]
            i = int(np.argmax(v >= muc_V))
            return None if v[0] >= muc_V or i == 0 else (float(np.interp(muc_V, v[i - 1:i + 1], T[i - 1:i + 1])), m)
        cho = [q for q in (vi_tri(v, m) for v, m in ((2.6, 27), (2.8, 21), (3.2, 12), (3.4, 6), (3.6, 3))) if q and 1.5 < q[0] < 28.5]
        ax[k].clabel(d, fmt=lambda v: so(v), fontsize=7, inline_spacing=3, manual=cho)
        e = ax[k].contour(T, M, V[k], levels=[3.0], colors=[DO], linewidths=1.6)
        ax[k].clabel(e, fmt=lambda v: so(v) + " V", fontsize=8, inline_spacing=3, manual=[vi_tri(3.0, 18)])
        ax[k].set_title(ten, fontsize=9, pad=4)
        ax[k].set(xlabel="Nhiệt độ ngoài trời (°C)", xticks=range(0, 31, 5), yticks=range(0, 31, 5))
    ax[0].set_ylabel("Dung lượng pin đã mất (%)")
    b = fig.colorbar(c, ax=ax, pad=0.02, aspect=22, ticks=np.arange(2.0, 3.81, 0.4))
    b.ax.set_yticklabels([("≤ " if v < 2.1 else "") + so(v) for v in np.arange(2.0, 3.81, 0.4)])
    b.set_label("Điện áp thấp nhất (V/cell)")
    b.outline.set_linewidth(0.6)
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
    CB = [("bám tải", "Bám tải", DEN, "o"), ("FC êm, dự trữ cố định 35%", "FC êm, chừa cố định 35%", DO, "s"),
          ("FC êm, dự trữ theo mức già", "FC êm, chừa theo mức già", XANH, "D")]
    TS = [("mỗi tuần 1 chuyến", "1 chuyến/tuần"), ("mỗi ngày 1 chuyến", "1 chuyến/ngày"), ("mỗi ngày 4 chuyến", "4 chuyến/ngày")]
    fig, ax = plt.subplots(figsize=(4.4, 2.9))
    for j, (c, ten, mau, d) in enumerate(CB):
        x = np.arange(3) + (j - 1) * 0.17
        y61, y96 = (np.array([q[k][c] / 1000 for k, _ in TS]) for q in (a, b))
        ax.vlines(x, np.minimum(y61, y96), np.maximum(y61, y96), color=mau, lw=1.1)
        ax.plot(x, y61, d, color=mau, mfc="white", ms=4.5, mew=0.9)
        ax.plot(x, y96, d, color=mau, ms=4.5, mew=0.9, label=ten)
    ax.plot([], [], "o", color="black", mfc="white", ms=4.5, mew=0.9, label="Rỗng: FC già 61 µV/ngày khi cất kho")
    ax.plot([], [], "o", color="black", ms=4.5, mew=0.9, label="Đặc: FC già 96 µV/ngày khi cất kho")
    ax.set_xticks(range(3), [t for _, t in TS])
    ax.set(xlim=(-0.5, 2.5), ylim=(0, 13), yticks=range(0, 13, 2), ylabel="Chi phí mỗi năm (nghìn USD)")
    ax.legend(loc="upper left", handlelength=1.2)
    luu(fig, "hinh_4_chi_phi_moi_nam.png")


if __name__ == "__main__":
    print("phông:", PHONG)
    for f in (hinh2, hinh3, hinh4, hinh1):
        f()
        print("xong", f.__name__, flush=True)
