"""Kịch bản nhiệm vụ → profile công suất tải P_load(t) (§1, §4).

Nhiệm vụ chuẩn 🟢 Q25 §2.4: khởi động 0,75W/30 s → cất cánh 1,25W/10 s → hover 1,0W/10 s →
chuyển tiếp 60 s → hành trình 3 h → hạ cánh 0,6W/20 s.
"""
import math
from dataclasses import dataclass
import numpy as np
from . import aero
from .atmosphere import isa, DrydenGust


@dataclass
class Scenario:
    """Tham số kịch bản (không phải tham số mô hình): đổi theo nhiệm vụ cần nghiên cứu."""
    t_cruise: float = 3 * 3600.0   # s, 🟢 Q25 §2.4
    z_ground: float = 0.0          # m MSL của bãi cất cánh
    h_cruise: float = 0.0          # m AGL; ⚪ Q25 không nêu, đề xuất quét 100–1000 m (§1)
    gamma_climb_deg: float = 3.0   # góc leo/hạ khi h_cruise > 0 (tham số kịch bản; Q25 không có pha leo)
    V_a: float = None              # m/s, mặc định V_cruise
    dT: float = 0.0                # K, ngày nóng/lạnh (🔵 tham số kịch bản, §7)
    u20: float = 0.0               # m/s, gió ở 20 ft; 0 = không rối. Nhẹ/vừa/mạnh = 15/30/45 kt (MIL-F-8785C)
    seed: int = 0
    dt: float = 1.0                # s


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
    for name, TW, dur in (("khoi_dong", 0.75, 30), ("cat_canh", 1.25, 10), ("hover", 1.0, 10)):
        Pv = aero.P_vtol(p, TW, rho_g)
        add(int(dur / dt), lambda k, Pv=Pv: Pv, lambda k: zg, name)

    # Chuyển tiếp: giảm tuyến tính từ P_hover về P hành trình (🟡 đơn giản hoá hình dạng Q25 Fig. 5b)
    P_h = aero.P_vtol(p, 1.0, rho_g)
    P_c0 = aero.P_cruise(p, V, rho_g)[0]
    n_tr = int(p.aero.T_transition / dt)
    add(n_tr, lambda k: P_h + (P_c0 - P_h) * (k + 1) / n_tr, lambda k: zg, "chuyen_tiep")

    g = math.radians(sc.gamma_climb_deg)
    if sc.h_cruise > 0:
        n_cl = int(math.ceil(sc.h_cruise / (V * math.sin(g)) / dt))
        add(n_cl, lambda k: aero.P_cruise(p, V, isa(zg + V * math.sin(g) * k * dt, sc.dT)[2], gamma=g)[0],
            lambda k: zg + min(V * math.sin(g) * k * dt, sc.h_cruise), "leo")

    zc = zg + sc.h_cruise
    rho_c = isa(zc, sc.dT)[2]
    n_c = int(sc.t_cruise / dt)
    if sc.u20 > 0:
        V_min = p.plat.V_stall * math.sqrt(1.225 / rho_c * p.plat.m_tot / p.plat.m) + 0.01
        gust = DrydenGust(max(sc.h_cruise, 10 * 0.3048 * 1.01), sc.u20, V, dt, sc.seed)
        # Gió nền (mean_wind) chỉ đổi vận tốc so với đất, không đổi P trong chế độ chuẩn tĩnh (§2)

        def pc(k):
            # 🟡 [BM] §4.4: gió giật dọc u_g đổi V_a; gió giật đứng w_g đổi α, tức đổi lực nâng. Ở chế độ
            # chuẩn tĩnh, autopilot giữ L = W nên w_g không đổi lực đẩy cần thiết và được bỏ qua.
            ug, _, _ = gust.step()
            Va = max(V + ug, V_min)   # kẹp ở vận tốc thất tốc tại độ cao này (giữ C_L ≤ C_L,max)
            return aero.P_cruise(p, Va, rho_c)[0]
    else:
        Pc = aero.P_cruise(p, V, rho_c)[0]

        def pc(k):
            return Pc
    add(n_c, pc, lambda k: zc, "hanh_trinh")

    if sc.h_cruise > 0:
        n_ds = int(math.ceil(sc.h_cruise / (V * math.sin(g)) / dt))
        add(n_ds, lambda k: aero.P_cruise(p, V, isa(zc - V * math.sin(g) * k * dt, sc.dT)[2], gamma=-g)[0],
            lambda k: max(zc - V * math.sin(g) * k * dt, zg), "ha_do_cao")

    Pl = aero.P_vtol(p, 0.6, rho_g)
    add(int(20 / dt), lambda k: Pl, lambda k: zg, "ha_canh")

    n = len(P)
    return {"t": np.arange(n) * dt, "P_load": np.array(P), "z_msl": np.array(Z), "phase": np.array(PH),
            "dt": dt, "dT": sc.dT}
