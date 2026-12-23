"""Giá và chi phí mỗi chuyến bay, dùng chung cho mọi nghiên cứu (giá có nguồn ở mo_hinh §8.3)."""
from .battery import LCODegradation

GIA_H2 = 35.47e-3          # USD/g, 🟢 giá trạm California (§8.3); 🔵 10–200 USD/kg
GIA_FC = 6000.0            # USD, 3 stack rời × 2.000; 🔵 1.500–8.745
GIA_PIN = 579.82 * 1.1     # USD một pack; 🔵 400–1.000
GIA_SC = 20 * 10.64        # USD, 20 cell BCAP0350, chưa gồm DC/DC
X_THAY = 1.7              # mức già (theo dV_EoL ở tải trung bình) mà một bộ FC được dùng tới lúc thay: hết vùng có số đo, theo mo_hinh §8.7; trước 23/12/2026 là 1,2
GIA_DIEN = 0.20            # USD/kWh, ⚪ giả thiết, 🔵 0,08–0,40; ảnh hưởng nhỏ


def q_tho(a):
    """% mất "thô" (trước điểm gãy) mà ở đó dung lượng đã mất S_EoL: phần hao mòn cả đời của một pack."""
    return a.S_EoL if a.S_EoL <= a.q_knee else a.q_knee + (a.S_EoL - a.q_knee) / a.m_knee


def pin_gia(p, s, q0=2.0):
    """% thô pin già thêm do sạc xả của một chuyến, tính ở giữa đời (phần chu kỳ đã có q0 %). Gồm cả lần sạc lại dưới đất."""
    d = LCODegradation(p)
    d.q_cyc = q0
    d.chu_ky((s["Ah_throughput"] + s["Ah_nap"]) / (2 * p.bat.Q0), p.bat.SOC0 - s["SOC_min"], s["T_eq_S_K"] - 273.15)
    return d.q_cyc - q0


def chi_phi_chuyen(p, s, doi_fc=None, gia=None):
    """USD mỗi chuyến, tách phần: H2, FC già thêm do chạy, pin già thêm do sạc xả, điện sạc lại. Phần già khi cất kho giống nhau giữa các cách nên không tính.

    doi_fc: µV/cell (mức ở tải trung bình) mà một bộ FC được dùng tới lúc thay; mặc định X_THAY × dV_EoL.
    """
    g = {"H2": GIA_H2, "FC": GIA_FC, "PIN": GIA_PIN, "DIEN": GIA_DIEN, **(gia or {})}
    doi = X_THAY * p.fca.dV_EoL if doi_fc is None else doi_fc
    c = {"H2": s["H2_g"] * g["H2"], "FC": s["fc_dV_uV"] / doi * g["FC"], "pin": pin_gia(p, s) / q_tho(p.bata) * g["PIN"],
         "dien": s["Ah_nap"] * 22.8 / 0.9 / 1000 * g["DIEN"]}
    c["tong"] = sum(c.values())
    return c
