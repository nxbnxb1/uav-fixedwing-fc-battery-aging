""""FC êm" còn cách cách chia tải tốt nhất bao xa: so với quy hoạch động (DP) biết trước toàn bộ tải (mo_hinh §8.23).

DP: trạng thái (SOC, công suất FC bước trước), bước 10 s, FC giữ đều trong mỗi bước, pin gánh phần còn lại từng giây.
Chi phí tối thiểu hoá = H2 + phần FC già thêm khi chạy (mức tải và đổi tải) + phần pin già thêm (tuyến tính hoá theo Ah);
ràng buộc SOC ≥ 0,35 suốt chuyến. Lời giải DP được bay lại trong đúng bộ mô phỏng như các cách khác, chi phí tính bằng cùng một công thức.
Mọi cách đều biết đúng mức già. E và E* như do_chac.py; E*v tính lại mức gánh khi bay (§8.20).
"""
import os
import sys
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np  # noqa: E402
import do_chac as dc  # noqa: E402
from uavsim import System, ems, run_mission  # noqa: E402
from uavsim.atmosphere import isa  # noqa: E402
from uavsim.battery import BatteryPack, v_oc_cell  # noqa: E402
from uavsim.do_muc_gia import P_max_fc, P_pin_theo_chuyen  # noqa: E402
from uavsim.fuelcell import FuelCellStack  # noqa: E402

P, SAN, BUOC = dc.P, 0.35, 10
SOC, NP = np.linspace(0.20, 1.0, 161), 61
USD_uV = dc.GIA_FC / (1.2 * P.fca.dV_EoL)


def he(tt):
    x, w, s = dc.TT[tt]
    y = System(P)
    y.fc_dV = x * P.fca.dV_EoL
    y.fc_kho, y.bat_aging.S_loss, y.bat_aging.R_inc = w * y.fc_dV, s, 3.3 * s
    return y


def tinh_tien(r):
    return r["H2_g"] * dc.GIA_H2 + r["fc_dV_uV"] * USD_uV + dc.pin_gia(r) / 20 * dc.GIA_PIN


class DP:
    """Giải lùi rồi dùng làm EMS: mỗi 10 s chọn công suất FC tốt nhất theo SOC thật và công suất đang có."""

    def __init__(self, y, h, usd_Ah):
        f, a = P.fc, P.fca
        st = FuelCellStack(P)
        st.dV_cell_uV, st.dV_kho_uV = y.fc_dV, y.fc_kho
        self.Pg = np.linspace(0.0, f.n_stack * st.build_table(isa(100.0)[1]), NP)
        I = np.array([st.current_for(p / f.n_stack) for p in self.Pg])
        T = float(np.mean([isa(z, 0.0)[0] for z in h["z_msl"][::60]])) - 273.15
        k = a.k_env * a.k_dung * (1 + a.k_T * max(T - 20.0, 0.0)) * USD_uV
        r = self.Pg / f.n_stack / f.P_rated
        v = np.where(r < a.low_frac, a.v_low, np.where(r >= a.high_frac, a.v_high, a.v_mid))
        self.gio = f.n_stack * st.h2_rate(I) * dc.GIA_H2 + v / 3600 * k                      # USD mỗi giây khi FC ở mức này
        self.doi = a.v_chg / (2 * f.P_rated) * k * np.abs(self.Pg[:, None] - self.Pg[None, :]) / f.n_stack     # [trước, mới]
        b = BatteryPack(P, isa(0.0)[0])
        b.Q, b.R25 = y.bat_aging.Q(), y.bat_aging.R()
        b.T += 3.0                                                                          # pin ấm lên vài độ khi bay (§8.7)
        self.R, self.Q, self.usd_Ah = b.R, b.Q, usd_Ah
        n = int(np.ceil(len(h["P_load"]) / BUOC))
        L = np.resize(h["P_load"], n * BUOC).reshape(n, BUOC)
        L[-1] = h["P_load"][-1]
        self.V = np.zeros((n + 1, len(SOC), NP))
        self.L = L
        for i in range(n - 1, -1, -1):
            self.V[i] = self._W(i, SOC)[:, None, :].__add__(self.doi[None]).min(axis=2)
        self.t = 0
        self.gan = 0

    def _W(self, i, soc):
        """[soc, công suất FC]: chi phí từ bước i tới hết, chưa kể phần đổi tải ở đầu bước i."""
        V0 = P.bat.n_series * v_oc_cell(soc)[:, None, None]
        Pb = self.L[i][None, None, :] - P.fc.eta_dc * self.Pg[None, :, None]
        D = np.maximum(V0 ** 2 - 4 * self.R * Pb, 0.0)
        Ib = (V0 - np.sqrt(D)) / (2 * self.R)
        ds = np.where(Ib >= 0, Ib, P.bat.eta_charge * Ib).sum(axis=2) / (3600 * self.Q)
        s2 = soc[:, None] - ds
        c = self.gio[None] * BUOC + np.abs(Ib).sum(axis=2) / 3600 * self.usd_Ah
        c = c + 200.0 * np.maximum(SAN - s2, 0) + 200.0 * np.maximum(s2 - np.maximum(soc[:, None], P.bat.SOC_max), 0)
        j = np.clip((s2 - SOC[0]) / (SOC[1] - SOC[0]), 0, len(SOC) - 1.001)
        k = j.astype(int); u = j - k
        a = np.arange(NP)[None]
        return c + (1 - u) * self.V[i + 1][k, a] + u * self.V[i + 1][k + 1, a]

    def __call__(self, P_load, soc, P_prev, dt, P_rated_total, eta_dc):
        if self.t % BUOC == 0:
            i = min(self.t // BUOC, len(self.L) - 1)
            self.gan = int(np.argmin(self._W(i, np.array([soc]))[0] + self.doi[self.gan]))
        self.t += 1
        return self.Pg[self.gan]


def bay(v):
    tt, g, gio_bay, cach = v
    y, h, ke = he(tt), dc.ho_so(g, gio_bay, 0.0), dc.ho_so("êm", gio_bay, 0.0)
    if cach in ("A", "E", "E*"):
        q = dc.bay((tt, g, cach, 220.0, 60.0, gio_bay, 0.0))
        return q[0], q[1], q[2], q[3], q[4], q[5]
    if cach == "E*v":
        Pp, R, _ = P_pin_theo_chuyen(P, ke, y.bat_aging.Q(), P_max_fc(P, y.fc_dV, y.fc_kho))
        ht = ke["phase"] == "hanh_trinh"
        e = ems.ChiaTai(P_pin=Pp, tau=60.0, hoi=True, SOC_giu=R, het_suc=True,
                        ke_hoach=(ke["t"][ht][-1] / 3600, y.bat_aging.Q() * P.bat.n_series * 3.6, 0.6 * ke["P_load"][ht].mean()))
        r = run_mission(y, h, e, record=False)[1]
    else:
        # giá mỗi Ah lấy từ chuyến E*, rồi thử thêm 0 và gấp đôi, giữ lời giải rẻ nhất khi bay lại
        r0 = run_mission(y, h, ems.ChiaTai(P_pin=150.0, tau=60.0, hoi=True, SOC_giu=SAN), record=False)[1]
        c0 = dc.pin_gia(r0) / 20 * dc.GIA_PIN / r0["Ah_throughput"]
        kq = [run_mission(he(tt), h, DP(y, h, m * c0), record=False)[1] for m in (0.3, 1.0, 2.0)]
        dat = [k for k in kq if k["SOC_min"] >= 0.345] or kq
        r = min(dat, key=tinh_tien)
    loi = [n for n, c in (("H2", r["t_h2_empty_s"] is not None), ("SOC", r["SOC_min"] < 0.30), ("V", r["V_bat_min"] / 6 < 3.0)) if c]
    return tinh_tien(r), r["H2_g"], r["fc_dV_uV"], r["SOC_min"], r["V_bat_min"] / 6, loi


def main():
    L = []

    def ra(s=""):
        print(s, flush=True); L.append(s)
    CA = [(t, g, 2.0) for t in dc.TT for g in ("êm",) + dc.GIO] + [(t, "RAAVEN mạnh", 1.0) for t in ("mới", "già")]
    CACH = ("A", "E", "E*", "E*v", "DP")
    viec = [(*c, k) for c in CA for k in CACH]
    with ProcessPoolExecutor() as ex:
        kq = dict(zip(viec, ex.map(bay, viec)))
    ra("USD mỗi chuyến (H2 + hao mòn do bay) | H2 g | FC già µV | SOC thấp nhất; trong ngoặc: đắt hơn DP bao nhiêu %")
    for c in CA:
        d = kq[(*c, "DP")][0]
        ra(f"nguồn {c[0]}, {c[1]}, {c[2]:.0f} h")
        for k in CACH:
            u, h2, uv, s, v, loi = kq[(*c, k)]
            ra(f"   {k:3s} {u:5.2f} ({100 * (u / d - 1):+5.1f}%) | {h2:5.1f} g | {uv:4.1f} µV | {s:.2f} | {v:.2f} V" + (" KHÔNG ĐẠT " + "+".join(loi) if loi else ""))
    open(os.path.join(os.path.dirname(__file__), "..", "ket_qua", "so_voi_toi_uu.txt"), "w", encoding="utf-8").write("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
