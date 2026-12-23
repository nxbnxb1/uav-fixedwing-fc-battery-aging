"""Vẽ các hình chính cho bài báo từ kết quả đã lưu trong ket_qua/ (hình 1 và 3 mô phỏng lại). Kết quả: ket_qua/hinh_*.png.
Mỗi hình được kiểm tra chữ đè nhau trước khi lưu; có đè thì báo lỗi.

Hình 1: công suất FC và SOC theo thời gian, ba cách bay, nguồn già, gió đo thật.
Hình 2: chi phí mỗi chuyến đắt hơn bao nhiêu % so với quy hoạch động (ket_qua/so_voi_toi_uu.txt).
Hình 3: vùng cất cánh được theo nhiệt độ và mức mất dung lượng (tính lại trên lưới mịn bằng ban_do_cat_canh.V_min).
Hình 4: chi phí mỗi năm theo tần suất bay (ket_qua/lich_thay_linh_kien.txt và _61.txt).
Hình 5: mô hình lão hoá so với số đo: fuel cell và siêu tụ (ket_qua/kiem_lao_hoa_fc_sieu_tu.txt), pin (ket_qua/khop_lao_hoa_pin.txt và dữ liệu Torino).
Hình 6: sơ đồ hệ nguồn và quy trình mỗi chuyến bay.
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
    ax[3].text(14, 24.5, "SOC tối thiểu cho phép", fontsize=8)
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
        d = ax[k].contour(T, M, V[k], levels=[2.6, 3.4], colors="black", linewidths=0.5, linestyles="--")
        def vi_tri(muc_V, m):                       # điểm trên đường mức ở mức mất dung lượng m
            v = V[k][int(m / 3)]
            i = int(np.argmax(v >= muc_V))
            return None if v[0] >= muc_V or i == 0 else (float(np.interp(muc_V, v[i - 1:i + 1], T[i - 1:i + 1])), m)
        cho = [q for q in (vi_tri(v, m) for v, m in ((2.6, 27), (3.4, 6))) if q and 1.5 < q[0] < 28.5]
        ax[k].clabel(d, fmt=lambda v: so(v), fontsize=7, inline_spacing=3, manual=cho)
        e = ax[k].contour(T, M, V[k], levels=[3.0], colors="black", linewidths=1.8)
        ax[k].clabel(e, fmt=lambda v: so(v) + " V", fontsize=8, inline_spacing=3, manual=[vi_tri(3.0, 15)])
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


def hinh5():
    d = doc("kiem_lao_hoa_fc_sieu_tu.txt")
    cot = d.split("\n")[1].split()
    i_macdinh, i_phuchoi = cot.index("co_cat_giu") - len(cot), cot.index("cat_giu_phuc_hoi") - len(cot)

    def dong(khoa, do, cot_mh):
        l = next(x for x in d.split("\n") if khoa in x)
        return do, float(l.split()[cot_mh])
    # (đo mV/cell, mô hình mV/cell), nhóm: 0 = dùng để khớp hệ số, 1 = kiểm tra độc lập, 2 = ngoài phạm vi (tắt máy không kiểm soát, vận hành sai)
    FC = [("1", *dong("[Vi20] 1291", 67.0, i_macdinh), 0), ("2", *dong("[Pa21] cất", 73.0, i_macdinh), 0), ("3", *dong("vừa lấy ra, trung bình", 152.0, i_macdinh), 1),
          ("4", *dong("sau 6 tuần chạy phục hồi", 102.0, i_phuchoi), 0), ("5", *dong("từ lần 200 tới 1600", 115.0, i_macdinh), 2),
          ("6", *dong("CC: từ lần 200 tới 1800", 197.0, i_macdinh), 2), ("7", *dong("LC (kiểu bay drone)", 77.0, i_macdinh), 2), ("8", *dong("[Lu20] 74,6 h", 118.0, i_macdinh), 2)]
    SC = [(float(m[3]), float(m[4]), "ngoại suy" in m[0]) for m in re.finditer(r"(  (\d\.\d) V, (?:\d+) °C: đo\s+(\d+) h[^|]*)\| \[Kv15\]\s+(\d+) h", d)]
    assert len(SC) == 9, len(SC)
    k = doc("khop_lao_hoa_pin.txt")
    k25 = float(re.search(r"25 °C ([\d.]+) ± [\d.]+%, 45 °C", k)[1]); z = float(re.search(r"z = ([\d.]+) ± [\d.]+;  RMSE = [\d.]+%\n   Điểm gãy", k)[1])
    import csv
    cyA = ([10, 20, 30, 52, 73] + list(range(100, 1126, 25)))[:47]
    qa = {}
    for row in csv.DictReader(open(os.path.join(G, "du_lieu_pin_polito_dung_luong.csv"), encoding="utf-8")):
        if row["toc_do"] == "1C" and 15 < float(row["Q_Ah"]) < 23:
            qa.setdefault(int(row["rpt"]), []).append(float(row["Q_Ah"]))
    n = np.array([cyA[i] for i in sorted(qa)]); q = np.array([np.median(qa[i]) for i in sorted(qa)])
    mat = 100 * (1 - q / np.median(q[:4]))

    fig, ax = plt.subplots(1, 3, figsize=(7.4, 2.75), gridspec_kw={"wspace": 0.42})
    duoi = dict(loc="upper center", bbox_to_anchor=(0.5, -0.24), handletextpad=0.3, fontsize=7.5, borderaxespad=0)
    a = ax[0]
    a.plot([0.5, 400], [0.5, 400], color="black", lw=0.6)
    for nhom, kieu, nhan in ((0, dict(marker="o", color=XANH), "dùng để khớp"), (1, dict(marker="o", color=XANH, mfc="white"), "kiểm tra độc lập"),
                             (2, dict(marker="x", color=DO), "ngoài phạm vi mô hình")):
        P = [(x, y) for _, x, y, g in FC if g == nhom]
        a.plot([p[0] for p in P], [p[1] for p in P], ls="", ms=5, mew=1.0, label=nhan, **kieu)
    for ten, x, y, g in FC:
        a.annotate(ten, (x, y), xytext=((5, -8) if ten in "2468" else (-9, 3)), textcoords="offset points", fontsize=7)
    a.set(xscale="log", yscale="log", xlim=(40, 300), ylim=(0.5, 400), xlabel="Đo (mV/cell)", ylabel="Mô hình (mV/cell)")
    a.set_xticks([50, 100, 200], ["50", "100", "200"]); a.set_xticks([], minor=True)
    a.set_yticks([1, 10, 100], ["1", "10", "100"])
    a.legend(**duoi)
    a.set_title("(a) fuel cell: sụt điện áp", fontsize=9, pad=4)
    b = ax[1]
    b.plot([30, 3e5], [30, 3e5], color="black", lw=0.6)
    b.plot([30, 3e5], [60, 6e5], color="black", lw=0.5, ls="--"); b.plot([60, 3e5], [30, 1.5e5], color="black", lw=0.5, ls="--")
    b.plot([x for x, _, e in SC if not e], [y for _, y, e in SC if not e], ls="", marker="o", color=XANH, mfc="white", ms=5, mew=1.0, label="đo")
    b.plot([x for x, _, e in SC if e], [y for _, y, e in SC if e], ls="", marker="s", color=DEN, mfc="white", ms=5, mew=1.0, label="tác giả ngoại suy")
    b.set(xscale="log", yscale="log", xlim=(50, 3e5), ylim=(30, 3e5), xlabel="Đo (giờ)", ylabel="Mô hình (giờ)")
    b.legend(**duoi)
    b.set_title("(b) siêu tụ: tuổi thọ", fontsize=9, pad=4)
    c = ax[2]
    from uavsim import Params
    from uavsim.battery import LCODegradation
    dg, N, M = LCODegradation(Params()), [0], [0.0]              # đúng mô hình dùng trong mô phỏng (có điểm gãy), 24 °C, xả hết
    while N[-1] < 1300:
        dg.chu_ky(5, 1.0, 24.0); N.append(N[-1] + 5); M.append(dg.S_loss)
    c.plot(n, mat, ls="", marker="o", color=XANH, mfc="white", ms=3.5, mew=0.8, label="đo")
    c.plot(N, M, color="black", label="mô hình")
    c.set(xlim=(0, 1300), ylim=(0, 30), xlabel="Số chu kỳ đầy", ylabel="Dung lượng đã mất (%)", xticks=range(0, 1201, 400))
    print("   mô hình ở chu kỳ 500/700/900/1000/1125:", [round(float(np.interp(x, N, M)), 1) for x in (500, 700, 900, 1000, 1125)],
          "| đo:", [round(float(mat[np.argmin(np.abs(n - x))]), 1) for x in (500, 700, 900, 1000, 1125)], "| k25, z trong file khớp:", k25, z)
    c.legend(**duoi)
    c.set_title("(c) pin: kiểm tra độc lập", fontsize=9, pad=4)
    print("   FC:", FC, "| SC:", len(SC))
    luu(fig, "hinh_5_lao_hoa_so_voi_so_do.png")


def hinh6():
    from matplotlib.patches import FancyArrowPatch, Rectangle
    fig, ax = plt.subplots(figsize=(7.0, 5.0))
    ax.set(xlim=(-1, 103), ylim=(0, 82)); ax.axis("off")

    def hop(x, y, w, h, chu, net="-", co=8):
        ax.add_patch(Rectangle((x, y), w, h, fc="white", ec="black", lw=0.7, ls=net))
        ax.text(x + w / 2, y + h / 2, chu, ha="center", va="center", fontsize=co, linespacing=1.25)

    def mt(x1, y1, x2, y2, hai=False, net="-"):
        ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="<|-|>" if hai else "-|>", mutation_scale=7, lw=0.7, color="black", ls=net, shrinkA=0, shrinkB=0))

    # (a) hệ nguồn
    ax.text(0, 80, "(a)", fontsize=9)
    hop(1, 64, 11, 9, "Bình H₂\n104 g"); hop(18, 64, 22, 9, "3 stack PEMFC\n300 W, hở catốt"); hop(46, 64, 13, 9, "DC/DC")
    hop(18, 51.5, 22, 9, "Pin LiPo 6S\n32 Ah"); hop(18, 39, 22, 9, "Siêu tụ 10S2P\n70 F, 27 V"); hop(46, 39, 13, 9, "DC/DC\nhai chiều")
    ax.plot([66, 66], [37, 75], color="black", lw=2.2, solid_capstyle="butt"); ax.text(66, 76.5, "Bus DC", ha="center", fontsize=8)
    hop(73, 64, 26, 9, "Động cơ đẩy\n(hành trình)"); hop(73, 51.5, 26, 9, "4 động cơ nâng\n(cất, hạ cánh)"); hop(73, 39, 26, 9, "Điện tử, tải trọng")
    mt(12, 68.5, 18, 68.5); mt(40, 68.5, 46, 68.5); mt(59, 68.5, 66, 68.5)
    mt(40, 56, 66, 56, hai=True); mt(40, 43.5, 46, 43.5, hai=True); mt(59, 43.5, 66, 43.5, hai=True)
    mt(66, 68.5, 73, 68.5); mt(66, 56, 73, 56); mt(66, 43.5, 73, 43.5)
    hop(40, 76.5, 19, 5, "Điều phối năng lượng", net=(0, (4, 2)))
    mt(52.5, 76.5, 52.5, 73, net=(0, (4, 2)))
    ax.text(31.5, 79, "SOC, tải, mức già", ha="right", va="center", fontsize=7.5); mt(32.5, 79, 40, 79, net=(0, (4, 2)))
    # (b) quy trình mỗi chuyến bay
    ax.text(0, 30.5, "(b)", fontsize=9)
    hop(1, 11.5, 21, 17, "Đo trước bay:\ndung lượng pin,\nđiện trở pin,\ncông suất tối đa\ncủa fuel cell", co=7.5)
    hop(28, 11.5, 21, 17, "Tính:\nmức pin gánh,\nmức pin chừa lại,\nđiện áp lúc cất cánh", co=7.5)
    hop(55, 15.5, 14, 9, "Đủ để bay?", co=7.5)
    hop(76, 20.5, 23, 9, "Bay: fuel cell chạy êm,\ntính lại mức gánh khi bay", co=7.5)
    hop(76, 6, 23, 11, "Sấy pin, dùng siêu tụ,\nrút ngắn chuyến\nhoặc thay linh kiện", co=7.5)
    mt(22, 20, 28, 20); mt(49, 20, 55, 20)
    ax.plot([69, 72, 72], [22, 22, 25], color="black", lw=0.7); mt(72, 25, 76, 25)
    ax.plot([69, 72, 72], [18, 18, 11.5], color="black", lw=0.7); mt(72, 11.5, 76, 11.5)
    ax.text(70.2, 26.3, "đủ", fontsize=7.5, ha="center"); ax.text(69.7, 9.8, "không", fontsize=7.5, ha="center")
    ax.plot([99, 100.5, 100.5, 11.5], [25, 25, 2, 2], color="black", lw=0.7); mt(11.5, 2, 11.5, 11.5)
    ax.text(50, 3.2, "sau mỗi chuyến: cập nhật mức già của fuel cell, pin và siêu tụ", ha="center", fontsize=7.5)
    luu(fig, "hinh_6_so_do.png")


if __name__ == "__main__":
    print("phông:", PHONG)
    chon = [int(x) for x in sys.argv[1:]] or [2, 3, 4, 5, 6, 1]
    for f in [dict(zip((1, 2, 3, 4, 5, 6), (hinh1, hinh2, hinh3, hinh4, hinh5, hinh6)))[i] for i in chon]:
        f()
        print("xong", f.__name__, flush=True)
