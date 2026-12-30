"""Giả thuyết §9.11: BB SP nhẹ hơn làm tăng biên áp mà không tăng chi phí so với HS + tụ cũ.
Đối chứng âm: cùng tải trọng nhưng bỏ phần cấp điện. Bác bỏ lợi ích chung nếu
tỉ lệ đạt giảm hoặc tiền tăng trên chuyến cùng đạt. Xem docs/kiem_tra_bbsp.md.
"""
import math
from unittest.mock import patch

import numpy as np
from chung import BatteryPack, Params, P_max_fc, he, ho_so, isa, run_mission
from uavsim import sim, with_supercap
from uavsim.supercap import SupercapBank

# 🟢 BrightLoop [42, 2026] tr. 1–2. 🟡 Chặn dưới hiệu suất công bố để tính danh nghĩa.
KG, W, I_TU, I_BUS, U_MIN, U_MAX = 0.325, 1700., 90., 60., 10., 62.
ETA = 0.97
# 🟡 NC14, 6S 32 Ah quy đổi sang bus 12S cùng cell và năng lượng.
HE_SO = 2
# 🔵 Hai ngưỡng của NC4, các mức tuổi từ chung.TT và §8.6c.
TUOI = ("mới", "già vừa", "già", (0., 0., 15.))
SOA = (0., 0.5, 1., 1.)
TEN = ("Mới", "Già vừa", "Già", "FC mới, pin già")
HAT = (3, 4, 8, 11, 17, 23)  # NC1
NHIET = (15, 5, 0, -5)  # NC5
GIO = ("RAAVEN", "BLUECAT5", "D15", "D30", "D45")  # §7
# Tổng phần ngoài cell, quét từ 0 tới 1 kg theo miền sc.m_dcdc.
KHOI = {"M0": 0., "BB": KG, "M52": 0.52, "M100": 1.}
CHINH = ("HS", "Cu", "BB", "Pha")


class BoDoi(SupercapBank):
    """Giữ mô hình điện, nhiệt và tuổi của main. Chặn dòng từng bước con 0,1 s."""

    def step(self, P_bus, dt, T_amb):
        if not P_bus:
            return super().step(0., dt, T_amb)
        n = math.ceil(dt / 0.1)
        h, eta = dt / n, self.sc.eta_dcdc
        tong = 0.
        for _ in range(n):
            # Giới hạn bảo thủ ở cả đầu vào và đầu ra. V sau ESR khi xả/nạp.
            if not U_MIN <= self.V <= U_MAX:
                raise ValueError("Điện áp tụ ngoài dải BB SP")
            if P_bus > 0:
                i = min(I_TU, (self.V - self.V_min) / self.R, self.V / (2*self.R))
                gioi_han = min(W, i * (self.V - i*self.R)) * eta
                lenh = min(P_bus, gioi_han)
            else:
                i = min(I_TU, (U_MAX - self.V) / self.R)
                lenh = max(P_bus, -W, -i * (self.V + i*self.R) / eta)
            tong += super().step(lenh, h, T_amb)
        return tong/n


def cau_hinh(ma, r20=False):
    p = Params()
    if r20:  # 🟡 [39] Bảng 6.5 theo NC14, quy về 6S
        p = p.with_(**{"bat.R0": 0.020})
    if ma in ("HS", "Do", "Loi"):
        return p
    if ma == "Tai":
        return p.with_(**{"plat.m_extra": with_supercap(p, 2, m_dcdc=KG).sc.mass})
    if ma == "Cu":
        return with_supercap(p, 2)
    return with_supercap(p, 2, m_dcdc=KHOI.get(ma, KG), eta_dcdc=ETA)


def chay(y, h, e, bb):
    # Mỗi tiến trình chạy một chuyến tại một thời điểm, tự khôi phục sau chuyến.
    with patch.object(sim, "SupercapBank", BoDoi if bb else SupercapBank):
        o, s = run_mission(y, h, e)
    p = y.p
    if bb:
        # Kiểm tra cổng còn lại trên điện áp bus 12S quy đổi, kể cả khi sụt áp.
        u = HE_SO * o["V_bat"]
        co = np.abs(o["P_sc"]) > 1e-7
        s["ngoai_cong"] = int(np.count_nonzero(co & ((u < U_MIN) | (u > U_MAX) |
                                    (abs(o["P_sc"]) > I_BUS*u + 1e-6))))
        if s["I_sc_cell_max"] * p.sc.n_p > I_TU + 1e-6:
            raise ValueError("Vượt dòng cổng siêu tụ")
    if not np.allclose(o["P_load"], p.fc.eta_dc*o["P_fc"] + o["P_bat"] + o["P_sc"], atol=1e-6, rtol=0):
        raise ValueError("Sai cân bằng công suất")
    return o, s


def nang_luong(tu):
    """🟡 Trần lý tưởng tại bus, chưa trừ tổn hao ESR, Wh."""
    return tu.sc.eta_dcdc * tu.C * (tu.V**2 - tu.V_min**2) / 7200


def dat_dong(p, y, ke, T, soa, biet, soc):
    """Ý 7 mở rộng: chọn hai dòng trước chuyến từ tải dự kiến, không dò trên kết quả bay.
    Chia đều năng lượng khả dụng cho đoạn đỉnh. Khi lạnh, lấy điện áp theo
    nhiệt độ ngoài trời, chưa coi pin sẽ nóng lên. FC dự kiến chạy hết ở VTOL.
    """
    Q, pm, R = biet
    tu = BoDoi(p, soa)
    pin = BatteryPack(p, T_amb=isa(0., T - 15.)[0])
    pin.Q, pin.R25 = Q, R
    def chon(pha, muc):
        pin.soc = muc
        x = ke["P_load"][ke["phase"] == pha]
        # 🟡 Chọn dòng thấp nhất còn đủ năng lượng theo lịch tải trên mặt đất.
        # Mỗi đoạn bắt đầu với tụ đã nạp, giới hạn công suất ở điện áp thấp nhất.
        E = nang_luong(tu)*3600
        P = min(W, I_TU*tu.V_min) * p.sc.eta_dcdc
        lo, hi = 1.5, 7.  # 🔵 miền tìm của nc4.sc_dat
        while hi-lo > 0.0625:  # độ mịn NC4
            c = (hi+lo)/2
            i = c*p.bat.Q0
            doi = np.maximum(x - pm - i*pin.V_term(i), 0.)
            if doi.sum()*ke["dt"] <= E and doi.max() <= P:
                hi = c
            else:
                lo = c
        return hi
    return chon("cat_canh", pin.b.SOC0), chon("ha_canh", soc)
