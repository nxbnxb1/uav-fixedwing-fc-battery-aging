"""§8.18: tự đo mức già của pin và fuel cell trước mỗi chuyến, rồi đặt mức pin chừa lại cho "FC êm".

Pin: dung lượng = điện lượng đã xả của chuyến trước / độ giảm SOC đọc từ điện áp nghỉ.
Fuel cell: chạy tải cao dưới đất, đọc công suất net lớn nhất.
Sai số cảm biến dòng: Hall [ACS758] (−200…200 A), hoặc điện trở shunt 75 mV/200 A với [INA226].
"""
from dataclasses import dataclass
import numpy as np
from .atmosphere import isa
from .battery import v_oc_cell
from .fuelcell import FuelCellStack


@dataclass(frozen=True)
class CamBien:
    """Biên sai số, lấy phân bố đều trong ± biên."""
    lech_I: float            # A, lệch điểm 0 của dòng pin
    he_so_I: float           # tương đối, sai hệ số đo dòng pin
    P_fc: float              # tương đối, sai số đo công suất FC cộng độ lặp lại của FC
    V_ocv: float = 0.010     # V/cell, sai số của SOC suy từ điện áp nghỉ (đường OCV đổi theo tuổi, nghỉ chưa đủ), 🔵 0,005–0,020


CAM_BIEN = {
    # [ACS758] X200B: 10 mV/A; lệch điểm 0 ±25 mV khi lạnh hoặc trôi theo tuổi; sai số tổng điển hình 1,2%.
    # P_fc: bản ±50 A sai điển hình 2% của 50 A = 1 A trên 12 A, cộng 5% độ lặp lại của FC 🔵 (k_amb 0,95–1,05, §5.1)
    "Hall, không chỉnh 0": CamBien(2.5, 0.012, 0.13),
    # chỉnh 0 dưới đất lúc chưa có dòng: còn lệch từ dư 0,23 A ([ACS758]) và trôi nhiệt khi bay, 🔵 0,25–1,0
    "Hall, chỉnh 0 trước bay": CamBien(0.5, 0.012, 0.13),
    # [INA226]: 10 µV trên shunt 0,375 mΩ = 0,027 A; sai hệ số 0,1% cộng dung sai shunt 0,5% 🔵
    "shunt": CamBien(0.027, 0.006, 0.056),
}


def do_pin(Q_that, cb, rng, SOC_cuoi=0.35, gio=2.0):
    """Trả (Q đo được, hệ số dòng, lệch dòng của chuyến này). Chuyến trước xả từ đầy tới SOC_cuoi trong `gio` giờ."""
    k = 1 + rng.uniform(-1, 1) * cb.he_so_I
    lech_truoc, lech_nay = rng.uniform(-1, 1, 2) * cb.lech_I
    doc = (v_oc_cell(SOC_cuoi + 1e-3) - v_oc_cell(SOC_cuoi - 1e-3)) / 2e-3
    dSOC = 1 - SOC_cuoi - rng.uniform(-1, 1) * cb.V_ocv / doc
    return (k * (1 - SOC_cuoi) * Q_that + lech_truoc * gio) / dSOC, k, lech_nay


def P_max_fc(p, fc_dV, fc_kho, z=100.0):
    """Công suất net lớn nhất của cả cụm FC trên bus (W)."""
    s = FuelCellStack(p)
    s.dV_cell_uV, s.dV_kho_uV = fc_dV, fc_kho
    return p.fc.eta_dc * p.fc.n_stack * s.build_table(isa(z)[1])


def du_tru(p, profile, Q, P_max, P_pin=220.0, bien=0.05, V_tb=3.6):
    """Mức SOC chừa lại nhỏ nhất, từ cân bằng năng lượng (🟡 suy ra), và có nên bay hay không.

    Pin gánh P_pin tới khi SOC = R, sau đó FC phải tự gánh hết. Nếu P_max < tải hành trình thì pin tiếp tục hụt d = P_ht − P_max
    tới hết chuyến. Điều kiện SOC cuối ≥ SOC_min + biên cho R(1 − d/P_pin) ≥ L + d·T/E − (d/P_pin)·S1.
    """
    E = Q * p.bat.n_series * V_tb                                   # Wh
    P, ph, dt = profile["P_load"], profile["phase"], profile["dt"]
    ht = ph == "hanh_trinh"
    can = lambda m: np.maximum(P[m] - P_max, 0).sum() * dt / 3600 / E
    i = np.argmax(ht)
    truoc, sau = np.arange(len(P)) < i, (np.arange(len(P)) > i) & ~ht
    L, S1, T = p.bat.SOC_min + bien + can(sau), 1 - can(truoc), ht.sum() * dt / 3600
    d = max(P[ht].mean() - P_max, 0.0)
    if d >= P_pin:
        return 1.0, S1 - d * T / E >= L                             # FC chạy hết sức suốt chuyến
    R = (L + d * T / E - d / P_pin * S1) / (1 - d / P_pin)
    R = max(R, L)
    return min(R, 1.0), R <= S1


def P_pin_theo_chuyen(p, profile, Q, P_max, bien=0.05, V_tb=3.6, tran=0.6):
    """Mức gánh đều của pin để vừa chạm mức chừa đúng lúc hết hành trình (🟡 cân bằng năng lượng như du_tru).

    Trả (P_pin W, mức chừa, có nên bay). tran: pin gánh không quá phần này của tải hành trình, để FC không chạy gần không tải.
    """
    E = Q * p.bat.n_series * V_tb
    P, ph, dt = profile["P_load"], profile["phase"], profile["dt"]
    ht = ph == "hanh_trinh"
    i = np.argmax(ht)
    can = lambda m: np.maximum(P[m] - P_max, 0).sum() * dt / 3600 / E
    truoc, sau = np.arange(len(P)) < i, (np.arange(len(P)) > i) & ~ht
    L, S1, T = p.bat.SOC_min + bien + can(sau), 1 - can(truoc), ht.sum() * dt / 3600
    P_co, tb = (S1 - L) * E / T, P[ht].mean()
    return min(P_co, tran * tb), L, tb - P_max <= P_co
