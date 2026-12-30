"""Các cách chia tải giữa fuel cell và pin (EMS), mo_hinh §5.5.

Cách so sánh chuẩn : LoadFollowing (bám tải), ConstantPower, HangSo (công suất không đổi, chỉnh lại theo giờ), NguongTre (hai mức có trễ), AECMS.
Cách nghiên cứu    : ChiaTai, tức "FC êm" (E), mức gánh tính theo chuyến (E*), tính lại khi bay (E*v).
Giới hạn tốc độ đổi công suất FC mặc định theo [14] Eq. 25: ±1000 W/s cho FC 30 kW, tức 3,33% công suất định mức mỗi giây
(🟡 quy đổi tỉ lệ; 🔵 nhân 0,1–10 trong nghiên cứu độ nhạy, vì chưa có nguồn cho stack hở catốt 300 W).
sim gọi reset() đầu mỗi chuyến và truyền pha bay, công suất lớn nhất hiện tại của FC.
"""
import math
from dataclasses import dataclass
import numpy as np

# Phần công suất định mức mỗi giây mà FC được phép tăng giảm: 🟢 hãng cho tăng tối đa 25 W/s mỗi stack 300 W [40, 2022, §3.3]. Trước v1.3 lấy 1000 W/s của hệ 30 kW trên xe ([14] Eq. 25), tức 3,33%
RATE_FRAC = 25.0 / 300.0
VTOL = ("khoi_dong", "cat_canh", "hover", "chuyen_tiep", "chuyen_ve", "ha_canh")


@dataclass
class LoadFollowing:
    """FC bám tải (có giới hạn tốc độ), cộng thêm hiệu chỉnh SOC tỉ lệ; FC luôn bật ([14] §4.3.1)."""
    K_soc: float = 0.0          # W/(đơn vị SOC) chia cho P định mức tổng; 0 = bám tải thuần
    SOC_ref: float = 0.6
    toc_do: float = RATE_FRAC   # phần công suất định mức mỗi giây
    name: str = "bam_tai"

    def reset(self):
        pass

    def _gioi_han(self, dich, P_prev, dt, P_rated_total):
        d = self.toc_do * P_rated_total * dt
        return min(max(dich, P_prev - d), P_prev + d)

    def __call__(self, P_load, soc, P_prev, dt, P_rated_total, eta_dc, pha=None, P_max=None):
        return self._gioi_han(P_load / eta_dc + self.K_soc * (self.SOC_ref - soc) * P_rated_total, P_prev, dt, P_rated_total)


@dataclass
class ConstantPower(LoadFollowing):
    """FC chạy công suất net cố định; pin gánh phần còn lại."""
    P_fc: float = 600.0
    name: str = "hang_so"

    def __call__(self, P_load, soc, P_prev, dt, P_rated_total, eta_dc, pha=None, P_max=None):
        return self._gioi_han(self.P_fc, P_prev, dt, P_rated_total)


@dataclass
class ChiaTai(LoadFollowing):
    """FC bám phần tải còn lại sau khi pin gánh đều P_pin (W trên bus).

    Hết phần pin được phép dùng (SOC ≤ SOC_giu): hoi = False thì thôi gánh; hoi = True thì FC phát dư để nạp lại.
    Các pha thẳng đứng (VTOL): FC phát hết sức nếu het_suc, nếu không thì bám tải trừ phần pin gánh; bộ lọc bắt đầu lại khi vào hành trình.
    """
    P_pin: float = 0.0
    SOC_giu: float = 0.32
    tau: float = 0.0            # s, > 0: FC chỉ bám phần tải đổi chậm hơn tau, pin (và siêu tụ) gánh dao động nhanh
    sai_Q: float = 1.0          # dung lượng bộ quản lý pin tin là có / dung lượng thật; SOC đọc được tính từ số này
    lech_I: float = 0.0         # 1/h: lệch điểm 0 của cảm biến dòng / dung lượng tin là có; SOC đọc được trôi dần theo giờ bay
    hoi: bool = False
    P_hoi: float = 220.0        # W
    het_suc: bool = True
    ke_hoach: tuple = None      # (giờ kết thúc hành trình tính từ lúc khởi động, E pin Wh, trần W): tính lại mức gánh liên tục khi bay
    name: str = "chia_tai"

    def __post_init__(self):
        self.reset()

    def reset(self):
        self._lp, self._t = None, 0.0

    def _soc_doc(self, soc, dt):
        """SOC mà bộ điều khiển đọc được."""
        self._t += dt / 3600
        return 1 - (1 - soc) / self.sai_Q - self.lech_I * self._t

    def __call__(self, P_load, soc, P_prev, dt, P_rated_total, eta_dc, pha=None, P_max=None):
        soc = self._soc_doc(soc, dt)
        vtol = pha in VTOL if pha is not None else P_load > 2 * P_rated_total
        if vtol:
            self._lp = None
            if self.het_suc:
                return self._gioi_han(P_load / eta_dc, P_prev, dt, P_rated_total)
        elif self.tau > 0:
            # không cắt đầu vào ở công suất định mức: cắt một phía làm trung bình lọc thấp hơn trung bình tải khi gió giật (lỗi trước v1.0)
            self._lp = P_load if self._lp is None else self._lp + (P_load - self._lp) * dt / (self.tau + dt)
            P_load = self._lp
        if self.ke_hoach is not None:
            T_het, E, tran = self.ke_hoach
            P_b = min(max((soc - self.SOC_giu) * E / max(T_het - self._t, 0.1), -self.P_hoi), tran)
        elif self.hoi:
            x = (soc - self.SOC_giu) / 0.02
            P_b = self.P_pin * min(x, 1.0) if x > 0 else self.P_hoi * max(x, -1.0)
        else:
            P_b = self.P_pin if soc > self.SOC_giu else 0.0
        return self._gioi_han(max(P_load - P_b, 0.0) / eta_dc, P_prev, dt, P_rated_total)


@dataclass
class HangSo(ChiaTai):
    """FC giữ công suất không đổi khi hành trình, chỉnh lại mỗi chu_ky giây từ tải trung bình vừa bay, SOC và thời gian còn lại; lần cuối khi còn `cuoi` giây."""
    chu_ky: float = 1800.0
    cuoi: float = 600.0         # s; 0 = không có lần chỉnh cuối này
    chinh_tiep: bool = True     # quá giờ dự kiến mà vẫn đang hành trình thì chỉnh tiếp mỗi 10 phút; False chỉ để thử xem bỏ đi thì sao
    P_tb: float = 700.0         # W, tải hành trình dự kiến dùng cho chu kỳ đầu
    # True: giữ mức đó cả khi cất và hạ cánh, pin gánh hết đỉnh tải: ít đổi tải nhất nhưng điện áp pin thấp hơn. Nếu tới lúc hạ cánh mà pin hụt hơn 2 điểm % so với kế hoạch thì FC vẫn phát hết sức
    deu_ca_vtol: bool = False
    het_suc_ha: bool = False    # chỉ có nghĩa khi deu_ca_vtol: FC phát hết sức riêng lúc hạ cánh (điện áp dự kiến tính lại sau khi cất cánh thấp quá)
    name: str = "hang_so_chinh_lai"

    def reset(self):
        super().reset()
        self._dat, self._tong, self._n, self._ke, self._het = None, 0.0, 0, 0.0, None

    def __call__(self, P_load, soc, P_prev, dt, P_rated_total, eta_dc, pha=None, P_max=None):
        soc = self._soc_doc(soc, dt)
        if pha in VTOL:
            if self._dat is not None and self._het is None:                    # bắt đầu hạ cánh
                self._het = self.het_suc_ha or soc < self.SOC_giu - 0.02
            if not self.deu_ca_vtol or self._het:
                return self._gioi_han(P_load / eta_dc, P_prev, dt, P_rated_total)
            T_het, E, tran = self.ke_hoach
            truoc = max(self.P_tb - min((0.95 - self.SOC_giu) * E / T_het, tran), 0.0) / eta_dc          # trước khi vào hành trình: mức dự kiến
            return self._gioi_han(truoc if self._dat is None else self._dat, P_prev, dt, P_rated_total)
        self._tong += P_load
        self._n += 1
        T_het, E, tran = self.ke_hoach
        con = 3600 * (T_het - self._t)                                         # s còn lại theo kế hoạch
        # còn dưới 1 phút thì thôi chỉnh (chỉ thêm một lần đổi tải ngay trước khi hạ cánh); quá giờ mà vẫn đang hành trình thì phải chỉnh tiếp, nếu không pin cạn quá mức chừa
        if self._dat is None or self._t >= self._ke and (con > 60 or self.chinh_tiep and con < -60 and pha in (None, "hanh_trinh")):
            tb = self.P_tb if self._n * dt < 300.0 else self._tong / self._n             # chưa đủ 5 phút số đo thì dùng tải dự kiến
            P_b = min(max((soc - self.SOC_giu) * E / max(T_het - self._t, 1 / 6), -self.P_hoi), tran)
            self._dat, self._tong, self._n = max(tb - P_b, 0.0) / eta_dc, 0.0, 0
            if con > self.cuoi + 60 and self.cuoi > 0:
                self._ke = min(self._t + self.chu_ky / 3600, T_het - self.cuoi / 3600)
            elif con > 60:
                self._ke = min(self._t + self.chu_ky / 3600, T_het + 1 / 60)
            else:                                                              # quá giờ: chỉnh mỗi 10 phút
                self._ke = self._t + 1 / 6
        return self._gioi_han(self._dat, P_prev, dt, P_rated_total)


@dataclass
class NguongTre(ChiaTai):
    """Hai mức công suất có trễ: FC chạy mức cao khi SOC thấp hơn đường SOC dự kiến, mức thấp khi cao hơn (đường thẳng từ lúc vào hành trình tới SOC_giu)."""
    tre: float = 0.02
    muc: tuple = (300.0, 850.0)     # W trên bus
    name: str = "nguong_tre"

    def reset(self):
        super().reset()
        self._dau, self._cao = None, False

    def __call__(self, P_load, soc, P_prev, dt, P_rated_total, eta_dc, pha=None, P_max=None):
        soc = self._soc_doc(soc, dt)
        if pha in VTOL:
            return self._gioi_han(P_load / eta_dc, P_prev, dt, P_rated_total)
        if self._dau is None:
            self._dau = (self._t, soc)
        T_het = self.ke_hoach[0]
        x = min(max((self._t - self._dau[0]) / max(T_het - self._dau[0], 1e-3), 0.0), 1.0)
        ref = self._dau[1] + (self.SOC_giu - self._dau[1]) * x
        if soc < ref - self.tre:
            self._cao = True
        elif soc > ref + self.tre:
            self._cao = False
        return self._gioi_han(self.muc[1 if self._cao else 0] / eta_dc, P_prev, dt, P_rated_total)


@dataclass
class AECMS(ChiaTai):
    """ECMS thích nghi: mỗi giây chọn công suất FC làm nhỏ nhất H2 + s·(năng lượng pin) + phạt đổi tải; s chỉnh theo đường SOC dự kiến.

    duong_H2: (P net của cả cụm W, g/s) ở mức già hiện tại; phat: USD mỗi W đổi công suất của cả cụm; gia_H2: USD/g.
    """
    duong_H2: tuple = None
    phat: float = 0.0
    gia_H2: float = 35.47e-3
    s0: float = 0.07                # g H2 cho mỗi Wh pin: điểm đầu, đặt bằng độ dốc đường H2 ở công suất FC dự kiến
    kp: float = 0.5                 # g/Wh cho mỗi đơn vị lệch SOC
    ki: float = 1.0                 # g/Wh/h
    chan_troi: float = 300.0        # s: phạt đổi tải chia cho khoảng thời gian này, vì lợi H2 cộng theo từng giây còn hao mòn do đổi tải chỉ tính một lần
    name: str = "aecms"

    def reset(self):
        super().reset()
        self._dau, self._tich = None, 0.0

    def __call__(self, P_load, soc, P_prev, dt, P_rated_total, eta_dc, pha=None, P_max=None):
        soc = self._soc_doc(soc, dt)
        if pha in VTOL:
            return self._gioi_han(P_load / eta_dc, P_prev, dt, P_rated_total)
        if self._dau is None:
            self._dau = (self._t, soc)
        x = min(max((self._t - self._dau[0]) / max(self.ke_hoach[0] - self._dau[0], 1e-3), 0.0), 1.0)
        e = self._dau[1] + (self.SOC_giu - self._dau[1]) * x - soc
        self._tich += e * dt / 3600
        s = max(self.s0 + self.kp * e + self.ki * self._tich, 0.0)
        P, h = self.duong_H2
        J = self.gia_H2 * h * dt + self.gia_H2 * s * (P_load - eta_dc * P) * dt / 3600 + self.phat * dt / self.chan_troi * np.abs(P - P_prev)
        return self._gioi_han(float(P[int(np.argmin(J))]), P_prev, dt, P_rated_total)


def tim_P_pin(chay, P_max=400.0, dat=lambda r: r["SOC_min"] >= 0.33, n=9):
    """P_pin lớn nhất mà chuyến vẫn đạt. chay(P_pin) trả tóm tắt của run_mission; không mức nào đạt thì trả None."""
    if not dat(chay(0.0)):
        return None
    lo, hi = 0.0, P_max
    if dat(chay(hi)):
        return hi
    for _ in range(n):
        m = 0.5 * (lo + hi)
        lo, hi = (m, hi) if dat(chay(m)) else (lo, m)
    return lo
