"""NC6. Hỏng một trong ba stack giữa chuyến thì còn về được không? Khả năng này mất dần khi nguồn già.

Chuyến khảo sát đi rồi về: hỏng ở phút t của hành trình thì quay về ngay, mất min(t, T − t). Từ lúc hỏng, hai stack còn lại chạy hết sức, pin gánh phần thiếu.
"Về được" = tới lúc hạ cánh pin còn đủ để hạ: SOC ≥ 0,10 và điện áp ≥ 3,0 V/cell khi hạ (ngưỡng khẩn cấp, 🔵 tự đặt), còn H2. Gió đo thật (3 chuyến).
Kết quả: ket_qua/nc6_su_co.txt
"""
import numpy as np
from chung import TT, Ghi, Params, chay_song_song, dieu_khien, he, ho_so, run_mission

GIO, T = (3, 11, 17), 2.0


class KhanCap:
    """Bay theo chiến lược thường tới lúc hỏng, sau đó các stack còn lại chạy hết sức."""

    def __init__(self, e, t_hong):
        self.e, self.t_hong = e, t_hong

    def reset(self):
        self.e.reset(); self.t = 0.0

    def __call__(self, P_load, soc, P_prev, dt, P_rated, eta, pha=None, P_max=None):
        self.t += dt
        a = self.e(P_load, soc, P_prev, dt, P_rated, eta, pha=pha, P_max=P_max)
        return a if self.t < self.t_hong else min(P_load / eta, P_prev + P_rated * dt / 30)


def mot(v):
    tt, cach, V, t, g = v
    p = Params()
    y, ke = he(p, tt), ho_so(p, None, T, V=V)
    ve = min(t, T - t)
    h = dict(ho_so(p, g, round(t + ve, 3), V=V))
    t0 = h["t"][np.argmax(h["phase"] == "hanh_trinh")] + t * 3600
    h["su_co"] = (t0, 2)
    e, _ = dieu_khien(cach, p, ke, y)
    r = run_mission(y, h, KhanCap(e, t0), record=False)[1]
    return r["SOC_ha"], r["V_ha_min"] / 6, r["SOC_ha"] >= 0.10 and r["V_ha_min"] / 6 >= 3.0 and r["t_h2_empty_s"] is None


def main():
    ra = Ghi("nc6_su_co")
    ra("Mỗi ô: SOC lúc bắt đầu hạ cánh / điện áp thấp nhất khi hạ (V/cell), xấu nhất trong 3 chuyến gió; x = không về được. Cột: phút hành trình lúc hỏng một stack (chuyến 2 giờ).")
    M = (0.5, 0.75, 1.0, 1.25, 1.5, 1.75)
    viec = [(tt, c, V, t, g) for tt in TT for c, V in (("A", None), ("HS", None), ("HS", 19.0)) for t in M for g in GIO]
    kq = dict(zip(viec, chay_song_song(mot, viec, 3)))
    ra("                              " + "   ".join(f"{60 * t:4.0f}′     " for t in M))
    for tt in TT:
        for c, V in (("A", None), ("HS", None), ("HS", 19.0)):
            o = []
            for t in M:
                q = [kq[(tt, c, V, t, g)] for g in GIO]
                o.append(f"{min(x[0] for x in q):5.2f}/{min(x[1] for x in q):.2f}{' ' if all(x[2] for x in q) else 'x'}")
            ra(f"  {tt:8s} {c:3s} {f'{V:.0f} m/s' if V else '21 m/s'}      " + "  ".join(o))
    ra.luu()


if __name__ == "__main__":
    main()
