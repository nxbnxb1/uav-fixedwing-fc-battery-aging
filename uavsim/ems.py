"""EMS cơ sở để chạy thử mô hình. EMS nghiên cứu (có xét lão hoá) sẽ được thiết kế sau.

Các tham số ở đây là tham số điều khiển, không phải tham số mô hình: chúng sẽ được tối ưu hoặc thay thế
ở bước thiết kế EMS. Giới hạn tốc độ thay đổi công suất FC lấy theo [14] Eq. 25: ±1000 W/s cho FC 30 kW,
tức 3,33% công suất định mức mỗi giây (🟡 quy đổi tỉ lệ).
"""
from dataclasses import dataclass

RATE_FRAC = 1000.0 / 30000.0   # 🟡 [14] Eq. 25


@dataclass
class LoadFollowing:
    """FC bám tải (có giới hạn tốc độ), cộng thêm hiệu chỉnh SOC tỉ lệ; FC luôn bật ([14] §4.3.1)."""
    K_soc: float = 0.0          # W/(đơn vị SOC) chia cho P định mức tổng; 0 = bám tải thuần
    SOC_ref: float = 0.6
    name: str = "bam_tai"

    def __call__(self, P_load, soc, P_prev, dt, P_rated_total, eta_dc):
        target = P_load / eta_dc + self.K_soc * (self.SOC_ref - soc) * P_rated_total
        dmax = RATE_FRAC * P_rated_total * dt
        return min(max(target, P_prev - dmax), P_prev + dmax)


@dataclass
class ConstantPower:
    """FC chạy công suất net cố định (kiểu thermostat luôn bật); pin gánh phần còn lại."""
    P_fc: float = 600.0
    name: str = "hang_so"

    def __call__(self, P_load, soc, P_prev, dt, P_rated_total, eta_dc):
        dmax = RATE_FRAC * P_rated_total * dt
        return min(max(self.P_fc, P_prev - dmax), P_prev + dmax)


@dataclass
class ChiaTai(LoadFollowing):
    """FC bám phần tải còn lại sau khi pin gánh đều P_pin (W trên bus) suốt chuyến.

    Hết phần pin được phép dùng (SOC ≤ SOC_giu) thì trở về bám tải thuần, để dành pin cho hạ cánh.
    P_pin chọn trước chuyến bay theo mức lão hoá, xem tim_P_pin.
    """
    P_pin: float = 0.0
    SOC_giu: float = 0.32       # 🟡 ngưỡng hạ cánh 0,30 ([Ku18]) cộng 0,02 cho pha hạ cánh
    tau: float = 0.0            # s, > 0: FC chỉ bám phần tải đổi chậm hơn tau, pin (và siêu tụ) gánh dao động nhanh
    sai_Q: float = 1.0          # dung lượng bộ quản lý pin tin là có / dung lượng thật; SOC đọc được tính từ số này
    lech_I: float = 0.0         # 1/h: lệch điểm 0 của cảm biến dòng / dung lượng tin là có; SOC đọc được trôi dần theo giờ bay
    hoi: bool = False           # True: pin xuống dưới SOC_giu thì FC phát dư để nạp lại (tối đa P_hoi), thay vì chỉ thôi gánh
    P_hoi: float = 220.0        # W
    het_suc: bool = False       # True: lúc cất cánh (tải > 2 lần định mức) FC phát hết sức, không trừ phần pin gánh (§8.20)
    ke_hoach: tuple = None      # (giờ kết thúc hành trình tính từ lúc khởi động, E pin Wh, trần W): tính lại mức gánh liên tục khi bay
    name: str = "chia_tai"

    def __post_init__(self):
        self._lp, self._t = None, 0.0

    def __call__(self, P_load, soc, P_prev, dt, P_rated_total, eta_dc):
        self._t += dt / 3600
        tai = P_load
        soc = 1 - (1 - soc) / self.sai_Q - self.lech_I * self._t
        if self.tau > 0:
            # chỉ lọc dao động quanh hành trình; tải lớn (cất, hạ cánh) đặt lại bộ lọc
            x = min(P_load, P_rated_total * eta_dc)
            self._lp = x if self._lp is None or P_load > 2 * P_rated_total else self._lp + (x - self._lp) * dt / (self.tau + dt)
            P_load = self._lp
        if self.het_suc and tai > 2 * P_rated_total:
            P_b = 0.0
        elif self.ke_hoach is not None:
            T_het, E, tran = self.ke_hoach
            P_b = min(max((soc - self.SOC_giu) * E / max(T_het - self._t, 0.1), -self.P_hoi), tran)
        elif self.hoi:
            x = (soc - self.SOC_giu) / 0.02
            P_b = self.P_pin * min(x, 1.0) if x > 0 else self.P_hoi * max(x, -1.0)
        else:
            P_b = self.P_pin if soc > self.SOC_giu else 0.0
        P = P_load - P_b
        return super().__call__(max(P, 0.0), soc, P_prev, dt, P_rated_total, eta_dc)


def tim_P_pin(chay, P_max=400.0, SOC_dich=0.33, n=9):
    """Tìm P_pin lớn nhất mà SOC thấp nhất của chuyến vẫn ≥ SOC_dich. chay(P_pin) trả về tóm tắt của run_mission."""
    lo, hi = 0.0, P_max
    if chay(hi)["SOC_min"] >= SOC_dich:
        return hi
    for _ in range(n):
        m = 0.5 * (lo + hi)
        lo, hi = (m, hi) if chay(m)["SOC_min"] >= SOC_dich else (lo, m)
    return lo
