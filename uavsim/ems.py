"""EMS cơ sở để chạy thử mô hình. EMS nghiên cứu (có xét lão hoá) sẽ được thiết kế sau.

Các tham số ở đây là tham số điều khiển, không phải tham số mô hình: chúng sẽ được tối ưu hoặc thay thế
ở bước thiết kế EMS. Giới hạn tốc độ thay đổi công suất FC lấy theo [15] Eq. 25: ±1000 W/s cho FC 30 kW,
tức 3,33% công suất định mức mỗi giây (🟡 quy đổi tỉ lệ).
"""
from dataclasses import dataclass

RATE_FRAC = 1000.0 / 30000.0   # 🟡 [15] Eq. 25


@dataclass
class LoadFollowing:
    """FC bám tải (có giới hạn tốc độ), cộng thêm hiệu chỉnh SOC tỉ lệ; FC luôn bật ([15] §4.3.1)."""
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
