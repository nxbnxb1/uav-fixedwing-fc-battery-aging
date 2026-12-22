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
CHU, PHU, LUOI = "#191919", "#5c5c5c", "#ececec"
XAM, CAM, XANH = "#9a9a9a", "#f47230", "#257de0"           # đối chứng, phương án phụ, phương án đề xuất
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": "#c4c4c4", "axes.labelcolor": PHU, "text.color": CHU,
                     "xtick.color": PHU, "ytick.color": PHU, "xtick.major.size": 0, "ytick.major.size": 0, "axes.spines.top": False,
                     "axes.spines.right": False, "grid.color": LUOI, "grid.linewidth": 0.8, "axes.axisbelow": True,
                     "legend.frameon": False, "axes.titlesize": 10.5, "axes.titlelocation": "left", "axes.titlepad": 8})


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
    fig.savefig(os.path.join(G, ten), dpi=220, bbox_inches="tight", pad_inches=0.15, facecolor="white")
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
    CB = [("Bám tải", XAM, ems.ChiaTai(P_pin=0.0)),
          ("FC êm, luôn chừa 35%", CAM, ems.ChiaTai(P_pin=220.0, tau=60.0, hoi=True, SOC_giu=0.35)),
          ("FC êm, tính theo chuyến", XANH, ems.ChiaTai(P_pin=Pp, tau=60.0, hoi=True, SOC_giu=R, het_suc=True, ke_hoach=kh))]
    fig = plt.figure(figsize=(8.2, 6.2))
    g = fig.add_gridspec(1, 3, left=0.08, right=0.98, bottom=0.68, top=0.94, wspace=0.14)
    b = fig.add_axes([0.08, 0.08, 0.70, 0.48])
    NHAN = ("Bám tải", "Luôn chừa 35%", "Tính theo chuyến")
    for k, (ten, mau, e) in enumerate(CB):
        o, r = run_mission(st.he("già"), h, e)
        t = o["t"] / 60
        a = fig.add_subplot(g[0, k])
        a.plot(t, dc.P.fc.eta_dc * o["P_fc"], color=mau, lw=0.9)
        a.set(ylim=(0, 700), xlim=(0, 126), xticks=(0, 60, 120), yticks=(0, 200, 400, 600))
        a.set_title(ten, fontsize=10)
        a.grid(axis="y")
        if k:
            a.set_yticklabels([])
        else:
            a.set_ylabel("Công suất fuel cell (W)")
        b.plot(t, 100 * o["soc"], color=mau, lw=2.6 if mau == XANH else 2.2, solid_capstyle="round")
        b.annotate(f"{100 * o['soc'][-1]:.0f}%  {NHAN[k]}", (t[-1], 100 * o["soc"][-1]), xytext=(10, 0), textcoords="offset points", va="center",
                   fontweight="bold" if mau == XANH else "normal")
        b.plot(t[-1], 100 * o["soc"][-1], "o", color=mau, ms=6, clip_on=False, zorder=5)
    b.axhspan(0, 30, color="#fbe9e7", zorder=0, lw=0)
    b.text(3, 15, "Vùng không an toàn: pin dưới 30%", va="center", color="#8c2f23")
    b.set(xlim=(0, 126), ylim=(0, 100), xlabel="Thời gian bay (phút)", ylabel="Mức pin còn lại (%)")
    b.grid(axis="y")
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
    CB = [("A", "Bám tải", XAM), ("E", "FC êm, gánh cố định 220 W", CAM), ("E*v", "FC êm, gánh tính theo chuyến", XANH)]
    fig, ax = plt.subplots(figsize=(8.2, 4))
    for j, (c, ten, mau) in enumerate(CB):
        x = np.arange(len(CA)) + (j - 1) * 0.27
        v = [kq[k][c] for _, k in CA]
        ax.bar(x, v, 0.24, color=mau, label=ten)
        for a, b in zip(x, v):
            ax.text(a, b + 2, f"{int(b + 0.5)}", ha="center", va="bottom", fontsize=9.5, fontweight="bold" if mau == XANH else "normal")
    ax.set_xticks(range(len(CA)), [c[0] for c in CA], color=CHU)
    ax.set(ylim=(0, 148), yticks=(0, 50, 100), ylabel="Đắt hơn mức tối ưu (%)")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=3, handlelength=1, handleheight=1, columnspacing=1.8)
    luu(fig, "hinh_2_so_voi_toi_uu.png")


def _o(a):
    from ban_do_cat_canh import V_min
    return V_min(*a)


def hinh3():
    T, M = np.arange(-2.0, 30.1, 2.0), np.arange(0.0, 30.1, 3.0)
    viec = [(m, t, c) for c in ("bay luôn", "siêu tụ") for m in M for t in T]
    with ProcessPoolExecutor() as ex:
        V = np.array(list(ex.map(_o, viec, chunksize=8))).reshape(2, len(M), len(T))
    # nhiệt độ thấp nhất còn đạt 3,0 V/cell ở mỗi mức mất dung lượng
    bien = []
    for k in range(2):
        b = []
        for v in V[k]:
            i = int(np.argmax(v >= 3.0)); assert i > 0
            b.append(T[i - 1] + (3.0 - v[i - 1]) / (v[i] - v[i - 1]) * (T[i] - T[i - 1]))
        bien.append(np.array(b))
    bay, tu = bien
    fig, ax = plt.subplots(figsize=(8.2, 4.4))
    ax.fill_betweenx(M, bay, 30, color="#d3e5fa", lw=0)
    ax.fill_betweenx(M, tu, bay, color="#fde3d3", lw=0)
    ax.fill_betweenx(M, -2, tu, color="#efefef", lw=0)
    ax.plot(bay, M, color=XANH, lw=2.6)
    ax.plot(tu, M, color=CAM, lw=2.6)
    ax.text(23.5, 10, "Bay luôn được", ha="center", va="center", fontsize=12, fontweight="bold")
    xm = float(np.interp(15, M, (bay + tu) / 2))
    ax.text(xm, 15, "Cần siêu tụ\nhoặc sấy pin", ha="center", va="center", fontsize=10.5, fontweight="bold")
    ax.text(3, 21, "Phải sấy pin", ha="center", va="center", fontsize=12, fontweight="bold")
    ax.set(xlim=(-2, 30), ylim=(0, 30), xlabel="Nhiệt độ ngoài trời lúc cất cánh (°C)", ylabel="Dung lượng pin đã mất (%)", xticks=range(0, 31, 5), yticks=range(0, 31, 10))
    print("   biên bay luôn", np.round(bay, 1), "| biên siêu tụ", np.round(tu, 1))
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
    CB = [("bám tải", "Bám tải", XAM, "#d6d6d6"), ("FC êm, dự trữ cố định 35%", "FC êm, luôn chừa 35%", CAM, "#fbcdb4"),
          ("FC êm, dự trữ theo mức già", "FC êm, chừa theo mức già", XANH, "#b3d2f6")]
    TS = [("mỗi tuần 1 chuyến", "1 chuyến/tuần"), ("mỗi ngày 1 chuyến", "1 chuyến/ngày"), ("mỗi ngày 4 chuyến", "4 chuyến/ngày")]
    fig, ax = plt.subplots(figsize=(8.2, 4.2))
    for i, (k, _) in enumerate(TS):
        for j, (c, ten, mau, nhat) in enumerate(CB):
            lo, hi = sorted((a[k][c] / 1000, b[k][c] / 1000))
            y = i + (j - 1) * 0.27
            ax.barh(y, lo, 0.23, color=mau, label=ten if i == 0 else None)
            ax.barh(y, hi - lo, 0.23, left=lo, color=nhat)
            ax.text(hi + 0.12, y, f"{so(lo)}–{so(hi)}", va="center", fontsize=9.5, fontweight="bold" if mau == XANH else "normal")
    ax.set_yticks(range(3), [t for _, t in TS], color=CHU)
    ax.set(ylim=(2.5, -0.5), xlim=(0, 13.2), xticks=range(0, 13, 3), xlabel="Chi phí mỗi năm: thay linh kiện và H₂ (nghìn USD)")
    ax.legend(loc="lower center", bbox_to_anchor=(0.46, 1.0), ncol=3, handlelength=1, handleheight=1, columnspacing=1.8)
    luu(fig, "hinh_4_chi_phi_moi_nam.png")


if __name__ == "__main__":
    for f in (hinh2, hinh3, hinh4, hinh1):
        f()
        print("xong", f.__name__, flush=True)
