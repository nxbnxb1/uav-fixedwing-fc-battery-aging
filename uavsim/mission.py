"""Kịch bản nhiệm vụ → profile công suất tải P_load(t) (§1, §4).

Nhiệm vụ của Q25 §2.4 🟢: khởi động 0,75W/30 s → cất cánh 1,25W/10 s → hover 1,0W/10 s →
chuyển tiếp 60 s → hành trình 3 h → hạ cánh 0,6W/20 s.
Hạ cánh 0,6W trong 20 s không phải một động tác bay được (rơi với 0,4 g), nên từ v1.0 nhiệm vụ nghiên cứu dùng hạ cánh thật:
chuyển về treo 10 s rồi hạ thẳng đứng đều với lực đẩy bằng trọng lượng. Bản của Q25 chỉ còn để tái tạo bài đó (ha_canh="Q25").
"""
import math
from dataclasses import dataclass
import numpy as np
from . import aero
from .atmosphere import isa


@dataclass
class Scenario:
    """Tham số kịch bản (không phải tham số mô hình): đổi theo nhiệm vụ cần nghiên cứu."""
    t_cruise: float = 3 * 3600.0   # s, 🟢 Q25 §2.4
    z_ground: float = 0.0          # m MSL của bãi cất cánh
    h_cruise: float = 0.0          # m AGL; Q25 không nêu. Mọi kết quả từ v1.0 dùng 100 m (§1); 0 để tái tạo Q25
    gamma_climb_deg: float = 3.0   # góc leo/hạ khi h_cruise > 0 (tham số kịch bản; Q25 không có pha leo)
    V_a: float = None              # m/s, mặc định V_cruise
    dT: float = 0.0                # K, ngày nóng/lạnh (🔵 tham số kịch bản, §7)
    u20: float = 0.0               # m/s, gió ở 20 ft; 0 = không rối; h_cruise < 100 m thì tính rối ở 100 m. Nhẹ/vừa/mạnh = 15/30/45 kt (MIL-F-8785C)
    seed: int = 0
    gio: tuple = None              # (u, w) m/s lấy mẫu mỗi 2,1 m đường bay (10 Hz ở 21 m/s), đã trừ gió nền; ưu tiên hơn u20 (§7.1)
    ha_canh: str = "thuc"          # "thuc", "lai" (bỏ lần hạ đầu khi sát đất, vọt lên như lúc cất cánh rồi hạ lần hai) hoặc "Q25"
    h_ha: float = 30.0             # m, độ cao bắt đầu hạ thẳng đứng (tham số kịch bản)
    T_W_ha: float = 1.0            # lực đẩy / trọng lượng khi hạ đều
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
    moi, P_h = p.aero.tai == "QH24", aero.P_vtol(p, 1.0, rho_g)
    for name, TW, dur in (("khoi_dong", 0.75, 30), ("cat_canh", 1.25, 10), ("hover", 1.0, 10)):
        Pv = P_h * p.aero.k_cat if moi and name == "cat_canh" else aero.P_vtol(p, TW, rho_g)
        add(int(dur / dt), lambda k, Pv=Pv: Pv, lambda k: zg, name)

    # Chuyển tiếp: giảm tuyến tính từ P_hover về P hành trình (🟡 đơn giản hoá hình dạng Q25 Fig. 5b)
    P_c0 = aero.P_cruise(p, V, rho_g)[0]
    n_tr = int(p.aero.T_transition / dt)
    n_dinh = int(round(p.aero.t_tiep / dt)) if moi else 0      # vài giây đầu: động cơ nâng còn đỡ gần hết trọng lượng trong khi động cơ đẩy tăng tốc hết sức
    add(n_tr, lambda k: P_h * p.aero.k_tiep if k < n_dinh else P_h + (P_c0 - P_h) * (k + 1) / n_tr, lambda k: zg, "chuyen_tiep")

    g = math.radians(sc.gamma_climb_deg)
    if sc.h_cruise > 0:
        n_cl = int(math.ceil(sc.h_cruise / (V * math.sin(g)) / dt))
        add(n_cl, lambda k: aero.P_cruise(p, V, isa(zg + V * math.sin(g) * k * dt, sc.dT)[2], gamma=g)[0],
            lambda k: zg + min(V * math.sin(g) * k * dt, sc.h_cruise), "leo")

    zc = zg + sc.h_cruise
    rho_c = isa(zc, sc.dT)[2]
    n_c = int(sc.t_cruise / dt)
    if sc.gio is not None or sc.u20 > 0:
        # Gió nền chỉ đổi vận tốc so với đất; phần rối u, w đi qua động lực học dọc và bộ điều khiển TECS (§7.1)
        from .gio import bay_ngang, chuoi_dryden
        m = int(math.ceil(sc.t_cruise * 10)) + 10
        if sc.gio is not None:
            # rối đông cứng: chuỗi là hàm của quãng đường, nên bay chậm hơn thì gặp gió giật chậm hơn
            q = np.arange(m) * V / 21.0
            u, w = (np.interp(q, np.arange(len(x)), x) if q[-1] <= len(x) - 1 else np.resize(np.interp(np.arange(0, len(x), V / 21.0), np.arange(len(x)), x), m) for x in sc.gio)
        else:
            u, w = chuoi_dryden(max(sc.h_cruise, 100.0), sc.u20, V, m, seed=sc.seed)
        Pg = bay_ngang(p, u, w, rho_c, V)["P"]

        def pc(k):
            return Pg[min(int(k * dt), len(Pg) - 1)]
    else:
        Pc = aero.P_cruise(p, V, rho_c)[0]

        def pc(k):
            return Pc
    add(n_c, pc, lambda k: zc, "hanh_trinh")

    if sc.h_cruise > 0:
        n_ds = int(math.ceil(sc.h_cruise / (V * math.sin(g)) / dt))
        add(n_ds, lambda k: aero.P_cruise(p, V, isa(zc - V * math.sin(g) * k * dt, sc.dT)[2], gamma=-g)[0],
            lambda k: max(zc - V * math.sin(g) * k * dt, zg), "ha_do_cao")

    if sc.ha_canh == "Q25":
        Pl = aero.P_vtol(p, 0.6, rho_g)
        add(int(20 / dt), lambda k: Pl, lambda k: zg, "ha_canh")
    else:
        # chuyển về treo 10 s (🟢 [PX4] VT_B_TRANS_DUR), công suất tăng đều từ hành trình lên treo
        n_v = int(10 / dt)
        add(n_v, lambda k: P_c0 + (P_h - P_c0) * (k + 1) / n_v, lambda k: zg, "chuyen_ve")
        # hạ 1,5 m/s tới 10 m, giảm dần còn 0,7 m/s ở 5 m rồi giữ tới đất (🟢 [PX4] MPC_Z_V_AUTO_DN, MPC_LAND_ALT1/2, MPC_LAND_SPEED)
        t_ha = max(sc.h_ha - 10.0, 0.0) / 1.5 + 5.0 / (1.5 - 0.7) * math.log(1.5 / 0.7) + 5.0 / 0.7
        Pl = aero.P_vtol(p, sc.T_W_ha, rho_g)
        n_ha = int(round(t_ha / dt))
        n_d = min(int(round(p.aero.t_ha_dinh / dt)), n_ha) if moi else 0
        P_nen = Pl * (p.aero.k_ha * n_ha - p.aero.k_ha_dinh * n_d) / (n_ha - n_d) if moi and n_ha > n_d else Pl      # để trung bình cả pha đúng bằng k_ha
        ha = lambda k: Pl * p.aero.k_ha_dinh if k >= n_ha - n_d else P_nen
        add(n_ha, ha, lambda k: zg, "ha_canh")
        if sc.ha_canh == "lai":
            for TW, dur in ((1.25, 10), (1.0, 10)):
                Pv = P_h * p.aero.k_cat if moi and TW > 1 else aero.P_vtol(p, TW, rho_g)
                add(int(dur / dt), lambda k, Pv=Pv: Pv, lambda k: zg, "ha_canh")
            add(n_ha, ha, lambda k: zg, "ha_canh")

    n = len(P)
    return {"t": np.arange(n) * dt, "P_load": np.array(P), "z_msl": np.array(Z), "phase": np.array(PH),
            "dt": dt, "dT": sc.dT}
