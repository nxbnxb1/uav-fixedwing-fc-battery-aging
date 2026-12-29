"""Tính lại độc lập các số trong báo cáo của bạn Quốc Anh (cấu hình bus 48 V, pin và siêu tụ đều qua DC/DC), vì mã của cấu hình đó chưa có trên repo.

Khác bản chuẩn: công suất pin đi qua hai bộ DC/DC song song (hiệu suất 0,97; tối đa min(3400 W, 180 A × U_pin × 0,97) phía bus), siêu tụ 10S2P 70 F / 16 mΩ qua một bộ (tối đa 1700 W phía bus và 90 A phía tụ, 0,97),
khối lượng giữ 22 kg cho mọi trường hợp. Bộ lập kế hoạch trước chuyến giữ nguyên như bản chuẩn, chưa biết tới giới hạn DC/DC. Tuỳ chọn: giới hạn mỗi stack ở ≥ 24 V và ≤ 300 W tổng.
Tham số: <phần> [nhiệt độ]. Kết quả: ket_qua/kiem_bao_cao_48v_<phần>.txt
"""
import inspect
import sys
from dataclasses import replace
import numpy as np
import os
os.environ.setdefault("V_BAY", "21")                      # báo cáo bay 21 m/s khi không ghi tốc độ
from chung import Ghi, Params, chay_song_song, dat_nhiem_vu, dieu_khien, he, ho_so, P_max_fc  # đặt đầu tiên: chung.py thêm thư mục gốc vào đường dẫn
import uavsim.sim as S
import uavsim.fuelcell as F
from uavsim.battery import BatteryPack
from uavsim.gio import bay_ngang, gio_ngau_nhien
from uavsim.atmosphere import isa

GIO = (3, 4, 8, 11, 17, 23)                              # như nc1
ETA, P_PIN, I_PIN, P_TU = 0.97, 3400.0, 180.0, 1700.0


class PinDCDC(BatteryPack):
    """current_for nhận công suất phía bus."""
    def current_for(self, P):
        if P <= 0:
            return super().current_for(P * ETA)
        I, ok = super().current_for(P / ETA)
        if P > P_PIN + 1e-6 or I > I_PIN + 1e-6:
            I2, _ = super().current_for(min(P, P_PIN) / ETA)
            return min(I2, I_PIN), False
        return I, ok


src = inspect.getsource(S.run_mission)
for a, b in (("bat = BatteryPack(p,", "bat = PinDCDC(p,"),
             ("P_over = P_bat - bat.V_term(I_lim) * I_lim", "P_over = min(P_bat - bat.V_term(I_lim) * I_lim * ETA, P_TU)")):
    assert src.count(a) == 1, a
    src = src.replace(a, b)
ns = {**vars(S), "PinDCDC": PinDCDC, "ETA": ETA, "P_TU": P_TU}
exec(src, ns)
bay = ns["run_mission"]

_goc = F.FuelCellStack.build_table


def bang_24V(self, p_amb=F.P0, n=600):
    """Chỉ giữ các điểm có U ≥ 24 V và U·I ≤ 300 W."""
    _goc(self, p_amb, n)
    P, I, pa = self._table
    U = self.V(I, p_amb)
    ok = (U >= 24.0) & (U * I <= 300.0)
    k = len(ok) if ok.all() else int(np.argmin(ok))
    k = max(k, 2)
    self._table = (P[:k], I[:k], pa)
    return P[k - 1]


def dat_24V(bat):
    F.FuelCellStack.build_table = bang_24V if bat else _goc


def cau_hinh(tu=True, C_lim=4.0):
    p = Params().with_(**{"fc.V_min": 0.0})             # giới hạn 24 V bật tắt riêng bằng dat_24V
    return replace(p, sc=replace(p.sc, on=tu, n_p=2, C_cell=350.0 / 0.95, I_max_cell=45.0, eta_dcdc=ETA, m_dcdc=0.0, C_lim=C_lim))


def mot(v):
    ten, tt, V, gio, T, tu, C_lim, u24, dinh = v
    dat_24V(u24)
    p = cau_hinh(tu, C_lim)
    y = he(p, tt, soa=1.0 if tt == "già" else 0.0)
    ke = ho_so(p, None, 2.0, T - 15.0, V=V)
    h = dict(ho_so(p, gio, 2.0, T - 15.0, V=V))
    if dinh:
        P = h["P_load"].copy(); k = int(np.argmax(h["phase"] == "chuyen_tiep")); P[k:k + dinh] = 5264.0 + 25.0; h["P_load"] = P
    e, cho = dieu_khien(ten, p, ke, y)
    o, s = bay(y, h, e, record=True)
    ht = o["phase"] == "hanh_trinh"
    on = o["I_fc"] > 0
    return dict(H2=s["H2_g"], soc=s["SOC_ha"], V=s["V_bat_min"] / 6, Vcat=s["V_cat_min"] / 6, Vha=s["V_ha_min"] / 6, thieu=s["t_bat_infeasible_s"], loi=dat_nhiem_vu(p, s), P_tb=float(o["P_load"][ht].mean()),
                P_tu=float(o["P_sc"].max()), I=float(o["I_bat"].max()), U_fc=float(o["V_fc"][on].min()), P_fc=float(o["P_fc"][ht].mean()), cho=cho, tai=float(o["P_load"].max()), het=s["t_h2_empty_s"] is not None)


def dong(r):
    return (f"H2 {np.mean([x['H2'] for x in r]):5.1f} g | SOC hạ thấp nhất {100 * min(x['soc'] for x in r):5.1f}% | V/cell thấp nhất: cất {min(x['Vcat'] for x in r):.3f}, hạ {min(x['Vha'] for x in r):.3f} | dòng pin lớn nhất {max(x['I'] for x in r):.0f} A | tụ {max(x['P_tu'] for x in r):.0f} W"
            f" | thiếu công suất {max(x['thieu'] for x in r):.0f} s | U_FC thấp nhất {min(x['U_fc'] for x in r):.1f} V | tải tb {np.mean([x['P_tb'] for x in r]):.0f} W | đạt {sum(not x['loi'] for x in r)}/{len(r)}")


def phan1(ra):
    p = cau_hinh()
    (u, w), ten = gio_ngau_nhien(3, 72020)
    ra(f"Gió hạt 3: chuyến đo {ten}; w thấp nhất {w[:72000].min():.2f}, cao nhất {w[:72000].max():.2f} m/s")
    b = bay_ngang(p, u[:72010], w[:72010], isa(100.0, 0.0)[2], 21.0)
    ra(f"RMS lệch độ cao {np.sqrt(np.mean(b['h'][:7200] ** 2)):.2f} m, lệch tốc độ {np.sqrt(np.mean((b['Va'][:7200] - 21.0) ** 2)):.2f} m/s")
    y = he(p, "già", soa=1.0)
    ra(f"Nguồn già: FC {y.fc_dV / 1e3:.1f} mV/cell, pin {y.bat_aging.Q():.1f} Ah, điện trở pack {1e3 * y.bat_aging.R():.1f} mΩ")
    ra("\nMột chuyến, gió hạt 3, nguồn già, có siêu tụ (Hình 4)")
    V = [("HS", "già", None, 3, T, True, 4.0, False, 0) for T in (15.0, 5.0, -5.0)] + [("A", "già", None, 3, 15.0, True, 4.0, False, 0)]
    for v, r in zip(V, chay_song_song(mot, V, 1)):
        ra(f"  {v[0]:3s} {v[4]:4.0f} °C: {dong([r])}")
    ra("\nSáu chuyến gió như nc1, nguồn già (NC1, NC2, NC8)")
    for ten, v in {"A, 21 m/s": ("A", None, True), "HS, 21 m/s": ("HS", None, True), "HS, 19 m/s": ("HS", 19.0, True), "HS, 21 m/s, tắt tụ": ("HS", None, False), "A, 21 m/s, tắt tụ": ("A", None, False)}.items():
        ra(f"  {ten:20s} {dong(chay_song_song(mot, [(v[0], 'già', v[1], g, 15.0, v[2], 4.0, False, 0) for g in GIO], 1))}")
    ra("\nGiới hạn FC ≥ 24 V và ≤ 300 W mỗi stack (Bảng 5, Hình A bên phải); bộ lập kế hoạch cũng biết công suất FC đã bị giới hạn")
    dat_24V(True)
    ra(f"  công suất net lớn nhất của ba stack trên bus: mới {P_max_fc(p, 0, 0):.0f} W, già {P_max_fc(p, y.fc_dV, y.fc_kho):.0f} W")
    dat_24V(False)
    ra(f"  không giới hạn: mới {P_max_fc(p, 0, 0):.0f} W, già {P_max_fc(p, y.fc_dV, y.fc_kho):.0f} W")
    for T in (15.0, 5.0, -5.0):
        for V in (17.0, 18.0, 19.0, 20.0, 21.0):
            ra(f"  {T:4.0f} °C, {V:.0f} m/s: {dong(chay_song_song(mot, [('HS', 'già', V, g, T, True, 4.0, True, 0) for g in GIO], 1))}")
    ra("\n  Thêm đỉnh 5.264 W (cộng 25 W điện tử) ở đầu chuyển tiếp, 19 m/s, 15 °C")
    for ten, d, c in (("1 s, ngưỡng 128 A", 1, 4.0), ("1 s, ngưỡng 145 A", 1, 145 / 32), ("5 s, ngưỡng 145 A", 5, 145 / 32), ("5 s, ngưỡng 128 A", 5, 4.0)):
        ra(f"  {ten}: {dong(chay_song_song(mot, [('HS', 'già', 19.0, g, 15.0, True, c, True, d) for g in GIO], 1))}")


def phan2(ra):
    """Vòng đời: mỗi ngày một chuyến 2 giờ, HS 21 m/s, gió hạt 3, 15 °C."""
    p = cau_hinh()
    y, ke, h = S.System(p), ho_so(p, None, 2.0), ho_so(p, 3, 2.0)
    n24 = nq = None
    B = 6
    while y.n_missions < 1200:
        e, _ = dieu_khien("HS", p, ke, y)
        o, s = bay(y, h, e, record=True)
        U = o["V_fc"][o["I_fc"] > 0].min()
        n = y.n_missions
        if n24 is None and U < 24.0:
            n24 = n; ra(f"U_FC lần đầu dưới 24 V ở khoảng chuyến {n + 1} (bước {B} chuyến): {U:.2f} V")
        if nq is None and y.bat_aging.Q() < 28.8:
            nq = n; ra(f"Dung lượng lần đầu dưới 28,8 Ah ở khoảng chuyến {n + 1}")
        if n % 150 == 0:
            ra(f"  chuyến {n:4d}: FC sụt {y.fc_dV / 1e3:5.1f} mV/cell, Q {y.bat_aging.Q():.2f} Ah, R {1e3 * y.bat_aging.R():.1f} mΩ, SoA tụ {100 * y.sc_SoA:.1f}%, U_FC thấp nhất {U:.2f} V, {dat_nhiem_vu(p, s) or 'đạt'}")
        S.apply_aging(y, s, B)
    ra(f"  sau 1200 chuyến: FC sụt {y.fc_dV / 1e3:.1f} mV/cell, Q {y.bat_aging.Q():.2f} Ah, R {1e3 * y.bat_aging.R():.1f} mΩ, SoA tụ {100 * y.sc_SoA:.1f}%")


def mot4(v):
    """Điện trở pack lớn nhất (mΩ) để điện áp đạt 3,20 lúc cất, 3,15 lúc hạ; bay êm, HS, 15 °C, FC già."""
    L, tu, c1, c2 = v
    p = cau_hinh(tu, c1); p = replace(p, sc=replace(p.sc, C_lim_ha=c2))
    ke = ho_so(p, None, 2.0)

    def dat(R):
        y = he(p, (1.2, 0.8, 15.0), soa=1.0, R=R / 1e3)
        e, cho = dieu_khien("HS", p, ke, y, bien=L - 0.30, tu_chua=False, deu_ca_vtol=False)            # FC phát hết sức khi cất và hạ, như nc4
        s = bay(y, ke, e, record=True)[1]
        return cho and s["t_bat_infeasible_s"] == 0 and s["SOC_ha"] >= 0.30 and s["V_cat_min"] / 6 >= 3.20 and s["V_ha_min"] / 6 >= 3.15
    a, b = 12.0, 60.0
    if not dat(a):
        return 0.0
    for _ in range(8):
        m = 0.5 * (a + b); a, b = (m, b) if dat(m) else (a, m)
    return a


def mot5(v):
    from nc6_su_co import KhanCap
    tt, V, g, hong, tu = v
    p = cau_hinh(tu)
    y, ke = he(p, (1.2, 0.8, 20.0) if tt == "già35" else tt, soa=1.0), ho_so(p, None, 2.0, V=V)
    h = dict(ho_so(p, g, 2.0, V=V))
    e, _ = dieu_khien("HS", p, ke, y, **({"tu_chua": False, "deu_ca_vtol": False} if tt == "già35" else {}))
    if hong:
        t0 = h["t"][np.argmax(h["phase"] == "hanh_trinh")] + 3600.0
        h["su_co"] = (t0, 2); e = KhanCap(e, t0)
    s = bay(y, h, e, record=True)[1]
    return s["SOC_ha"], s["V_ha_min"] / 6, s["t_bat_infeasible_s"]


def phan4(ra):
    ra("NC4: điện trở pack lớn nhất cho phép (mΩ ở 25 °C), 15 °C, FC già, siêu tụ già hết mức, ngưỡng 3,20 / 3,15 V/cell")
    V = [(L, False, 4.0, 4.0) for L in (0.35, 0.45, 0.55, 0.65, 0.75)] + [(L, True, a, b) for L in (0.35, 0.55, 0.75) for a in (3.0, 3.5, 4.0, 4.5, 5.0) for b in (1.5, 2.0, 2.5, 3.0, 3.5, 4.0)]
    kq = dict(zip(V, chay_song_song(mot4, V, 1)))
    for tu in (False, True):
        k = [v for v in V if v[1] == tu]; m = max(k, key=kq.get)
        ra(f"  {'bật' if tu else 'tắt'} tụ: tốt nhất {kq[m]:.1f} (chừa {100 * m[0]:.0f}%, giới hạn dòng lúc cất {m[2]}C, lúc hạ {m[3]}C); chừa 35%: {max(kq[v] for v in k if v[0] == 0.35):.1f}")
    ra("NC6: hỏng một FC ở phút 60, 15 °C, HS, xấu nhất trong ba chuyến gió (3, 11, 17)")
    for tt in ("già",):
        for v in (None, 19.0):
            q = chay_song_song(mot5, [(tt, v, g, True, True) for g in (3, 11, 17)], 1)
            ra(f"  nguồn {tt}, {v or 21.0:.0f} m/s: SOC hạ {100 * min(x[0] for x in q):.1f}%, {min(x[1] for x in q):.2f} V/cell, thiếu công suất {max(x[2] for x in q):.0f} s")
    ra("NC8: 15 °C, FC già, pin mất 20%, bay êm")
    for tu in (True, False):
        for hong in (False, True):
          for tt in ((1.2, 0.8, 20.0), "già35"):
            x = mot5((tt, None, None, hong, tu))
            ra(f"  {'chừa 35%, FC hết sức khi cất hạ' if tt == 'già35' else 'chừa theo điện trở'}, {'bật' if tu else 'tắt'} tụ, {'hỏng một FC' if hong else 'không hỏng'}: SOC hạ {100 * x[0]:.1f}%, {x[1]:.2f} V/cell, thiếu công suất {x[2]:.0f} s")


def mot3(v):
    import nc3_chua_pin as N3
    import nc10_ha_lan_hai as N10
    i, T, tu = v
    c = cau_hinh(tu)
    he_goc = N3.he_that

    def he_co_tu(that, tt, R30):
        y = he_goc(that, tt, R30); y.sc_SoA = 1.0; return y
    N10.he_that = he_co_tu
    rieng = N3.pin_rieng

    def pin(j):
        tt, that, R30, k = rieng(j)
        return tt, replace(that, sc=c.sc), R30, k
    N10.pin_rieng, N10.run_mission = pin, bay
    kq = N10.mot((i, T))
    return {k: (x[0], x[1], x[2], x[3]) for k, x in kq.items()}


def phan3(ra):
    from nc3_chua_pin import chuyen
    T = float(sys.argv[2]); ra.ten += f"_{T:.0f}C"
    for tu in (True, False):
        kq = chay_song_song(mot3, [(i, T, tu) for i in chuyen(300)], 4)
        ra(f"{T:.0f} °C, 300 chuyến, {'có siêu tụ đã già' if tu else 'tắt siêu tụ'}, DC/DC 48 V")
        for k in ("thuc", "lai"):
            for h in ("thuc", "lai"):
                t = [q[k, h] for q in kq if q[k, h][1]]
                thieu = sum(bool(x[0]) and x[3] == 0.0 for x in t)
                ra(f"  kế hoạch {k:4s} bay {h:4s}: cho bay {len(t)}, đạt {sum(not x[0] for x in t)}, trượt {sum(bool(x[0]) for x in t)}, trong đó thiếu công suất {thieu}")


if __name__ == "__main__":
    ph = sys.argv[1]
    ra = Ghi(f"kiem_bao_cao_48v_{ph}")
    {"1": phan1, "2": phan2, "3": phan3, "4": phan4}[ph](ra)
    ra.luu()
