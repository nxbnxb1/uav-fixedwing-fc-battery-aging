"""§2–4. Khí động, động học 3-DOF chất điểm và công suất yêu cầu."""
import math
from .params import G0
from .atmosphere import RHO0


def K_induced(p):
    """K = 1/(π e AR), 🟢 [We24] Eq. 4; [NS12]."""
    return 1.0 / (math.pi * p.aero.e * p.plat.AR)


def CD0_from_cruise(p):
    """🟡 §3: suy C_D0 từ công suất đẩy hành trình 690 W ở 21 m/s, MTOW, mực nước biển."""
    pl, a = p.plat, p.aero
    q = 0.5 * RHO0 * pl.V_cruise ** 2
    CL = pl.W / (q * pl.S)
    D = a.eta_cr * a.P_cruise_ref / pl.V_cruise
    return D / (q * pl.S) - K_induced(p) * CL ** 2


def quasi_static(p, V_a, rho, gamma=0.0, psi_dot=0.0, V_dot=0.0):
    """Chế độ chuẩn tĩnh (§2): cho (V_a, γ_a, ψ̇, V̇_a) → (T, C_L, φ).

    Giả thiết 🟡 α nhỏ: T sinα ≪ L và cosα ≈ 1 (không có số liệu C_Lα của Mugin).
    Từ γ̇ = 0: L cosφ = m g cosγ; L sinφ = m V ψ̇ cosγ  ⇒  tanφ = V ψ̇ / g.
    """
    pl = p.plat
    phi = math.atan2(V_a * psi_dot, G0)
    L = pl.W_tot * math.cos(gamma) / math.cos(phi)
    q = 0.5 * rho * V_a ** 2
    CL = L / (q * pl.S)
    CD = CD0_from_cruise(p) + K_induced(p) * CL ** 2
    D = q * pl.S * CD
    T = D + pl.W_tot * math.sin(gamma) + pl.m_tot * V_dot
    return T, CL, phi


def P_cruise(p, V_a=None, rho=RHO0, gamma=0.0, psi_dot=0.0, V_dot=0.0):
    """Công suất điện cho pusher: P = T·V_a/η_tot (🟡 G23 Eq. 9, thêm η_ESC vào η_tot). Trả về (P, C_L, φ)."""
    V_a = p.plat.V_cruise if V_a is None else V_a
    T, CL, phi = quasi_static(p, V_a, rho, gamma, psi_dot, V_dot)
    if CL > p.plat.CL_max:
        raise ValueError(f"C_L = {CL:.2f} vượt C_L,max = {p.plat.CL_max:.2f}")
    return max(T, 0.0) * V_a / p.aero.eta_cr, CL, phi


def P_vtol(p, TW, rho=RHO0):
    """🟢 Lý thuyết động lượng + FM ([R16]): P = P_hover·(T/W)^1,5·√(ρ₀/ρ); khối lượng thêm: ×(m_tot/m)^1,5."""
    return p.aero.P_hover * (p.plat.m_tot / p.plat.m) ** 1.5 * TW ** 1.5 * math.sqrt(RHO0 / rho)


def FM_eta(p):
    """🟡 Kiểm tra: FM·η_m,ESC = W^1,5/√(2ρ₀A) / P_hover ≈ 0,657."""
    pl = p.plat
    return pl.W ** 1.5 / math.sqrt(2 * RHO0 * pl.A_disk) / p.aero.P_hover


def rhs_3dof(p, state, T, CL, phi, rho, wind=(0.0, 0.0, 0.0)):
    """Vế phải đầy đủ của §2 (🟢 G23 Eq. 1–2; thêm gió nền theo tam giác vận tốc), dùng khi cần kiểm tra phản hồi gió.

    state = (x, y, h, V_a, γ_a, ψ); điều khiển (T, C_L, φ) với giả thiết α nhỏ như quasi_static.
    wind = (w_n, w_e, w_d) gió nền, m/s.
    """
    x, y, h, V, g, psi = state
    pl = p.plat
    q = 0.5 * rho * V ** 2
    L = q * pl.S * CL
    D = q * pl.S * (CD0_from_cruise(p) + K_induced(p) * CL ** 2)
    return (
        V * math.cos(g) * math.cos(psi) + wind[0],
        V * math.cos(g) * math.sin(psi) + wind[1],
        V * math.sin(g) - wind[2],
        (T - D - pl.W_tot * math.sin(g)) / pl.m_tot,
        (L * math.cos(phi) - pl.W_tot * math.cos(g)) / (pl.m_tot * V),
        L * math.sin(phi) / (pl.m_tot * V * math.cos(g)),
    )
