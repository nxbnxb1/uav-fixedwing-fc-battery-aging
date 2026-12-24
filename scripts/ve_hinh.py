"""Vẽ các hình chính cho bài báo từ kết quả đã lưu trong ket_qua/ (riêng hình 2 mô phỏng lại). Kết quả: ket_qua/hinh_*.png.
Mỗi hình được kiểm tra trước khi lưu: chữ đè nhau, hoặc đường và điểm số liệu đè lên chữ, thì báo lỗi.

Hình 1: sơ đồ hệ nguồn và quy trình mỗi chuyến bay.
Hình 2: công suất FC và SOC theo thời gian, ba cách bay, nguồn già, gió đo thật.
Hình 3: chi phí mỗi chuyến vượt mốc tối ưu bao nhiêu % theo cách bay và mức già (nc1_chia_tai_1.txt).
Hình 4: chi phí và thời gian bay dài nhất theo tốc độ bay (nc2_toc_do_bay_1.txt, _2.txt).
Hình 5: cần đo mức già nào trước chuyến (nc3_chua_pin_2.txt, _3.txt), và phải biết điện trở pin bằng cách nào (_6_*C.txt).
Hình 6: điện trở pin lớn nhất còn hạ cánh được theo nhiệt độ (nc4_cat_ha_canh_1.txt, _4, _5), khoảng bất định 10–90% (nc4_cat_ha_canh_2_*C.txt), và mức mất dung lượng tương ứng.
Hình 7: chi phí mỗi năm theo cách thay linh kiện, và độ nhạy (nc5_thay_linh_kien_3.txt, _2.txt).
Hình 8: mô hình so với số đo: fuel cell cất kho, điện trở pin theo dòng và nhiệt độ (dien_tro_pin_wg13.csv), dung lượng pin, siêu tụ.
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
DEN, DO, XANH = "#4d4d4d", "#b0563f", "#1f4e79"           # bám tải, phương án phụ, phương án đề xuất
GIA = (("mới", "#8fb0cf", "o"), ("già vừa", "#3f73a3", "s"), ("già", "#12304f", "D"))        # ba mức già: nhạt tới đậm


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


def duong_de_chu(fig, ve):
    """Các cặp (chữ, đường) mà đường hoặc điểm số liệu chạy qua chữ trong cùng một khung."""
    de = []
    for ax in fig.axes:
        ch, lg = [t for t in ax.texts if t.get_visible() and t.get_text().strip()], ax.get_legend()
        if lg and not (lg.get_frame_on() and lg.get_frame().get_alpha() in (None, 1)):      # chú giải có nền đục thì che đường phía sau
            ch += lg.get_texts()
        for d in ax.lines:
            P = d.get_transform().transform_path(d.get_path()).vertices
            P = P[np.isfinite(P).all(1)]
            if d.get_linestyle() not in ("None", "", " ") and len(P) > 1:
                P = np.concatenate([np.linspace(a, b, 2 + int(np.hypot(*(b - a)))) for a, b in zip(P[:-1], P[1:])])
            P = P[(P[:, 0] >= ax.bbox.x0) & (P[:, 0] <= ax.bbox.x1) & (P[:, 1] >= ax.bbox.y0) & (P[:, 1] <= ax.bbox.y1)]
            r = d.get_markersize() * fig.dpi / 144 if d.get_marker() not in ("None", "", " ", None) else 0.0
            for t in ch:
                o = t.get_window_extent(ve)
                if ((P[:, 0] > o.x0 - r) & (P[:, 0] < o.x1 + r) & (P[:, 1] > o.y0 - r) & (P[:, 1] < o.y1 + r)).any():
                    de.append((t.get_text(), str(d.get_label())))
    return de


def luu(fig, ten):
    """Lưu hình; dừng nếu có hai đoạn chữ đè nhau hoặc số liệu đè lên chữ."""
    fig.canvas.draw()
    ve = fig.canvas.get_renderer()
    ch = [t for t in fig.findobj(matplotlib.text.Text) if t.get_visible() and t.get_text().strip()]
    o = [(t.get_text(), t.get_window_extent(ve)) for t in ch]
    de = [(a[0], b[0]) for i, a in enumerate(o) for b in o[i + 1:] if a[1].overlaps(b[1]) and a[0] != b[0]]
    assert not de, f"{ten}: chữ đè nhau {de}"
    de = duong_de_chu(fig, ve)
    assert not de, f"{ten}: đường hoặc điểm đè lên chữ {de}"
    fig.savefig(os.path.join(G, ten), dpi=300, bbox_inches="tight", pad_inches=0.04, facecolor="white")
    plt.close(fig)


def so(x, n=1):
    return f"{x:.{n}f}".replace(".", ",")


def hinh1():
    """Sơ đồ hệ nguồn và quy trình mỗi chuyến bay."""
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
    hop(18, 51.5, 22, 9, "Pin LiHV 6S\n32 Ah"); hop(18, 39, 22, 9, "Siêu tụ 10S\n(phương án so sánh)", net=(0, (4, 2)), co=7.5); hop(46, 39, 13, 9, "DC/DC\nhai chiều", net=(0, (4, 2)))
    ax.plot([66, 66], [37, 75], color="black", lw=2.2, solid_capstyle="butt"); ax.text(66, 76.5, "Bus DC", ha="center", fontsize=8)
    hop(73, 64, 26, 9, "Động cơ đẩy\n(hành trình)"); hop(73, 51.5, 26, 9, "4 động cơ nâng\n(cất, hạ cánh)"); hop(73, 39, 26, 9, "Điện tử, tải trọng")
    mt(12, 68.5, 18, 68.5); mt(40, 68.5, 46, 68.5); mt(59, 68.5, 66, 68.5)
    mt(40, 56, 66, 56, hai=True); mt(40, 43.5, 46, 43.5, hai=True); mt(59, 43.5, 66, 43.5, hai=True)
    mt(66, 68.5, 73, 68.5); mt(66, 56, 73, 56); mt(66, 43.5, 73, 43.5)
    hop(38, 76.2, 23, 5.4, "Điều phối năng lượng", net=(0, (4, 2)))
    mt(52.5, 76.2, 52.5, 73, net=(0, (4, 2)))
    ax.text(30.5, 79, "SOC, tải, mức già", ha="right", va="center", fontsize=7.5); mt(31.5, 79, 38, 79, net=(0, (4, 2)))
    # (b) quy trình mỗi chuyến bay
    ax.text(0, 30.5, "(b)", fontsize=9)
    hop(1, 11.5, 21, 17, "Đo trước bay:\ndung lượng pin,\nđiện trở pin,\ncông suất lớn nhất\ncủa fuel cell", co=7.5)
    hop(28, 11.5, 21, 17, "Tính cho chuyến này:\nphải chừa bao nhiêu pin,\nmức fuel cell giữ,\nđiện áp lúc cất, hạ cánh", co=7.2)
    hop(55, 15.5, 14, 9, "Đủ để bay?", co=7.5)
    hop(76, 19, 23, 12.5, "Bay: fuel cell chạy đều,\nchỉnh lại mỗi 30 phút.\nGần hết H₂: tắt fuel cell,\nbay nốt bằng pin", co=7.5)
    hop(76, 6, 23, 11, "Sấy pin, bay chậm lại,\nrút ngắn chuyến\nhoặc thay linh kiện", co=7.5)
    mt(22, 20, 28, 20); mt(49, 20, 55, 20)
    ax.plot([69, 72, 72], [22, 22, 25], color="black", lw=0.7); mt(72, 25, 76, 25)
    ax.plot([69, 72, 72], [18, 18, 11.5], color="black", lw=0.7); mt(72, 11.5, 76, 11.5)
    ax.text(70.2, 26.3, "đủ", fontsize=7.5, ha="center"); ax.text(71.2, 12.4, "không", fontsize=7.5, ha="right")
    ax.plot([99, 100.5, 100.5, 11.5], [25, 25, 2, 2], color="black", lw=0.7); mt(11.5, 2, 11.5, 11.5)
    ax.text(50, 3.2, "sau mỗi chuyến: cập nhật mức già của fuel cell và pin", ha="center", fontsize=7.5)
    luu(fig, "hinh_1_so_do.png")


def hinh2():
    from chung import TT, Params, dieu_khien, he, ho_so, run_mission
    p = Params()
    h, ke, y = ho_so(p, 3, 2.0), ho_so(p, None, 2.0), he(p, "già")
    CB = [("A", "bám tải", DEN, "-"), ("E", "pin gánh 220 W, lọc 60 s", DO, (0, (5, 1.5))), ("HS", "công suất không đổi, chỉnh lại mỗi 30 phút", XANH, "-")]
    fig, ax = plt.subplots(4, 1, figsize=(5.6, 5.8), sharex=True, gridspec_kw={"height_ratios": [1, 1, 1, 1.9], "hspace": 0.09})
    for k, (c, ten, mau, net) in enumerate(CB):
        o, r = run_mission(he(p, "già"), h, dieu_khien(c, p, ke, y)[0])
        t = o["t"] / 60
        ax[k].plot(t, p.fc.eta_dc * o["P_fc"], color=mau, lw=0.5)
        ax[k].set(ylim=(0, 700), yticks=(0, 200, 400, 600))
        ax[k].text(0.05, 0.09, f"({'abc'[k]}) {ten}", transform=ax[k].transAxes)
        ax[3].plot(t, 100 * o["soc"], color=mau, ls=net, label=ten[0].upper() + ten[1:])
        print("   ", c, {q: round(float(r[q]), 2) for q in ("H2_g", "SOC_ha", "V_bat_min", "fc_dV_uV")})
    ha = float(h["t"][np.argmax(h["phase"] == "chuyen_ve")]) / 60
    ax[1].set_ylabel("Công suất fuel cell (W)")
    ax[3].axhline(30, color="black", lw=0.7, ls=":")
    ax[3].text(9, 24, "SOC tối thiểu lúc bắt đầu hạ cánh", fontsize=8)
    ax[3].text(0.015, 0.05, "(d)", transform=ax[3].transAxes)
    ax[3].set(xlim=(0, ha + 1.5), ylim=(15, 102), yticks=range(20, 101, 20), xlabel="Thời gian bay (phút)", ylabel="SOC của pin (%)")
    ax[3].legend(loc="upper right")
    fig.align_ylabels(ax)
    luu(fig, "hinh_2_chuyen_bay_nguon_gia.png")


def hinh3():
    kq, ca = {}, None
    for l in doc("nc1_chia_tai_1.txt").split("\n"):
        if m := re.match(r"nguồn (MỚI|GIÀ VỪA|GIÀ)$", l.strip()):
            ca = m[1].lower(); kq[ca] = {}
        elif m := re.match(r"\s+(\S+)\s+.*?([\d.]+) USD \(\s*([+-]\d+)%\).*đạt (\d+)/(\d+)", l):
            kq[ca][m[1]] = (float(m[3]), m[4] == m[5] and "tắt FC sớm" not in l)
    CB = [("A", "A: bám tải"), ("A60", "A60: bám tải, lọc 60 s"), ("B", "B: pin gánh 220 W"), ("E", "E: pin gánh 220 W, lọc 60 s"),
          ("E*v", "E*v: như E, tính lại khi bay"), ("ECMS", "ECMS thích nghi"), ("HS", "HS: công suất không đổi")]
    fig, ax = plt.subplots(figsize=(5.6, 2.9))
    for j, (ten, mau, d) in enumerate(GIA):
        for i, (c, _) in enumerate(CB):
            v, dat = kq[ten][c]
            ax.plot(v, len(CB) - 1 - i + (1 - j) * 0.24, d, color=mau, mfc=mau if dat else "white", ms=4.6, mew=1.0, ls="")
        ax.plot([], [], d, color=mau, ms=4.6, label=f"Nguồn {ten}")
    if not all(d for q in kq.values() for c, (_, d) in q.items() if c in dict(CB)):
        ax.plot([], [], "o", color="black", mfc="white", ms=4.6, label="Có chuyến gần hết H₂, phải tắt fuel cell sớm")
    ax.set_yticks(range(len(CB)), [t for _, t in CB][::-1])
    ax.tick_params(axis="y", length=0)
    for i in range(len(CB) - 1):
        ax.axhline(i + 0.5, color="#d0d0d0", lw=0.4)
    ax.axvline(0, color="#7f7f7f", lw=0.6, ls=":", zorder=0)
    ax.set(xlim=(-3, 100), ylim=(-0.5, len(CB) - 0.5), xticks=range(0, 101, 20), xlabel="Chi phí mỗi chuyến vượt mốc tối ưu (%)")
    ax.legend(loc="lower right", handletextpad=0.3, frameon=True, framealpha=1, edgecolor="none", fancybox=False)
    luu(fig, "hinh_3_so_voi_toi_uu.png")


def hinh4():
    kq, ca = {}, None
    for l in doc("nc2_toc_do_bay_1.txt").split("\n"):
        if m := re.match(r"cùng 2 giờ, nguồn (MỚI|GIÀ VỪA|GIÀ), (HS|A)$", l.strip()):
            ca = (m[1].lower(), m[2]); kq[ca] = []
        elif l.strip().startswith("cùng "):
            ca = None
        elif ca and (m := re.match(r"\s+(\d+) m/s .*?:\s+([\d.]+) USD .*\| (\d)/(\d)", l)):
            kq[ca].append((int(m[1]), float(m[2]), m[3] == m[4]))
    dai = {}
    for l in doc("nc2_toc_do_bay_2.txt").split("\n"):
        if m := re.match(r"\s+(mới|già vừa|già)\s+(A|E|HS)\s+(.*)$", l):
            dai[(m[1], m[2])] = [float(x) for x in re.findall(r"([\d.]+) \(", m[3])]
    fig, ax = plt.subplots(1, 2, figsize=(6.6, 2.9), gridspec_kw={"wspace": 0.28})
    for ten, mau, d in GIA:
        for c, net, day in (("HS", "-", True), ("A", (0, (4, 2)), False)):
            V, y, dat = zip(*[q for q in kq[(ten, c)] if q[0] <= 22])
            ax[0].plot(V, y, color=mau, ls=net, lw=1.0)
            ax[0].plot(V, y, d, color=mau, mfc=mau if day else "white", ms=4, mew=0.8)
            ax[0].plot([v for v, t in zip(V, dat) if not t], [z for z, t in zip(y, dat) if not t], "x", color=DO, ms=6.5, mew=1.2, zorder=5)
            ax[1].plot((18, 19, 20, 21), dai[(ten, c)], color=mau, ls=net, lw=1.0)
            ax[1].plot((18, 19, 20, 21), dai[(ten, c)], d, color=mau, mfc=mau if day else "white", ms=4, mew=0.8)
        ax[0].plot([], [], d, color=mau, ms=4, label=f"Nguồn {ten}")
    ax[0].plot([], [], color="black", lw=1.0, label="HS (đặc)"); ax[0].plot([], [], color="black", lw=1.0, ls=(0, (4, 2)), label="Bám tải (rỗng)")
    if not all(q[2] for v in kq.values() for q in v if q[0] <= 22):
        ax[0].plot([], [], "x", color=DO, ms=6, mew=1.2, ls="", label="Có chuyến không đạt")
    ax[0].set(xlabel="Tốc độ bay (m/s)", ylabel="Chi phí chuyến 2 giờ (USD)", xlim=(16.6, 22.4), ylim=(2, 7), xticks=range(17, 23), yticks=range(2, 8))
    ax[1].set(xlabel="Tốc độ bay (m/s)", ylabel="Hành trình dài nhất (giờ)", xlim=(17.7, 21.3), ylim=(1.8, 3.8), xticks=(18, 19, 20, 21), yticks=(2.0, 2.5, 3.0, 3.5))
    ax[1].set_yticklabels(["2,0", "2,5", "3,0", "3,5"])
    ax[0].set_title("(a)", fontsize=9, pad=4); ax[1].set_title("(b)", fontsize=9, pad=4)
    fig.legend(*ax[0].get_legend_handles_labels(), loc="lower center", ncol=6, bbox_to_anchor=(0.5, -0.1), handletextpad=0.4, columnspacing=1.2, fontsize=7.5)
    luu(fig, "hinh_4_toc_do_bay.png")


def hinh5():
    CB = [("không đo, coi như mới", "Không đo, coi như còn mới"), ("chỉ đo FC", "Chỉ đo fuel cell"), ("không đo, coi như già nhất", "Không đo, coi như già nhất"),
          ("Hall, không chỉnh 0", "Đo cả hai, Hall không chỉnh 0"), ("Hall, chỉnh 0 trước bay", "Đo cả hai, Hall có chỉnh 0"), ("chỉ đo pin", "Chỉ đo pin (shunt)"),
          ("đo cả hai (shunt)", "Đo cả hai (shunt)"), ("biết đúng", "Biết đúng mức già")]
    fig, tat = plt.subplots(2, 2, figsize=(6.8, 5.2), sharey="row", gridspec_kw={"wspace": 0.12, "hspace": 0.42, "height_ratios": [8, 5.3]})
    ax = tat[0]

    def thanh(a, i, cho, dat):
        q, x = (dat / 3, (300 - cho) / 3, (cho - dat) / 3), 0.0
        for v, mau, soc in zip(q, (XANH, "#d9d9d9", "#e3c4b8"), (None, None, "/////")):
            a.barh(i, v, left=x, height=0.62, color=mau, hatch=soc, edgecolor="black", linewidth=0.5)
            x += v

    for k, (tep, gio) in enumerate((("nc3_chua_pin_2.txt", 2.0), ("nc3_chua_pin_3.txt", 2.5))):
        O = {}
        for l in doc(tep).split("\n"):
            if m := re.match(r"\s+(.+?)\s+5%\s+0%\s+\|\s+(\d+)/300 \|\s+(\d+)/(\d+) =", l):
                O[m[1].strip()] = (int(m[2]), int(m[3]))
        for i, (c, _) in enumerate(CB):
            thanh(ax[k], i, *O[c])
        ax[k].set(xlim=(0, 100), ylim=(-0.6, len(CB) - 0.4), xticks=range(0, 101, 25))
        ax[k].set_title(f"({'ab'[k]}) hành trình {so(gio)} giờ, 15 °C", fontsize=9, pad=4)
        ax[k].tick_params(axis="y", length=0)
    ax[0].set_yticks(range(len(CB)), [t for _, t in CB])
    CD = [("không đo, coi pin như mới", "Không đo điện trở pin"), ("suy từ dung lượng, 9.2% mỗi 1%", "Suy từ dung lượng"), ("đo trước chuyến, luôn chừa 35%", "Đo, luôn chừa 35%"),
          ("đo trước chuyến, chừa theo điện trở", "Đo, chừa theo điện trở"), ("như trên, tính lại sau khi cất cánh", "Thêm tính lại sau khi cất cánh")]
    for k, T in enumerate((5, -5)):
        a, O = tat[1][k], {}
        for l in doc(f"nc3_chua_pin_6_{T}C.txt").split("\n"):
            if m := re.match(r"\s+(.+?)\s+3\.15 / 3\.20 \|\s+(\d+)/300 \|\s+(\d+)/300 \|\s+(\d+)/(\d+) =", l):
                O[m[1]] = (int(m[3]), int(m[4]))
        for i, (c, _) in enumerate(CD):
            thanh(a, i, *O[c])
        a.set(xlim=(0, 100), ylim=(-0.6, len(CD) - 0.4), xticks=range(0, 101, 25), xlabel="Phần trong 300 chuyến (%)")
        a.set_title(f"({'cd'[k]}) điện trở pin, 2 giờ, {T} °C".replace("-", "−"), fontsize=9, pad=4)
        a.tick_params(axis="y", length=0)
    tat[1][0].set_yticks(range(len(CD)), [t for _, t in CD])
    from matplotlib.patches import Patch
    fig.legend(handles=[Patch(fc=XANH, ec="black", lw=0.5, label="Đạt"), Patch(fc="#d9d9d9", ec="black", lw=0.5, label="Không bay, hoặc quay xuống ngay"),
                        Patch(fc="#e3c4b8", ec="black", lw=0.5, hatch="/////", label="Bay nhưng không đạt")], loc="lower center", ncol=3, bbox_to_anchor=(0.5, -0.05), fontsize=7.5)
    luu(fig, "hinh_5_can_do_gi.png")


def hinh6():
    T = (-10, -5, 0, 5, 10, 15, 25, 35)
    doi = lambda x: {"không": 0.0}.get(x, None) if x == "không" else (100.0 if x.startswith("≥") else 45.0 if x.startswith(">") else float(x))
    RM, QD, V0, khoi = {}, {}, None, ""
    for l in doc("nc4_cat_ha_canh_1.txt").split("\n"):
        if m := re.search(r"Điện trở lớn nhất của cả pack .*≥ ([\d.]+) V/cell", l):
            V0, khoi = float(m[1]), "R"
        elif m := re.search(r"Quy ra % dung lượng mất .*≥ ([\d.]+) V/cell", l):
            V0, khoi = float(m[1]), "Q"
        elif khoi == "R" and (m := re.match(r"\s+(bay luôn|sấy tới 25 °C|sấy \+ bọc cách nhiệt|siêu tụ)\s+((?:≥ \d+|không|\d+)(?:\s+(?:≥ \d+|không|\d+)){7})$", l)):
            RM[(V0, m[1])] = [doi(x) for x in re.findall(r"≥ \d+|không|\d+", m[2])]
        elif khoi == "Q" and (m := re.match(r"\s+(bay luôn|sấy tới 25 °C|sấy \+ bọc cách nhiệt|siêu tụ)\s+([\d.]+)% mỗi 1% .*?((?:> 40|không|\d+)(?:\s+(?:> 40|không|\d+)){7})$", l)):
            QD[(V0, m[1], float(m[2]))] = [doi(x) for x in re.findall(r"> 40|không|\d+", m[3])]
    assert len(RM) == 12 and len(QD) == 48 and all(len(v) == 8 for v in (*RM.values(), *QD.values())), (len(RM), len(QD))
    m = re.search(r"bay luôn\s+h =  8 W/m²K, ΔT = 10 °C .*?:\s+(.*)$", doc("nc4_cat_ha_canh_4.txt"), re.M)
    RM[(3.0, "giữ ấm")] = [doi(x) for x in m[1].split()]
    m = re.search(r"≥ 3\.0 V/cell\n(?:.*\n)*?\s+FC già, chừa 65%\s+(.*)$", doc("nc4_cat_ha_canh_5.txt"), re.M)
    RM[(3.0, "chừa 65%")] = [doi(x) for x in m[1].split()]
    m = re.search(r"≥ 3\.0 V/cell, phải hạ lần hai\s+(.*)$", doc("nc4_cat_ha_canh_1.txt"), re.M)
    RM[(3.0, "hạ lần hai")] = [doi(x) for x in m[1].split()]
    CB = [("sấy + bọc cách nhiệt", "Sấy và bọc cách nhiệt", XANH, "-", "D"), ("giữ ấm", "Giữ ấm bằng khí thải fuel cell", "#6f9bc4", "-", "^"), ("siêu tụ", "Lắp siêu tụ 10S2P", DO, (0, (5, 1.5)), "s"), ("chừa 65%", "Chừa 65% pin thay vì 35%", "#8a7f3c", "-", "v"), ("bay luôn", "Bay luôn, chừa 35%", DEN, "-", "o"), ("hạ lần hai", "Bay luôn, phải hạ lần hai", DEN, (0, (2, 1.5)), "x")]
    fig, ax = plt.subplots(1, 2, figsize=(6.9, 3.4), gridspec_kw={"wspace": 0.3})
    a = ax[0]
    for c, ten, mau, net, d in CB:
        a.plot(T[:len(RM[(3.0, c)])], RM[(3.0, c)], color=mau, ls=net, marker=d, ms=3.8, lw=1.1, label=ten)
    a.axhline(12, color="black", lw=0.6, ls=":")
    a.text(34.5, 7.4, "pack mới (danh nghĩa)", fontsize=7.5, ha="right")
    for t in (-5, 5, 15):                                    # khoảng 10–90% của đường "bay luôn" khi các hệ số chạy trong khoảng của chúng
        v = re.search(r"bay luôn\s+: điện trở pack cho phép.*?: (\S+(?: 100)?) / (\S+(?: 100)?) / (\S+(?: 100)?) mΩ", doc(f"nc4_cat_ha_canh_2_{t}C.txt"))
        x, g, y = (doi(z) for z in v.groups())
        a.plot([t + 1.0] * 2, [x, y], color=DEN, lw=0.8)
        for z in (x, y):
            a.plot([t + 0.4, t + 1.6], [z, z], color=DEN, lw=0.8)
        a.plot(t + 1.0, g, "_", color=DEN, ms=7, mew=1.6)
    a.set(xlim=(-11, 36), ylim=(0, 92), xticks=range(-10, 36, 10), yticks=range(0, 91, 10), xlabel="Nhiệt độ ngoài trời (°C)", ylabel="Điện trở pack lớn nhất cho phép (mΩ)")
    a.legend(loc="upper left", fontsize=7.2, handletextpad=0.5, borderaxespad=0.3)
    a.set_title("(a) giữ ≥ 3,0 V/cell", fontsize=9, pad=4)
    b = ax[1]
    b.axhspan(20, 45, color="#efefef", lw=0)
    for g, ten, mau, d, cho in ((3.3, "3,3%", "#7a9fc2", "^", (-3.0, 24.5, "right")), (9.2, "9,2%\n(danh nghĩa)", XANH, "D", (12.8, 31.0, "center")), (13.0, "13%", "#c98a76", "s", (32.2, 27.0, "center")), (23.0, "23%", DO, "o", (31.6, 14.0, "center"))):
        y = QD[(3.0, "bay luôn", g)]
        n = next((i for i, z in enumerate(y) if z >= 45), len(y))
        b.plot(T[:n + 1], y[:n + 1], color=mau, lw=1.1)
        b.plot(T[:n], y[:n], ls="", marker=d, color=mau, ms=3.8)
        b.text(cho[0], cho[1], ten, color=mau, fontsize=7.5, ha=cho[2], va="center", linespacing=1.1)
    b.set(xlim=(-11, 36), ylim=(0, 41), xticks=range(-10, 36, 10), yticks=range(0, 41, 10), xlabel="Nhiệt độ ngoài trời (°C)", ylabel="Dung lượng đã mất khi chạm giới hạn (%)")
    b.text(35.0, 3.2, "nhãn đường: điện trở cell tăng\ncho mỗi 1% dung lượng mất", fontsize=7.2, ha="right", va="center", linespacing=1.15)
    b.set_title("(b) bay luôn, quy ra dung lượng", fontsize=9, pad=4)
    luu(fig, "hinh_6_ha_canh_khi_pin_gia.png")


def hinh7():
    K, ca, buoc = {}, None, ""
    for l in doc("nc5_thay_linh_kien_3.txt").split("\n"):
        if m := re.match(r"HS, (.+)$", l.strip()):
            ca, buoc = m[1], ""
        elif re.match(r"[A-Z]\S*, ", l.strip()) and "USD" not in l:
            ca = None
        elif ca and l.strip().startswith("mỗi lần dừng thay 100"):
            buoc = "100"
        elif ca and l.strip().startswith("ngưỡng thông dụng"):
            buoc = "thong_dung"
        elif ca and (m := re.match(r"(.*?)(\d+) USD/năm", l.strip())):
            k = "thong_dung" if buoc == "thong_dung" else ("lech" if "lệch" in m[1] else "cung") + buoc
            K.setdefault((ca, k), float(m[2]))
    N, ten = {}, ""
    for l in doc("nc5_thay_linh_kien_2.txt").split("\n"):
        if m := re.match(r"\s*(HS|A)?\s*(\d+) USD/năm", l):
            if m[1] != "A":
                N[ten] = float(m[2])
        elif l.strip():
            ten = l.strip()
    fig, ax = plt.subplots(1, 2, figsize=(7.0, 3.4), gridspec_kw={"wspace": 0.75, "width_ratios": [1, 1.05]})
    TS = [("1 chuyến/tuần", "1/tuần"), ("1 chuyến/ngày", "1/ngày"), ("4 chuyến/ngày", "4/ngày")]
    for j, (k, nhan, mau, soc) in enumerate((("lech100", "thay lệch nhau, tối ưu", XANH, None), ("cung100", "luôn thay cả hai một lượt", "#a9c1d9", None),
                                            ("thong_dung", "ngưỡng thông dụng: FC sụt 10% điện áp", "#e3c4b8", "////"))):
        x = np.arange(3) + (j - 1) * 0.26
        v = [K[(a, k)] / 1000 for a, _ in TS]
        ax[0].bar(x, v, 0.26, color=mau, hatch=soc, edgecolor="black", label=nhan)
        for a, b in zip(x, v):
            ax[0].text(a, b + 0.15, so(b), ha="center", va="bottom", fontsize=7)
    ax[0].set_xticks(range(3), [b for _, b in TS]); ax[0].tick_params(axis="x", length=0)
    ax[0].set(xlabel="Số chuyến bay", ylabel="Chi phí mỗi năm (nghìn USD)", ylim=(0, 13.5), yticks=range(0, 13, 2), xlim=(-0.5, 2.5))
    fig.legend(*ax[0].get_legend_handles_labels(), loc="lower center", ncol=3, bbox_to_anchor=(0.5, -0.09), fontsize=7.5, columnspacing=1.6)
    ax[0].set_title("(a)", fontsize=9, pad=4)
    goc = N["danh nghĩa"] / 1000
    DN = [("Giá H$_2$ 10–200 USD/kg", ("H2 10 USD/kg", "H2 200 USD/kg")), ("Bay ở −5 °C, không giữ ấm pin", ("ngày lạnh −5 °C",)), ("Giá FC 1.500–8.745 USD", ("FC 1500 USD", "FC 8745 USD")),
          ("FC không già khi cất kho", ("FC: không già khi cất kho (trái số đo)",)), ("FC: hệ số bi quan", ("FC: hệ số bi quan, vừa lấy ra khỏi kho",)),
          ("Bay ở 0 °C, không giữ ấm pin", ("ngày lạnh 0 °C",)), ("Bay ở 30 °C, cất ở 35 °C", ("ngày nóng 30 °C, cất 35 °C",)),
          ("Điện trở pin tăng 23% mỗi 1%", ("điện trở pin tăng rất nhanh, 23% mỗi 1% ([Wg13] cell C)",)), ("Phần FC già khi chạy nhanh hơn", ("FC: phần khi chạy già nhanh hơn",)),
          ("Mỗi lần dừng thay 0–1.000 USD", ("mỗi lần dừng thay 0 USD", "mỗi lần dừng thay 1000 USD")), ("Pin già do sạc xả gấp 2,5 lần", ("pin già do sạc xả nhanh gấp 2,5",)),
          ("Giá pin 400–1.000 USD", ("pin 400 USD", "pin 1000 USD"))]
    kh = lambda ks: [N[k] / 1000 for k in ks] + ([goc] if len(ks) == 1 else [])
    DN.sort(key=lambda d: min(kh(d[1])) - max(kh(d[1])))                                      # ảnh hưởng lớn nhất ở trên
    for i, (ten, ks) in enumerate(DN):
        v = kh(ks)
        ax[1].barh(len(DN) - 1 - i, max(v) - min(v), left=min(v), height=0.55, color="#a9c1d9", edgecolor="black")
    ax[1].axvline(goc, color="black", lw=0.8)
    ax[1].set_yticks(range(len(DN)), [t for t, _ in DN][::-1], fontsize=7.5); ax[1].tick_params(axis="y", length=0)
    ax[1].set(xlabel="Chi phí mỗi năm (nghìn USD)", xlim=(1, 8), ylim=(-0.6, len(DN) - 0.4))
    ax[1].set_title("(b)", fontsize=9, pad=4)
    print("   ", K, N)
    luu(fig, "hinh_7_thay_linh_kien.png")


def hinh8():
    import csv
    from uavsim import Params
    from uavsim.battery import LCODegradation
    fig, ax = plt.subplots(2, 2, figsize=(6.6, 5.6), gridspec_kw={"wspace": 0.3, "hspace": 0.42})
    a = ax[0, 0]                                             # fuel cell: tốc độ già khi cất theo tải
    x = np.arange(8) / 7
    for v, nhan, mau, day in (((98, 126, 198, 198, 228, 296, 459, 871), "Horizon, vừa lấy ra khỏi kho", DO, False), ((68, 48, 110, 123, 168, 193, 228, 419), "Horizon, đã chạy phục hồi", XANH, True)):
        a.plot(x, np.array(v) * 24 / 63, "o-", color=mau, mfc=mau if day else "white", ms=4, lw=0.8, label=nhan)
    a.plot(65 / 75, 73.4e3 / 745, "D", color="black", ms=5, label="Ballard, đã chạy phục hồi")
    a.axvspan(3 / 7, 5 / 7, color="#efefef", lw=0)
    a.text(4 / 7, 330, "tải trung bình", ha="center", fontsize=7.5)
    a.set(xlabel="Dòng / dòng lớn nhất", ylabel="Già khi cất kho (µV/cell/ngày)", xlim=(-0.03, 1.03), ylim=(0, 360), yticks=range(0, 351, 50))
    a.set_xticks([0, 0.25, 0.5, 0.75, 1.0], ["0", "0,25", "0,5", "0,75", "1"])
    a.legend(loc="upper left", fontsize=7, handletextpad=0.4, borderaxespad=0.2, bbox_to_anchor=(0.0, 0.9))
    a.set_title("(a) fuel cell khi cất kho", fontsize=9, pad=4)
    b = ax[0, 1]                                             # pin: điện trở theo dòng, nhiệt độ, tuổi; cell 40 Ah của [Wg13]
    from uavsim.params import R_GAS
    W = [(z["hinh"], float(z["T_C"]), float(z["I_A"] or 0) / 40, float(z["gia_tri"]), z["cell"], float(z["SOC"])) for z in csv.DictReader(open(os.path.join(G, "dien_tro_pin_wg13.csv"), encoding="utf-8"))]
    for cell, hinh, E_s, R_ct, E_ct, dac in (("A", "17", 4.1, 0.47, 70.0, True), ("C", "18", 14.9, 1.89, 59.0, False)):
        r0 = next(z[3] for z in W if z[0] == "8" and z[4] == cell and z[1] == 25 and z[5] == 50)
        for t, mau in ((0.0, XANH), (10.0, "#6f9bc4"), (25.0, DO)):
            do_ = [z for z in W if z[0] == hinh and z[1] == t and z[2] > 0]
            b.plot([z[2] for z in do_], [z[3] for z in do_], "o" if dac else "s", color=mau, mfc=mau if dac else "white", ms=3.6, mew=0.8)
            x, c_ = np.linspace(0.2, max(z[2] for z in do_), 60), 1 / (t + 273.15) - 1 / 298.15
            v = 4 * 2 * R_GAS * (t + 273.15) / 96485 * 1e3
            b.plot(x, r0 * np.exp(E_s * 1e3 / R_GAS * c_) + v / (40 * x) * np.arcsinh(40 * x * R_ct * np.exp(E_ct * 1e3 / R_GAS * c_) / v), color=mau, lw=0.9)
            b.text(*{("17", 0): (4.45, 4.05), ("17", 10): (4.45, 2.2), ("17", 25): (4.45, 1.09), ("18", 0): (2.95, 8.6), ("18", 10): (4.45, 5.5), ("18", 25): (4.45, 2.95)}[(hinh, int(t))], f"{t:.0f} °C", color=mau, fontsize=7.5, va="center")
    b.plot([], [], "o", color="black", ms=3.6, label="cell mới"); b.plot([], [], "s", color="black", mfc="white", ms=3.6, mew=0.8, label="cell đã mất 10% dung lượng"); b.plot([], [], color="black", lw=0.9, label="mô hình, n = 4")
    b.set(yscale="log", xlabel="Dòng xả (C)", ylabel="Điện trở xung (mΩ)", xlim=(0, 5.4), ylim=(0.8, 60), xticks=range(0, 6))
    b.set_yticks([1, 2, 5, 10, 20, 50], ["1", "2", "5", "10", "20", "50"]); b.minorticks_off()
    b.legend(loc="upper right", fontsize=7, handletextpad=0.4, borderaxespad=0.3)
    b.set_title("(b) điện trở pin theo dòng", fontsize=9, pad=4)
    c = ax[1, 0]                                             # pin: dung lượng, kiểm tra độc lập
    cyA = ([10, 20, 30, 52, 73] + list(range(100, 1126, 25)))[:47]
    qa = {}
    for row in csv.DictReader(open(os.path.join(G, "du_lieu_pin_polito_dung_luong.csv"), encoding="utf-8")):
        if row["toc_do"] == "1C" and 15 < float(row["Q_Ah"]) < 23:
            qa.setdefault(int(row["rpt"]), []).append(float(row["Q_Ah"]))
    n = np.array([cyA[i] for i in sorted(qa)]); q = np.array([np.median(qa[i]) for i in sorted(qa)])
    mat = 100 * (1 - q / np.median(q[:4]))
    dg, N, M = LCODegradation(Params()), [0], [0.0]
    while N[-1] < 1300:
        dg.chu_ky(5, 1.0, 24.0); N.append(N[-1] + 5); M.append(dg.S_loss)
    c.plot(n, mat, ls="", marker="o", color=XANH, mfc="white", ms=3.5, mew=0.8, label="đo, cell LiPo 22 Ah")
    c.plot(N, M, color="black", label="mô hình (không khớp theo bộ này)")
    c.set(xlim=(0, 1300), ylim=(0, 40), xlabel="Số chu kỳ đầy", ylabel="Dung lượng đã mất (%)", xticks=range(0, 1201, 300))
    c.legend(loc="upper left", fontsize=7.5)
    c.set_title("(c) dung lượng pin", fontsize=9, pad=4)
    e = ax[1, 1]                                             # siêu tụ
    SC = [(float(m[3]), float(m[4]), "ngoại suy" in m[0]) for m in re.finditer(r"(  (\d\.\d) V, (?:\d+) °C: đo\s+(\d+) h[^|]*)\| \[Kv15\]\s+(\d+) h", doc("kiem_lao_hoa_fc_sieu_tu.txt"))]
    assert len(SC) == 9, len(SC)
    e.plot([30, 3e5], [30, 3e5], color="black", lw=0.6)
    e.plot([30, 3e5], [60, 6e5], color="black", lw=0.5, ls="--"); e.plot([60, 3e5], [30, 1.5e5], color="black", lw=0.5, ls="--")
    e.plot([x_ for x_, _, g in SC if not g], [y for _, y, g in SC if not g], ls="", marker="o", color=XANH, ms=4.5, label="đo tới hết tuổi thọ")
    e.plot([x_ for x_, _, g in SC if g], [y for _, y, g in SC if g], ls="", marker="s", color=DEN, mfc="white", ms=4.5, mew=1.0, label="tác giả ngoại suy")
    e.set(xscale="log", yscale="log", xlim=(50, 3e5), ylim=(30, 3e5), xlabel="Tuổi thọ đo (giờ)", ylabel="Tuổi thọ mô hình (giờ)")
    e.legend(loc="upper left", fontsize=7.5)
    e.set_title("(d) siêu tụ BCAP0350", fontsize=9, pad=4)
    luu(fig, "hinh_8_mo_hinh_so_voi_so_do.png")


if __name__ == "__main__":
    print("phông:", PHONG)
    chon = [int(x) for x in sys.argv[1:]] or [1, 3, 4, 5, 6, 7, 8, 2]
    HINH = dict(zip(range(1, 9), (hinh1, hinh2, hinh3, hinh4, hinh5, hinh6, hinh7, hinh8)))
    loi = []
    for i in chon:
        try:
            HINH[i](); print("xong hình", i, flush=True)
        except Exception as ex:
            loi.append(i); print("LỖI hình", i, repr(ex)[:400], flush=True)
    assert not loi, f"hình lỗi: {loi}"
