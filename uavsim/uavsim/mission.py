"""Kịch bản nhiệm vụ → profile công suất tải P_load(t) (§1, §4) + kịch bản suy giảm trong khi bay."""
import math
from dataclasses import dataclass
import numpy as np
from . import aero
from .atmosphere import isa, DrydenGust, RHO0


@dataclass
class Scenario:
    """Tham số kịch bản bay."""
    t_cruise: float = 3 * 3600.0   # s, 🟢 Q25 §2.4
    z_ground: float = 0.0          # m MSL của bãi cất cánh
    h_cruise: float = 0.0          # m AGL
    gamma_climb_deg: float = 3.0   # góc leo/hạ khi h_cruise > 0
    V_a: float = None              # m/s, mặc định V_cruise
    dT: float = 0.0                # K, ngày nóng/lạnh (§7)
    u20: float = 0.0               # m/s, gió ở 20 ft; 0 = không rối
    seed: int = 0
    dt: float = 1.0                # s
    vtol: bool = True              # True = UAV cánh bằng VTOL (Q25); False = cánh bằng thuần (không hover)
    t_climb_fixed: float = 60.0    # s, thời gian chạy đà/leo ban đầu khi vtol=False


@dataclass
class FadeScenario:
    """Kịch bản suy giảm hiệu suất nguồn ngay trong một chuyến bay (dùng cho thí nghiệm điều khiển thích nghi).

    Mặc định toàn bộ = 0.0 / 1.0 (tắt suy giảm nhân tạo, chỉ dùng lão hoá vật lý thực).
    """
    start_frac: float = 0.15       # Thời điểm bắt đầu suy giảm rõ (tỉ lệ thời gian nhiệm vụ, 0..1)
    fc_health_drop: float = 0.0    # Tỉ lệ sụt hiệu suất/điện áp thêm của FC đến cuối chuyến (ví dụ 0.12 = -12%)
    bat_r_mult_extra: float = 0.0  # Độ tăng tương đối thêm của R_bat đến cuối chuyến (ví dụ 1.0 = tăng +100%)
    sc_r_mult_extra: float = 0.0   # Độ tăng tương đối thêm của R_sc đến cuối chuyến
    sc_c_drop: float = 0.0         # Độ giảm tương đối điện dung C_sc đến cuối chuyến (ví dụ 0.15 = -15%)


def build_profile(p, sc: Scenario):
    """Trả về dict mảng: t, P_load (W, trên bus), z_msl, phase (nhãn)."""
    dt = sc.dt
    V = p.plat.V_cruise if sc.V_a is None else sc.V_a
    rho_g = isa(sc.z_ground, sc.dT)[2]
    P_av = p.aero.P_avionics + p.aero.P_payload
    P, Z, PH = [], [], []

    def add(n_steps, power_fn, z_fn, name):
        for k in range(n_steps):
            P.append(power_fn(k) + P_av)
            Z.append(z_fn(k))
            PH.append(name)

    zg = sc.z_ground
    if sc.vtol:
        for name, TW, dur in (("khoi_dong", 0.75, 30), ("cat_canh", 1.25, 10), ("hover", 1.0, 10)):
            Pv = aero.P_vtol(p, TW, rho_g)
            add(int(round(dur / dt)), lambda k, Pv=Pv: Pv, lambda k: zg, name)

        P_h = aero.P_vtol(p, 1.0, rho_g)
        P_c0 = aero.P_cruise(p, V, rho_g)[0]
        n_tr = max(int(round(p.aero.T_transition / dt)), 1)
        add(n_tr, lambda k: P_h + (P_c0 - P_h) * (k + 1) / n_tr, lambda k: zg, "chuyen_tiep")
    else:
        g_to = math.radians(max(sc.gamma_climb_deg, 5.0))
        n_to = max(int(round(sc.t_climb_fixed / dt)), 1)
        P_to = aero.P_cruise(p, min(V * 1.15, p.plat.V_max), rho_g, gamma=g_to)[0]
        add(n_to, lambda k: P_to, lambda k: zg, "cat_canh_cd")

    g = math.radians(sc.gamma_climb_deg)
    if sc.h_cruise > 0:
        vz = V * math.sin(g)
        n_cl = int(math.ceil(sc.h_cruise / vz / dt))

        def z_cl(k):
            return zg + min(vz * k * dt, sc.h_cruise)

        add(n_cl, lambda k: aero.P_cruise(p, V, isa(z_cl(k), sc.dT)[2], gamma=g)[0], z_cl, "leo")

    zc = zg + sc.h_cruise
    rho_c = isa(zc, sc.dT)[2]
    n_c = int(round(sc.t_cruise / dt))
    if sc.u20 > 0:
        V_min = p.plat.V_stall * math.sqrt(RHO0 / rho_c) + 0.01
        gust = DrydenGust(max(sc.h_cruise, 10 * 0.3048 * 1.01), sc.u20, V, dt, sc.seed)

        def pc(k):
            ug, _, _ = gust.step()
            Va = max(V + ug, V_min)
            return aero.P_cruise(p, Va, rho_c)[0]
    else:
        Pc = aero.P_cruise(p, V, rho_c)[0]

        def pc(k):
            return Pc
    add(n_c, pc, lambda k: zc, "hanh_trinh")

    if sc.h_cruise > 0:
        vz = V * math.sin(g)
        n_ds = int(math.ceil(sc.h_cruise / vz / dt))

        def z_ds(k):
            return max(zc - vz * k * dt, zg)

        add(n_ds, lambda k: aero.P_cruise(p, V, isa(z_ds(k), sc.dT)[2], gamma=-g)[0], z_ds, "ha_do_cao")

    if sc.vtol:
        Pl = aero.P_vtol(p, 0.6, rho_g)
        add(int(round(20 / dt)), lambda k: Pl, lambda k: zg, "ha_canh")
    else:
        P_ap = aero.P_cruise(p, max(V * 0.85, p.plat.V_stall * 1.15), rho_g, gamma=-g)[0]
        add(int(round(20 / dt)), lambda k: P_ap, lambda k: zg, "tiep_can")

    n = len(P)
    return {
        "t": np.arange(n) * dt,
        "P_load": np.array(P),
        "z_msl": np.array(Z),
        "phase": np.array(PH),
        "dt": dt,
        "dT": sc.dT,
    }
