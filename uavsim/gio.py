"""§7.1. Máy bay bay ngang trong gió giật dọc và gió đứng, với bộ điều khiển năng lượng TECS của PX4.

Vì sao cần: muốn giữ độ cao trong luồng khí đi xuống w thì phải leo so với không khí, tốn thêm W·|w|/η (khoảng 360 W cho 1 m/s).
Vật lý: chất điểm dọc; góc chúc ngóc bám lệnh trễ bậc nhất; lực nâng đổi theo góc tấn (C_Lα = 2πAR/(AR + 2), 🟡 cánh hữu hạn).
Điều khiển: [PX4] v1.15.4, src/lib/tecs/TECS.cpp, tham số mặc định FW_T_* (🟢). Cả hai UAV đo gió ở §7.1 đều bay bằng Pixhawk.
"""
import math
from dataclasses import dataclass
import numpy as np
from .params import G0
from .aero import CD0_from_cruise, K_induced
from .atmosphere import DrydenGust


@dataclass(frozen=True)
class TECS:
    """Mặc định của PX4 v1.15.4. he_so nhân hai hệ số ga (damping, integ): 🔵 1–10, 10 = giữ độ cao và tốc độ chặt."""
    alt_tc: float = 5.0
    tas_tc: float = 5.0
    thr_damp: float = 0.05
    thr_integ: float = 0.02
    ptch_damp: float = 0.1
    i_pit: float = 0.1
    seb_ff: float = 1.0
    ste_tc: float = 0.4
    vert_acc: float = 7.0
    clmb_max: float = 5.0
    sink_max: float = 5.0
    p_tc: float = 0.4            # FW_P_TC
    thr_trim: float = 0.6
    spd_std: float = 0.07
    spd_dev_std: float = 0.2
    spd_prc_std: float = 0.2
    he_so: float = 1.0


def chuoi_dryden(h_agl, u20, V, n, dt=0.1, seed=0):
    """(u, w) m/s theo MIL-F-8785C tầng thấp, n mẫu."""
    g = DrydenGust(h_agl, u20, V, dt, seed)
    a = np.array([g.step() for _ in range(n)])
    return a[:, 0], a[:, 2]


_TV = {}


def thu_vien(ten=None):
    """Các chuyến gió đo thật (scripts/rut_du_lieu_gio.py): {tên chuyến: [(u, v, w) mỗi đoạn liên tục, m/s, mẫu mỗi 2,1 m đường bay]}.

    u: dọc theo hướng gió trung bình (dương = gió mạnh lên), v: ngang, w: đứng (dương = đi lên). ten: "RAAVEN" hoặc "BLUECAT5" để lọc.
    """
    import os
    if not _TV:
        goc = os.path.join(os.path.dirname(__file__), "..", "ket_qua")
        for f in ("gio_thu_vien_RAAVEN.npz", "gio_thu_vien_BLUECAT5.npz"):
            d = np.load(os.path.join(goc, f))
            for k in d.files:
                chuyen, doan = k.rsplit("|", 1)
                _TV.setdefault(chuyen, []).append((int(doan), d[k].astype(float) / 100.0))
        for k in _TV:
            _TV[k] = [x for _, x in sorted(_TV[k], key=lambda q: q[0])]
    return {k: v for k, v in _TV.items() if ten is None or k.startswith(ten)}


def ghep_gio(doan, n, rng, psi=0.0, chang=6000, noi=50):
    """Chuỗi (u dọc đường bay, dương = ngược gió, w) dài n mẫu, ghép ngẫu nhiên các đoạn của MỘT chuyến đo.

    doan: list (3, k); bắt đầu ở điểm ngẫu nhiên; chỗ nối trộn dần trong `noi` mẫu (5 s) nên không có bước nhảy giả.
    psi: góc (rad) giữa hướng bay và hướng ngược gió ở chặng đầu; cứ `chang` mẫu (10 phút) quay đầu 180° như bay khảo sát qua lại.
    """
    ra, dai = np.zeros((3, 0)), 0
    while dai < n + noi:
        x = doan[int(rng.integers(len(doan)))]
        a = int(rng.integers(max(x.shape[1] - 600, 1)))
        x = x[:, a:]
        if ra.shape[1] >= noi and x.shape[1] > 2 * noi:
            r = np.linspace(0, 1, noi)
            ra[:, -noi:] = ra[:, -noi:] * np.sqrt(1 - r) + x[:, :noi] * np.sqrt(r)
            x = x[:, noi:]
        elif ra.shape[1]:
            continue
        ra = np.concatenate([ra, x], axis=1)
        dai = ra.shape[1]
    u, v, w = ra[:, :n]
    dau = np.where((np.arange(n) // chang) % 2 == 0, 1.0, -1.0)
    return dau * (u * math.cos(psi) + v * math.sin(psi)), w


def gio_ngau_nhien(seed, n, ten=None):
    """Một chuyến gió đo thật lấy ngẫu nhiên: chuyến đo, đoạn, điểm bắt đầu, hướng bay. Trả ((u, w), tên chuyến đo)."""
    rng = np.random.default_rng(seed)
    tv = thu_vien(ten)
    k = sorted(tv)[int(rng.integers(len(tv)))]
    return ghep_gio(tv[k], n, rng, psi=rng.uniform(0, 2 * math.pi)), k


def bay_ngang(p, u, w, rho, V=None, dt_gio=0.1, dt=0.05, k=TECS()):
    """Bay ngang trong gió u (gió ngược thêm vào vận tốc không khí, m/s) và w (đi lên dương, m/s), lấy mẫu mỗi dt_gio.

    Trả về dict: P (W điện cho pusher, trung bình từng giây), h (lệch độ cao, m), Va, cùng lấy mẫu 1 s.
    """
    pl, a = p.plat, p.aero
    V0 = pl.V_cruise if V is None else V
    m, W, S = pl.m_tot, pl.W_tot, pl.S
    CD0, K = CD0_from_cruise(p), K_induced(p)
    CLa = 2 * math.pi * pl.AR / (pl.AR + 2)
    q0 = 0.5 * rho * V0 * V0 * S
    CL0 = W / q0
    PT0 = q0 * (CD0 + K * CL0 ** 2) * V0                    # công suất đẩy cơ học khi bay bằng, W
    smax, smin = k.clmb_max * G0, PT0 / m                   # suất năng lượng riêng ở ga 100% và ga 0 (m²/s³); ga 0 = không đẩy
    rng = smax + smin
    len_ga, xuong_ga = (1 - k.thr_trim) / smax, k.thr_trim / smin
    # bộ lọc tốc độ TECSAirspeedFilter
    ni, nr = 1 / k.spd_std, 1 / k.spd_dev_std
    nr2 = nr * nr * k.spd_prc_std
    den, com = ni + nr2, math.sqrt(k.spd_prc_std * (2 * ni + nr2))
    K00, K01, K10, K11 = ni * com / den, nr2 / den, ni * ni * k.spd_prc_std / den, nr2 * com / den

    u, w = np.asarray(u, float), np.asarray(w, float)
    r = int(round(dt_gio / dt))
    n1 = int(round(1.0 / dt))
    N = len(u) * r // n1
    P, H, VA = np.zeros(N), np.zeros(N), np.zeros(N)
    vg, h, hd, th, thsp, ip, it, ste_f, thr = V0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, k.thr_trim
    vf, vfd, ax = V0, 0.0, 0.0
    U, Wd = u.tolist(), w.tolist()
    i = 0
    for s in range(N):
        E = 0.0
        for _ in range(n1):
            ug, wg = U[i // r], Wd[i // r]
            i += 1
            vh, vz = vg + ug, hd - wg
            Va = math.sqrt(vh * vh + vz * vz)
            # --- TECS ---
            e0, e1 = Va - (vf + dt * vfd), ax - vfd
            vf, vfd = vf + dt * vfd + dt * (K00 * e0 + K01 * e1), vfd + dt * (K10 * e0 + K11 * e1)
            vsp = min(max((V0 - vf) / k.tas_tc, -0.5 * smin / vf), 0.5 * smax / vf)
            hsp = min(max(-h / k.alt_tc, -k.sink_max), k.clmb_max)
            spe_s, spe_e, ske_s, ske_e = hsp * G0, hd * G0, vf * vsp, vf * vfd
            seb_s, seb_e = spe_s - ske_s, spe_e - ske_e
            c = vf * G0
            ip += (seb_s - seb_e) * k.i_pit / c * dt
            t = ((seb_s - seb_e) * k.ptch_damp + k.seb_ff * seb_s) / c + ip
            dm = dt * k.vert_acc / vf
            thsp = min(max(t, thsp - dm, -0.5), thsp + dm, 0.5)
            ste_f += (spe_e + ske_e - ste_f) * dt / (k.ste_tc + dt)
            sp = min(max(spe_s + ske_s, -smin), smax)
            err = sp - ste_f
            if not (thr >= 1 and err > 0 or thr <= 0 and err < 0):
                it += err * k.thr_integ * k.he_so / rng * dt
            thr = k.thr_trim + (sp * len_ga if sp >= 0 else sp * xuong_ga) + err * k.thr_damp * k.he_so / rng + it
            thr = min(max(thr, 0.0), 1.0)
            # --- vật lý ---
            d = thr - k.thr_trim
            PT = max(PT0 + m * (d / len_ga if d >= 0 else d / xuong_ga), 0.0)
            T = PT / Va
            th += (thsp - th) * dt / k.p_tc
            ga = math.atan2(vz, vh)
            CL = min(max(CL0 + CLa * (th - ga), -pl.CL_max), pl.CL_max)
            q = 0.5 * rho * Va * Va * S
            Lf, D = q * CL, q * (CD0 + K * CL * CL)
            sg, cg = math.sin(ga), math.cos(ga)
            ax = (T * math.cos(th) - D * cg - Lf * sg) / m
            az = (T * math.sin(th) + Lf * cg - D * sg - W) / m
            vg += ax * dt
            hd += az * dt
            h += hd * dt
            E += PT
        P[s], H[s], VA[s] = E / n1 / a.eta_cr, h, Va
    return {"P": P, "h": H, "Va": VA}
