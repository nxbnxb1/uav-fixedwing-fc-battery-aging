"""Xuất số liệu chi tiết để vẽ hình: chuỗi thời gian, bản đồ, mẫu của phép thử độ nhạy.

Cùng mô hình, cùng quy tắc bay với nc1–nc7, chỉ ghi lại nhiều hơn; không đưa ra kết luận mới.
Phần:
 1 = chuỗi thời gian của ba cách bay trong một chuyến gió đo thật, nguồn mới và già; điện áp pin lúc cất và hạ cánh ở vài mức điện trở và nhiệt độ; đường phân cực của stack khi già dần;
     điện trở hiệu dụng của pin theo nhiệt độ và dòng;
 2 = mức pin phải chừa theo nhiệt độ ngoài trời và điện trở pack. Tham số: 2 <mức già FC x> [say] (say: sấy pin tới 25 °C trước khi bay);
 3 = bản đồ quyết định thay linh kiện và diễn biến mức già theo thời gian. Tham số: 3 <số ngày giữa hai chuyến>;
 4 = từng mẫu của nc7_do_nhay (không chỉ phân vị). Tham số: 4 <số bộ>;
 5 = chuỗi thời gian của mốc tối ưu (quy hoạch động) trong đúng chuyến gió của phần 1, nguồn mới và già.
Kết quả: ket_qua/so_lieu_hinh_<phần>.npz (không lưu vào repo, chạy lại là có).
"""
import os
import sys
import numpy as np
from chung import DP, GIA_PIN, KQ, Params, P_max_fc, V_du_kien, chay_song_song, chi_phi_chuyen, dieu_khien, gio_ngau_nhien, he, ho_so, muc_chua, pin_gia, q_tho, run_mission
from uavsim import ems
from uavsim.battery import BatteryPack
from uavsim.fuelcell import FuelCellStack

F = np.float32


def luu(ten, **k):
    tep = os.path.join(KQ, f"so_lieu_hinh_{ten}.npz")
    np.savez_compressed(tep, **k)
    print(os.path.basename(tep), f"{os.path.getsize(tep) / 1e6:.2f} MB", {a: np.shape(b) for a, b in list(k.items())[:12]}, flush=True)


def chuyen(v):
    """Ba cách bay × hai mức già trong cùng một chuyến gió."""
    c, tt = v
    p = Params()
    h, ke = ho_so(p, 3, 2.0), ho_so(p, None, 2.0)
    o, r = run_mission(he(p, tt), h, dieu_khien(c, p, ke, he(p, tt))[0])
    print("  ", c, tt, {q: round(float(r[q]), 3) for q in ("H2_g", "SOC_ha", "V_cat_min", "V_ha_min", "fc_dV_uV")}, flush=True)
    return {f"{tt}|{c}|{k}": o[k].astype(F) for k in ("P_fc", "P_bat", "I_bat", "V_bat", "soc", "T_bat", "h2")}


def ha_canh(v):
    """Điện áp pin suốt chuyến khi pack có điện trở R (Ω), FC đã già. tu_chua: chọn mức chừa theo quy tắc; False: luôn chừa 35%."""
    T, R, tu_chua = v
    p = Params()
    h, y = ho_so(p, None, 2.0, T - 15.0), he(p, (1.2, 0.8, 15.0), R=R)
    o, r = run_mission(y, h, dieu_khien("HS", p, h, y, deu_ca_vtol=False, tu_chua=tu_chua)[0])
    print(f"   {T:.0f} °C, {1e3 * R:.0f} mΩ, chọn mức chừa {tu_chua}: cất {r['V_cat_min'] / 6:.3f}, hạ {r['V_ha_min'] / 6:.3f} V/cell, SOC lúc hạ {r['SOC_ha']:.2f}", flush=True)
    return o["V_bat"].astype(F) / 6, o["soc"].astype(F), o["T_bat"].astype(F), r["SOC_ha"]


def phan1():
    p, S = Params(), {}
    h, ke = ho_so(p, 3, 2.0), ho_so(p, None, 2.0)
    (u, w), ten = gio_ngau_nhien(3, 2 * 36000 + 30)
    print("chuyến gió:", ten)
    S.update(t=h["t"].astype(F), tai=h["P_load"].astype(F), z=h["z_msl"].astype(F), pha=h["phase"].astype("U12"), t_em=ke["t"].astype(F), tai_em=ke["P_load"].astype(F), gio_u=u.astype(F), gio_w=w.astype(F),
             ten_gio=np.array(str(ten)), eta_dc=np.array(p.fc.eta_dc))
    for d in chay_song_song(chuyen, [(c, tt) for c in ("A", "E", "HS") for tt in ("mới", "già")], 1):
        S.update(d)
    viec = [(T, R, tc) for T in (15.0, 5.0, -5.0) for R in (0.012, 0.016, 0.020, 0.024, 0.028, 0.032) for tc in (False, True)]
    for (T, R, tc), (V, soc, Tb, sh) in zip(viec, chay_song_song(ha_canh, viec, 1)):
        k = f"ha|{T:.0f}|{1e3 * R:.0f}|{'chon' if tc else '35'}"
        S[k + "|V"], S[k + "|soc"], S[k + "|T"], S[k + "|SOC_ha"] = V, soc, Tb, np.array(sh)
    I = np.linspace(0.0, 12.2, 123)                                                            # A; đường phân cực và công suất net của một stack
    S["I_fc"] = I
    for x in (0.0, 0.6, 1.2, 1.7):
        s, y = FuelCellStack(p), he(p, (x, 0.8, 0.0))
        s.dV_cell_uV, s.dV_kho_uV = y.fc_dV, y.fc_kho
        S[f"V_fc|{x}"], S[f"P_fc|{x}"] = np.array([float(s.V(i)) for i in I]), np.array([float(s.P_net(i)) for i in I])
    TT = np.arange(-10.0, 35.1, 1.0)
    S["T_pin"] = TT
    for R in (0.012, 0.020, 0.027):
        for C in (0.25, 1.0, 2.0, 4.5):
            z = []
            for T in TT:
                b = BatteryPack(p, T_amb=T + 273.15)
                b.R25, b.soc = R, 0.35
                z.append(1e3 * b.sut_ap(C * p.bat.Q0) / (C * p.bat.Q0))
            S[f"R_hd|{1e3 * R:.0f}|{C}"] = np.array(z)                                          # mΩ
    luu("1", **S)


def o_ban_do(v):
    T, R, x, say = v
    p = Params().with_(**({"batt.dT0": max(25.0 - T, 0.0)} if say else {}))
    h, y = ho_so(p, None, 2.0, T - 15.0), he(p, (x, 0.8, 15.0))
    Q, Pm = y.bat_aging.Q(), P_max_fc(p, y.fc_dV, y.fc_kho)
    b, d, ok = muc_chua(p, h, Q, Pm, R)
    return (p.bat.SOC_min + b if ok else np.nan, d, *V_du_kien(p, h, Q, R, Pm, b))


def phan2(x, say):
    T, R = np.arange(-10.0, 20.1, 1.0), np.arange(8.0, 56.1, 1.0)
    kq = np.array(chay_song_song(o_ban_do, [(t, r / 1e3, x, say) for t in T for r in R], 8)).reshape(len(T), len(R), 4)
    for j in (0, 5, 10, 15, 20, 25):
        ok = np.isfinite(kq[j, :, 0])
        print(f"   {T[j]:4.0f} °C: cho bay tới {R[ok].max() if ok.any() else 0:.0f} mΩ, mức chừa {np.nanmin(kq[j, :, 0]) if ok.any() else 0:.2f}…{np.nanmax(kq[j, :, 0]) if ok.any() else 0:.2f}", flush=True)
    luu(f"2_x{x:.1f}{'_say' if say else ''}", T=T, R=R, chua=kq[:, :, 0], du=kq[:, :, 1], V_cat=kq[:, :, 2], V_ha=kq[:, :, 3])


def dien_bien(bt, D, KY, nam=15.0):
    """Mức già của fuel cell và pin theo thời gian khi thay theo bản đồ D: cột (năm, x, % dung lượng pin đã mất, hành động đầu kỳ)."""
    x, b, t, A = 0.0, 0, 0.0, []
    while t < nam * 365:
        a = int(D[int(round(x / (bt.X[1] - bt.X[0]))), b])
        if a:
            A.append((t / 365, x, bt.S[b], a))                                                 # trạng thái ngay trước khi thay
            b, x = (0 if a in (1, 3) else b), (0.0 if a in (2, 3) else x)
        A.append((t / 365, x, bt.S[b], 0))
        x, b, t = x + bt.dx[int(round(x / (bt.X[1] - bt.X[0]))), b], min(b + 1, len(bt.S) - 1), t + KY
    return np.array(A)


def phan3(ngay):
    from chung import R_pack, r_Q
    from nc5_thay_linh_kien import KY, BaiToan, CanhBay, Gia
    S = {}
    for td in (True, False):
        bt = BaiToan(CanhBay(ngay=ngay, trong_do=td))
        _, D, _ = bt.giai(Gia())
        k = "do" if td else "ngoai"
        c, lan = bt.doi_may(D, Gia())
        print(f"   {ngay} ngày mỗi chuyến, {'trong vùng có số đo' if td else 'ngoại suy'}: {c:.0f} USD/năm, lần thay đầu: {[(round(z[0], 2), z[1], round(z[2], 2), round(float(z[3]), 1)) for z in lan[:4]]}", flush=True)
        S.update({k + "|D": D.astype(np.int8), k + "|ok": bt.ok, k + "|dien_bien": dien_bien(bt, D, KY), k + "|USD": np.array(c)})
        if td:
            S.update(X=bt.X, S=bt.S, P_mat=np.array([bt.P_mat(x)[0] for x in bt.X]), dV_dm=np.array([bt.P_mat(x)[1] for x in bt.X]), gio=bt.gio, R=np.array([1e3 * R_pack(bt.p, r_Q(bt.p) * s) for s in bt.S]))
    luu(f"3_{ngay:g}ngay", **S)


def phan4(N):
    from scipy.stats import qmc
    from chung import TT
    from nc7_do_nhay import K, mot
    X = qmc.scale(qmc.LatinHypercube(len(K), seed=7).random(N), *zip(*K.values()))
    R = np.array(chay_song_song(mot, list(enumerate(X)), 2)).reshape(N, len(TT), 3, 5)
    luu("4", X=X, R=R, he_so=np.array(list(K)), muc=np.array(list(TT)), cot=np.array(["USD", "dat", "H2_g", "SOC_ha", "tat_FC_som"]))


def toi_uu(tt):
    """Như chung.bay_dp (thử ba mức giá cho mỗi Ah quay vòng của pin, giữ lời giải rẻ nhất còn đạt), nhưng ghi lại chuỗi thời gian."""
    p, san = Params(), 0.35
    h, y = ho_so(p, 3, 2.0), he(p, tt)
    r0 = run_mission(y, h, ems.ChiaTai(P_pin=200.0, tau=60.0, hoi=True, SOC_giu=san), record=False)[1]
    c0 = pin_gia(p, r0) / q_tho(p.bata) * GIA_PIN / max(r0["Ah_throughput"], 1.0)
    kq = [(m, run_mission(y, h, DP(p, y, h, san, m * c0), record=False)[1]) for m in (0.5, 1.0, 1.5)]
    m = min([x for x in kq if x[1]["SOC_ha"] >= san - 0.006] or kq, key=lambda x: chi_phi_chuyen(p, x[1])["tong"])[0]
    o, r = run_mission(y, h, DP(p, y, h, san, m * c0))
    print("   mốc tối ưu", tt, f"hệ số giá pin {m}", {q: round(float(r[q]), 3) for q in ("H2_g", "SOC_ha", "V_cat_min", "V_ha_min", "fc_dV_uV")}, f"{chi_phi_chuyen(p, r)['tong']:.3f} USD", flush=True)
    return {f"{tt}|DP|{k}": o[k].astype(F) for k in ("P_fc", "P_bat", "soc", "V_bat", "T_bat", "h2")}


def phan5():
    S = {}
    for d in chay_song_song(toi_uu, ("mới", "già"), 1):
        S.update(d)
    luu("5", **S)


if __name__ == "__main__":
    ph = sys.argv[1] if len(sys.argv) > 1 else "1"
    if ph == "1":
        phan1()
    elif ph == "2":
        phan2(float(sys.argv[2]), "say" in sys.argv[3:])
    elif ph == "3":
        phan3(float(sys.argv[2]))
    elif ph == "5":
        phan5()
    else:
        phan4(int(sys.argv[2]) if len(sys.argv) > 2 else 300)
