"""NC8. Siêu tụ có cho phép mang pin nhỏ hơn không, và cái giá là gì khi nguồn già hoặc hỏng một stack.

Pin Q Ah: khối lượng, giá và điện trở co theo Q (3,42 kg, 12 mΩ ở 32 Ah; 🟡 cùng loại cell, cùng năng lượng riêng), diện tích toả nhiệt theo Q^(2/3).
Siêu tụ 10SnP kèm DC/DC 0,325 kg, giới hạn dòng tốt nhất cho từng ô, nạp đầy lại trong hành trình. Chuyến 2 giờ, 19 m/s, cách bay HS, FC và pin ở ba mức già.
Kết quả: ket_qua/nc8_pin_nho_sieu_tu.txt
"""
import sys
import numpy as np
from chung import GIA_PIN, V_CHO_BAY, Ghi, Params, chay_song_song, chi_phi_chuyen, dieu_khien, he, ho_so, run_mission
from uavsim import with_supercap

QS = (32.0, 24.0, 20.0, 16.0, 12.0)
LUOI_I = (80.0, 90.0, 100.0, 110.0, 120.0, 130.0, 145.0, 160.0)     # A


def may_bay(Q, nP, I_lim=None, soa_moi=True):
    k = Q / 32.0
    p = Params().with_(**{"bat.Q0": Q, "bat.R0": 0.012 / k, "batt.m": 3.42 * k, "batt.A": 0.0955 * k ** (2 / 3)})
    if nP:
        p = with_supercap(p, nP, C_lim=I_lim / Q)
    return p.with_(**{"plat.m_extra": p.plat.m_extra - 3.42 * (1 - k)})


def bay(v):
    Q, nP, I_lim, tt, T, su_co, soa = v
    tu = I_lim == "tự chừa"                                 # không siêu tụ, chừa pin theo điện trở (muc_chua); mọi ô khác luôn chừa 35%
    p = may_bay(Q, nP, None if tu else I_lim)
    y = he(p, tt, soa=soa)
    h = dict(ho_so(p, None if su_co else 3, 2.0, T - 15.0))
    e, cho = dieu_khien("HS", p, ho_so(p, None, 2.0, T - 15.0), y, tu_chua=tu)
    if su_co:
        # hỏng một stack giữa hành trình rồi quay về ngay: phần bay về dài bằng phần đã bay, tức vẫn đủ 2 giờ
        h["su_co"] = (h["t"][h["phase"] == "hanh_trinh"][0] + 3600.0, 2)
    r = run_mission(y, h, e, record=True)[1]
    c = chi_phi_chuyen(p, r, gia={"PIN": GIA_PIN * Q / 32.0})
    V = 0.0 if r["t_bat_infeasible_s"] > 0 else r["V_bat_min"] / 6
    return V, r["SOC_ha"], r["H2_g"], c["tong"], r["I_bat_peak_C"], cho


def dat(x):
    return x[0] >= 3.0 and x[1] >= 0.30 and x[4] <= 10.0


def tot(kq, v):
    """Ô không có siêu tụ, hoặc ô siêu tụ với giới hạn dòng tốt nhất: ưu tiên phương án đạt, rồi tới điện áp cao nhất."""
    Q, nP, _, *k = v
    return kq[(Q, 0, None, *k)] if not nP else max((kq[(Q, nP, I, *k)] for I in LUOI_I), key=lambda x: (dat(x), x[0]))


def main():
    ra = Ghi("nc8_pin_nho_sieu_tu")
    MUC = {"mới": "mới", "FC già, pin mất 10%": (1.2, 0.8, 10.0), "FC già, pin mất 20%": (1.2, 0.8, 20.0)}
    TS = (5.0, 15.0)
    CAU = {Q: [(0, 0.0), (1, 1.0), (2, 1.0)] + ([(3, 1.0), (4, 1.0)] if Q == 32.0 else []) for Q in QS}
    viec = [(Q, n, I, tt, T, sc, soa) for Q in QS for n, soa in CAU[Q] for I in (LUOI_I if n else (None,)) for tt in MUC.values() for T in TS for sc in (False, True)] + [(32.0, 0, "tự chừa", tt, T, sc, 0.0) for tt in MUC.values() for T in TS for sc in (False, True)]
    kq = dict(zip(viec, chay_song_song(bay, viec, 4)))
    ra("Mỗi ô: điện áp thấp nhất (V/cell) | SOC lúc bắt đầu hạ cánh | dòng đỉnh (C) | H2 g | USD mỗi chuyến, gió đo thật; và khi hỏng một stack ở phút 60 (bay êm): V/cell | SOC. Siêu tụ đã già hết mức.")
    ra("Pack Tattu cho phép xả liên tục 10C. ĐẠT: ≥ 3,0 V/cell, SOC ≥ 0,30 lúc bắt đầu hạ cánh, ≤ 10C; \"sát\" là đạt nhưng dưới ngưỡng cho bay " + f"{V_CHO_BAY:.2f}".replace(".", ",") + " V/cell")
    for T in TS:
        for ten, tt in MUC.items():
            ra(f"\n{T:.0f} °C, {ten}")
            for Q in QS:
                for n, soa in ([(0, "tự chừa")] if Q == 32.0 else []) + CAU[Q]:
                    a, b = (kq[(Q, 0, "tự chừa", tt, T, x, 0.0)] for x in (False, True)) if soa == "tự chừa" else (tot(kq, (Q, n, None, tt, T, x, soa)) for x in (False, True))
                    p = may_bay(Q, n, 100.0)
                    ra(f"   pin {Q:.0f} Ah{', chừa theo R' if soa == 'tự chừa' else '' if not n else f' + siêu tụ {n}P'}".ljust(26) + f"{p.plat.m_tot:5.2f} kg: {a[0]:.2f} | {a[1]:.2f} | {a[4]:4.1f} | {a[2]:5.1f} | {a[3]:.2f}  {('ĐẠT ' if a[0] >= V_CHO_BAY else 'sát ') if dat(a) else 'hỏng'}   hỏng stack: {b[0]:.2f} | {b[1]:+.2f} {'về được' if b[0] >= 3.0 and b[1] > 0.10 else 'KHÔNG'}")
    ra.luu()


if __name__ == "__main__":
    main()
