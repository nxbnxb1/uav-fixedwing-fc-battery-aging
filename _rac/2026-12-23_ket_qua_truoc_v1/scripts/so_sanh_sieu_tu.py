"""So chuyến bay có và không có siêu tụ BCAP0350, khi hệ còn mới và khi đã lão hoá (mo_hinh §8.11).

Mỗi cấu hình chạy hai lần: "nặng thêm" (cộng khối lượng cell vào 22 kg) và "giữ 22 kg" (bớt tải khác để bù).
Khối lượng DC/DC và hiệu suất DC/DC chưa có nguồn: phần B quét cả hai.
Chạy: python scripts/so_sanh_sieu_tu.py [A|B|C]  (bỏ trống = tất cả) → ket_qua/so_sanh_sieu_tu.txt
"""
import os
import sys
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from uavsim import Params, Scenario, System, build_profile, ems, run_mission, with_supercap  # noqa: E402
from uavsim.supercap import rate_SoA  # noqa: E402

OUT = os.path.join(os.path.dirname(__file__), "..", "ket_qua", "so_sanh_sieu_tu.txt")
P = Params()
# (tên, FC phần EoL, pin mất Q %, pin tăng R %, SoA siêu tụ)
STATES = [("mới", 0.0, 0.0, 0.0, 0.0),
          ("pin −20% Q, R ×2", 0.0, 20.0, 100.0, 0.0),
          ("siêu tụ hết tuổi thọ (SoA 1)", 0.0, 0.0, 0.0, 1.0),
          ("cả ba già", 1.0, 20.0, 100.0, 1.0)]
CONFIG = [(0, 0.0), (1, 4.0), (2, 4.0), (2, 3.0), (3, 3.0)]     # (n_p, giới hạn C)


def bay(a):
    ten, st, n_p, C_lim, nang, kw, dT = a
    p = with_supercap(P, n_p, add_mass=nang, C_lim=C_lim, **kw) if n_p else P
    s = System(p)
    s.fc_dV = st[1] * p.fca.dV_EoL
    s.bat_aging.S_loss, s.bat_aging.R_inc, s.sc_SoA = st[2], st[3], st[4]
    _, r = run_mission(s, build_profile(p, Scenario(t_cruise=7200, dT=dT)), ems.LoadFollowing())
    h2 = "—" if r["t_h2_empty_s"] is None else f"{r['t_h2_empty_s'] / 60:.0f}"
    d = (f"{ten:46s} đỉnh pin {r['I_bat_peak_C'] * p.bat.Q0 * (1 - st[2] / 100) / p.bat.Q0:4.2f}C  "
         f"V/cell min {r['V_bat_min'] / 6:4.2f}  SOC_min {r['SOC_min']:.3f}  H2 {r['H2_g']:5.1f} g  hết H2 {h2:>4s}")
    if n_p:
        d += (f"  | siêu tụ: cấp {r['sc_E_Wh']:4.2f} Wh, V min {r['V_sc_min'] / 10:4.2f} V/cell, "
              f"max {r['I_sc_cell_max']:3.0f} A, hụt {r['t_sc_short_s']:2.0f} s, ΔSoA {r['sc_dSoA'] * 1e6:5.1f}e-6")
    return d


def main():
    phan = sys.argv[1] if len(sys.argv) > 1 else "ABC"
    viec, L = [], []
    if "A" in phan:
        for st in STATES:
            for n_p, c in CONFIG:
                for nang in ((True, False) if n_p else (False,)):
                    t = "không siêu tụ" if not n_p else f"10S{n_p}P, giữ pin {c:.0f}C, " + ("nặng thêm" if nang else "giữ 22 kg")
                    viec.append(("A. " + st[0] + ", 2 h, ngày chuẩn", (t, st, n_p, c, nang, {}, 0.0)))
    if "B" in phan:
        for eta in (0.85, 0.90, 0.97):
            for md in (0.0, 0.5, 1.0):
                viec.append(("B. Độ nhạy DC/DC (giả thiết): pin −20% Q, R ×2, 10S2P giữ pin 3C, nặng thêm",
                             (f"hiệu suất {eta:.2f}, DC/DC nặng {md:.1f} kg", STATES[1], 2, 3.0, True,
                              {"eta_dcdc": eta, "m_dcdc": md}, 0.0)))
    with ProcessPoolExecutor() as ex:
        kq = list(ex.map(bay, [v for _, v in viec]))
    truoc = None
    for (nhom, _), d in zip(viec, kq):
        if nhom != truoc:
            L += ["", nhom]
            truoc = nhom
        L.append("  " + d)
    if "C" in phan:
        L += ["", "C. Tuổi thọ siêu tụ khi nằm đất (năm), theo điện áp cất và nhiệt độ, V0 = 89 mV / 200 mV"]
        import dataclasses
        s2 = dataclasses.replace(P.sc, V0=0.2)
        for V in (2.70, 2.52, 2.30, 1.26):
            L.append(f"  cất ở {V:.2f} V/cell: " + "   ".join(
                f"{T} °C: {1 / rate_SoA(P.sc, V, T) / 8766:6.1f} / {1 / rate_SoA(s2, V, T) / 8766:6.1f}" for T in (25, 40, 55)))
    txt = "So sánh có và không có siêu tụ BCAP0350 (EMS bám tải). C tính theo 32 Ah.\n" + "\n".join(L) + "\n"
    print(txt)
    if phan == "ABC":
        open(OUT, "w", encoding="utf-8").write(txt)


if __name__ == "__main__":
    main()
