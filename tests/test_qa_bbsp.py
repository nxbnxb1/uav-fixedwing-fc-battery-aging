"""Ràng buộc vật lý cho thí nghiệm độc lập, giữ nguyên mọi phép thử trên main."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"scripts"))
from qa_bbsp import BoDoi, I_TU, KG, W, cau_hinh, nang_luong


@pytest.mark.parametrize("soa", [0., 1.])
def test_hai_chieu(soa):
    p = cau_hinh("BB")
    assert p.plat.m_extra == pytest.approx(1.2 + KG)
    s = BoDoi(p, soa)
    assert nang_luong(s) > 0
    for lenh in (2*W, -2*W):
        for _ in range(25):
            u = s.V
            ra = s.step(lenh, 1., 288.15)
            assert abs(ra) <= W + 1e-6
            assert s.I_cell_max*p.sc.n_p <= I_TU + 1e-6
            assert ra*lenh >= 0
            assert s.V_min-1e-6 <= s.V <= s.sc.V_hold*s.sc.n_s + 1e-6
            assert ra <= (u*u-s.V*s.V)*s.C/2 + 1e-6
    assert s.V == pytest.approx(s.sc.V_hold*s.sc.n_s)


def test_moc():
    assert cau_hinh("HS").plat.m_extra == 0
    assert cau_hinh("Cu").sc.m_dcdc == 0.52
    assert not cau_hinh("Tai").sc.on
    assert cau_hinh("Tai").plat.m_extra == cau_hinh("BB").plat.m_extra
