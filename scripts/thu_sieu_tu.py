"""Thử siêu tụ BCAP0350 (10S) ở nhiều cách dùng, không cố định trước cách nào (mo_hinh §8.17).

1. Lọc dao động do gió khi hành trình.  2. Cất cánh khi trời lạnh, pin già.  3. Thay một phần pin.  4. Khối lượng và hiệu suất DC/DC.
Mọi cấu hình đều tính khối lượng: siêu tụ thêm vào, pin bớt đi.
"""
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.dirname(__file__))
from uavsim import Params, Scenario, System, build_profile, ems, run_mission  # noqa: E402
from uavsim.supercap import rate_SoA  # noqa: E402
from bay_trong_gio import gio  # noqa: E402

L = []


def ra(s=""):
    print(s, flush=True); L.append(s)


def he(n_p=0, k=1.0, C_lim=4.0, tau=0.0, m_dcdc=0.0, eta=0.90):
    """n_p nhánh siêu tụ (0 = không); pin còn k lần cỡ gốc (32 Ah, 3,42 kg)."""
    p = Params()
    p = p.with_(**{"bat.Q0": 32.0 * k, "bat.R0": 0.015 / k, "batt.m": 3.42 * k, "batt.A": 0.0955 * k ** (2 / 3)})
    mx = -3.42 * (1 - k)
    if n_p:
        p = replace(p, sc=replace(p.sc, on=True, n_p=n_p, C_lim=C_lim, tau_loc=tau, m_dcdc=m_dcdc, eta_dcdc=eta))
        mx += p.sc.mass
    return replace(p, plat=replace(p.plat, m_extra=mx))


def chay(a):
    p, s, fc, soa, kw_sc, e, g = a
    y = System(p)
    y.fc_dV, y.bat_aging.S_loss, y.bat_aging.R_inc, y.sc_SoA = fc * p.fca.dV_EoL, s, 3.3 * s, soa
    return run_mission(y, build_profile(p, Scenario(gio=gio(g), **kw_sc)), e, record=False)[1]


def dat(r, V=3.0):
    return "ĐẠT" if r["t_h2_empty_s"] is None and r["SOC_min"] >= 0.30 and r["V_bat_min"] / 6 >= V and not r["t_bat_infeasible_s"] else \
        "KHÔNG: " + ", ".join(x for x, c in (("H2", r["t_h2_empty_s"] is not None), ("SOC", r["SOC_min"] < 0.30), ("điện áp", r["V_bat_min"] / 6 < V), ("pin quá tải", r["t_bat_infeasible_s"] > 0)) if c)


def main():
    C = ems.ChiaTai
    with ProcessPoolExecutor() as ex:
        ra("1. LỌC DAO ĐỘNG DO GIÓ (2 h, pin gánh 220 W, FC êm; pin mất 10%)")
        cf = [("không siêu tụ", he()), ("1P, lọc 20 s", he(1, tau=20.0)), ("2P, lọc 20 s", he(2, tau=20.0)), ("2P, lọc 60 s", he(2, tau=60.0))]
        G = ["RAAVEN mạnh", "BLUECAT5 mạnh", "Dryden mạnh"]
        v = [(p, 10.0, 0.5, 0.0, dict(t_cruise=7200, h_cruise=100.0), C(P_pin=220.0, tau=60.0, hoi=True, SOC_giu=0.35), g) for g in G for _, p in cf]
        for (g, t), r in zip([(g, t) for g in G for t, _ in cf], ex.map(chay, v)):
            ra(f"  {g:14s} {t:14s} H2 {r['H2_g']:5.1f} g | pin quay vòng {r['Ah_throughput']:5.1f} Ah | pin nóng nhất {r['T_bat_max_K'] - 273.15:4.1f} °C | {r['V_bat_min'] / 6:.2f} V/cell | "
               f"siêu tụ {r.get('sc_E_Wh', 0):5.1f} Wh, già thêm {1e6 * r.get('sc_dSoA', 0):5.1f}e-6 | {dat(r)}")
        ra("\n2. CẤT CÁNH THEO NHIỆT ĐỘ NGÀY: điện áp pin thấp nhất (V/cell); * = siêu tụ cạn")
        T = (-20.0, -10.0, 0.0, 15.0)
        cf = [("không siêu tụ", he()), ("1P, 4C", he(1)), ("2P, 4C", he(2)), ("2P, 3,5C", he(2, C_lim=3.5)), ("3P, 3,5C", he(3, C_lim=3.5))]
        cf.append(("không siêu tụ, sấy pin lên 25 °C", "say"))
        for s in (0.0, 15.0, 25.0):
            for t, p in cf:
                R = list(ex.map(chay, [(p if p != "say" else he().with_(**{"batt.dT0": max(0.0, 10.0 - x)}), s, 0.0, 0.0, dict(t_cruise=300, dT=x), C(), "êm") for x in T]))
                ra(f"  pin mất {s:2.0f}% | {t:33s} " + "  ".join(f"{15 + x:4.0f} °C: {r['V_bat_min'] / 6:4.2f}{'*' if r.get('t_sc_short_s') else ' '}{'(quá tải)' if r['t_bat_infeasible_s'] else ''}" for x, r in zip(T, R)))
        ra("\n3. THAY MỘT PHẦN PIN BẰNG SIÊU TỤ (chuyến 2 h, RAAVEN mạnh; FC êm; pin gánh tối đa mà SOC ≥ 0,31)")
        for s, fc in ((0.0, 0.0), (15.0, 1.0)):
            ra(f"  Pin mất {s:.0f}%, FC {fc * 100:.0f}% ngưỡng")
            cf = [(k, n) for k in (1.0, 0.75, 0.5, 0.375) for n in (0, 2, 3)]
            for (k, n), (Pp, r) in zip(cf, ex.map(toi_uu, [(he(n, k), s, fc) for k, n in cf])):
                p = he(n, k)
                ra(f"    pin {32 * k:4.0f} Ah, siêu tụ {n}P, máy bay {p.plat.m_tot:5.2f} kg: pin gánh {Pp:3.0f} W | H2 {r['H2_g']:5.1f} g | {r['V_bat_min'] / 6:.2f} V/cell{'*' if r.get('t_sc_short_s') else ' '} | FC già thêm {r['fc_dV_uV']:4.1f} µV | {dat(r)}")
        ra("\n4. KHỐI LƯỢNG VÀ HIỆU SUẤT DC/DC (2P, 4C, pin 32 Ah mất 20%, chuyến 2 h, bay êm, pin gánh 170 W)")
        cf = [(m, e) for m in (0.0, 0.35, 0.7, 1.4) for e in (0.85, 0.90, 0.95)]
        r0 = chay((he(), 20.0, 0.5, 0.0, dict(t_cruise=7200), C(P_pin=170.0), "êm"))
        ra(f"  không siêu tụ                  : {r0['V_bat_min'] / 6:.2f} V/cell | H2 {r0['H2_g']:5.1f} g")
        for (m, e), r in zip(cf, ex.map(chay, [(he(2, m_dcdc=m, eta=e), 20.0, 0.5, 0.0, dict(t_cruise=7200), C(P_pin=170.0), "êm") for m, e in cf])):
            ra(f"  DC/DC {m:4.2f} kg, hiệu suất {e:.2f}: {r['V_bat_min'] / 6:.2f} V/cell{'*' if r.get('t_sc_short_s') else ' '} | H2 {r['H2_g']:5.1f} g")
    open(os.path.join(os.path.dirname(__file__), "..", "ket_qua", "thu_sieu_tu.txt"), "w", encoding="utf-8").write("\n".join(L) + "\n")


def toi_uu(a):
    p, s, fc = a
    f = lambda P: chay((p, s, fc, 0.0, dict(t_cruise=7200, h_cruise=100.0), ems.ChiaTai(P_pin=P, tau=60.0, hoi=True, SOC_giu=0.35), "RAAVEN mạnh"))
    P = ems.tim_P_pin(f, P_max=300.0, SOC_dich=0.31, n=5)
    return P, f(P)


if __name__ == "__main__":
    main()
