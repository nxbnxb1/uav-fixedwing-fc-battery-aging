"""Kết luận "FC êm tốt hơn bám tải" có đứng vững khi đổi tham số đặt tay, độ dài chuyến, nhiệt độ ngày không (mo_hinh §8.19).

A = bám tải; E = FC êm, pin gánh 220 W, chừa theo công thức §8.18; E* = FC êm, mức gánh tính để pin vừa chạm mức chừa khi hết hành trình.
Chi phí biên mỗi chuyến = H2 + phần FC già thêm khi chạy (thay ở 120% ngưỡng, 6.000 USD) + phần pin già thêm do sạc xả (thay ở 20%).
Phần già khi cất kho giống nhau giữa các cách nên không tính vào đây. Giả thiết biết đúng mức già.
Tham số: 1 = mức gánh × hằng số lọc; 2 = độ dài chuyến; 3 = nhiệt độ ngày.
"""
import os
import sys
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np  # noqa: E402
from bay_trong_gio import gio  # noqa: E402
from uavsim import Params, Scenario, System, build_profile, ems, run_mission  # noqa: E402
from uavsim.battery import LCODegradation  # noqa: E402
from uavsim.do_muc_gia import P_max_fc, P_pin_theo_chuyen, du_tru  # noqa: E402

P = Params()
GIO = ("RAAVEN mạnh", "BLUECAT5 mạnh")
TT = {"mới": (0.0, 0.0, 0.0), "già vừa": (0.6, 0.8, 10.0), "già": (1.0, 0.8, 15.0)}       # FC (phần ngưỡng), phần do cất, pin mất %
GIA_H2, GIA_FC, GIA_PIN = 35.47e-3, 6000.0, 579.82 * 1.1
HS = {}


def ho_so(g, gio_bay, dT):
    k = (g, gio_bay, dT)
    if k not in HS:
        HS[k] = build_profile(P, Scenario(t_cruise=gio_bay * 3600, h_cruise=100.0, dT=dT, gio=None if g == "êm" else gio(g)))
    return HS[k]


def pin_gia(r):
    a, b = LCODegradation(P), LCODegradation(P)
    T = r["T_eq_S_K"] - 273.15
    a.q_cyc = b.q_cyc = 2.0                                                # ở giữa đời
    a.chu_ky(r["Ah_throughput"] / (2 * P.bat.Q0), 1 - r["SOC_min"], T)
    return a.q_cyc - b.q_cyc


def bay(v):
    tt, g, cach, Pp, tau, gio_bay, dT = v
    x, w, s = TT[tt]
    y = System(P)
    y.fc_dV = x * P.fca.dV_EoL
    y.fc_kho, y.bat_aging.S_loss, y.bat_aging.R_inc = w * y.fc_dV, s, 3.3 * s
    Pm, ke = P_max_fc(P, y.fc_dV, y.fc_kho), ho_so("êm", gio_bay, dT)
    cho, R = True, 0.0
    if cach == "A":
        e = ems.ChiaTai(P_pin=0.0)
    else:
        if cach == "E*":
            Pp, R, cho = P_pin_theo_chuyen(P, ke, y.bat_aging.Q(), Pm)
        else:
            R, cho = du_tru(P, ke, y.bat_aging.Q(), Pm, P_pin=Pp)
        e = ems.ChiaTai(P_pin=Pp, tau=tau, hoi=True, SOC_giu=R)
    r = run_mission(y, ho_so(g, gio_bay, dT), e, record=False)[1]
    loi = [n for n, c in (("H2", r["t_h2_empty_s"] is not None), ("SOC", r["SOC_min"] < 0.30), ("V", r["V_bat_min"] / 6 < 3.0)) if c]
    usd = r["H2_g"] * GIA_H2 + r["fc_dV_uV"] / (1.2 * P.fca.dV_EoL) * GIA_FC + pin_gia(r) / 20 * GIA_PIN
    return usd, r["H2_g"], r["fc_dV_uV"], r["SOC_min"], r["V_bat_min"] / 6, loi, cho, Pp, R


def main():
    L = []

    def ra(s=""):
        print(s, flush=True); L.append(s)
    phan = sys.argv[1] if len(sys.argv) > 1 else "1"
    PP, TAU, GB, DT = (100.0, 150.0, 220.0, 300.0, 400.0), (10.0, 30.0, 60.0, 120.0, 300.0, 600.0), (0.5, 1.0, 1.5, 2.0, 2.5, 3.0), (-15.0, -10.0, 0.0, 15.0, 25.0)
    if phan == "1":
        viec = [(t, g, "A", 0.0, 0.0, 2.0, 0.0) for t in ("mới", "già") for g in GIO] + \
               [(t, g, "E", p, u, 2.0, 0.0) for t in ("mới", "già") for p in PP for u in TAU for g in GIO]
    elif phan == "2":
        viec = [(t, g, c, 220.0, 60.0, h, 0.0) for t in TT for h in GB for c in ("A", "E", "E*") for g in GIO]
    else:
        viec = [(t, g, c, 220.0, 60.0, 2.0, d) for t in TT for d in DT for c in ("A", "E", "E*") for g in GIO]
    with ProcessPoolExecutor() as ex:
        kq = dict(zip(viec, ex.map(bay, viec, chunksize=2)))

    def tom(*k):
        """Trung bình hai chuỗi gió; ghi lỗi nếu một trong hai không đạt."""
        a = [kq[(k[0], g, *k[1:])] for g in GIO]
        loi = sorted({n for q in a for n in q[5]})
        m = lambda i: float(np.mean([q[i] for q in a]))
        return m(0), m(1), m(2), min(q[3] for q in a), min(q[4] for q in a), loi, a[0][6], a[0][7], a[0][8]
    if phan == "1":
        for t in ("mới", "già"):
            b = tom(t, "A", 0.0, 0.0, 2.0, 0.0)
            ra(f"1. NGUỒN {t.upper()}, chuyến 2 h. Bám tải: {b[0]:.2f} USD/chuyến, H2 {b[1]:.0f} g, FC già {b[2]:.1f} µV{', KHÔNG ĐẠT ' + ' '.join(b[5]) if b[5] else ''}")
            ra("   FC êm, USD/chuyến (H2 g / FC già µV / SOC thấp nhất); hàng: pin gánh; cột: hằng số lọc " + ", ".join(f"{u:.0f} s" for u in TAU))
            for p in PP:
                o = []
                for u in TAU:
                    q = tom(t, "E", p, u, 2.0, 0.0)
                    o.append(f"{q[0]:.2f} ({q[1]:3.0f}/{q[2]:4.1f}/{q[3]:.2f})" + ("x" if q[5] or not q[6] else " "))
                ra(f"   {p:3.0f} W: " + " | ".join(o))
            ra()
    else:
        ds, ten = (GB, "h") if phan == "2" else (DT, "K so với 15 °C")
        for t in TT:
            ra(f"{phan}. NGUỒN {t.upper()}")
            for d in ds:
                k = (d, 0.0) if phan == "2" else (2.0, d)
                o = []
                for c in ("A", "E", "E*"):
                    q = tom(t, c, 220.0, 60.0, *k)
                    o.append(f"{c:2s} {q[0]:.2f} USD, {q[1]:3.0f} g, {q[2]:4.1f} µV, SOC {q[3]:.2f}, {q[4]:.2f} V" + (f", gánh {q[7]:.0f} W, chừa {q[8]:.2f}" if c != "A" else "")
                             + (" KHÔNG ĐẠT " + "+".join(q[5]) if q[5] else "") + ("" if q[6] else " [công thức: không cho bay]"))
                ra(f"   {d:+5.1f} {ten}: " + " | ".join(o))
            ra()
    open(os.path.join(os.path.dirname(__file__), "..", "ket_qua", f"do_chac_{phan}.txt"), "w", encoding="utf-8").write("\n".join(L).rstrip() + "\n")


if __name__ == "__main__":
    main()
