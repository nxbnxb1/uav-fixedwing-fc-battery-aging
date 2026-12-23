"""Lấy số đo điện trở pin từ các hình vector của [Wg13] (Waag 2013, bài 33, doi:10.1016/j.apenergy.2012.09.030).

Cell Kokam SLPB100216216H dạng túi 40 Ah, NMC/graphite: A mới (42,5 Ah), B còn 40,0/42,4 Ah, C còn 38,0/42,4 Ah.
Hình trong PDF là hình vector nên đọc đúng toạ độ từng điểm, không phải ước bằng mắt. PDF không có trong repo (bản quyền): script chạy ở máy có papers/33.pdf,
    python scripts/rut_dien_tro_wg13.py papers/33.pdf      (cần pypdfium2)
Kết quả: ket_qua/dien_tro_pin_wg13.csv, chỉ gồm số đo. Dòng dương là xả.
"""
import csv
import ctypes
import os
import sys
import pypdfium2 as pdfium
import pypdfium2.raw as raw

# hình: (trang, khung trục trên trang (x0, x1, y0, y1), khoảng trục x, khoảng trục y, trục y log?)
KHUNG = {"8": (6, (143.66, 280.295, 377.508, 517.935), (-10, 40), (0.5, 4.0), False), "9": (7, (149.959, 288.258, 577.835, 719.972), (-10, 40), (0, 40), False),
         "10": (7, (113.361, 250.107, 369.395, 504.349), (-10, 40), (-1, 2), True), "11": (8, (100.72, 238.48, 590.78, 722.34), (0, 100), (0.9, 2.0), False),
         "17": (9, (150.546, 291.083, 594.03, 722.35), (-5, 5), (0, 7), False), "18": (9, (153.113, 294.265, 388.22, 517.1), (-5, 5), (2, 18), False),
         "19": (10, (146.426, 286.72, 594.285, 722.38), (-5, 5), (1, 3.5), False), "20": (10, (140.465, 281.617, 391.054, 519.935), (-5, 5), (5, 10), False)}
# các đường theo thứ tự vẽ: (cell, nhiệt độ hoặc None nếu là trục x, SOC hoặc None nếu là trục x)
DUONG = {"8": [(c, None, s) for c in "ABC" for s in (100, 50, 10)], "9": [(c, None, s) for c in "ABC" for s in (70, 10)], "10": [(c, None, s) for c in "ABC" for s in (70, 10)],
         "11": [(c, t, None) for c in "ABC" for t in (-10, 25)], "17": [("A", t, 50) for t in (0, 10, 25)], "18": [("C", t, 50) for t in (0, 10, 25)],
         "19": [("A", 10, s) for s in (100, 70, 30, 10)], "20": [("C", 10, s) for s in (100, 70, 30, 10)]}
LOAI = {"8": "r0", "9": "rd", "10": "rct", "11": "rd / rd(50%)", "17": "DCR 10 s", "18": "DCR 10 s", "19": "DCR 10 s", "20": "DCR 10 s"}


def duong(trang, k):
    """Các đường gấp khúc có màu nằm trọn trong khung k."""
    ra = []
    for o in trang.get_objects(max_depth=1):
        if o.type != 2:
            continue
        m, P = o.get_matrix(), []
        for i in range(raw.FPDFPath_CountSegments(o.raw)):
            x, y = ctypes.c_float(), ctypes.c_float()
            raw.FPDFPathSegment_GetPoint(raw.FPDFPath_GetPathSegment(o.raw, i), x, y)
            P.append((m.a * x.value + m.c * y.value + m.e, m.b * x.value + m.d * y.value + m.f))
        mau = [ctypes.c_uint() for _ in range(4)]
        raw.FPDFPageObj_GetStrokeColor(o.raw, *mau)
        mau, day, net = tuple(c.value for c in mau[:3]), ctypes.c_int(), ctypes.c_int()
        raw.FPDFPath_GetDrawMode(o.raw, day, net)
        xs, ys = [p[0] for p in P], [p[1] for p in P]
        if net.value and mau not in ((255, 255, 255), (35, 31, 32), (18, 18, 17)) and len(P) >= 5 and max(xs) - min(xs) > 20 and min(xs) >= k[0] - 0.6 and max(xs) <= k[1] + 0.6 \
                and min(ys) >= k[2] - 0.8 and max(ys) <= k[3] + 0.8:
            ra.append(P)
    return ra


def main():
    d, R = pdfium.PdfDocument(sys.argv[1]), []
    for h, (tr, k, X, Y, log) in KHUNG.items():
        L = duong(d[tr - 1], k)
        assert len(L) == len(DUONG[h]), (h, len(L))
        for (cell, T, soc), P in zip(DUONG[h], L):
            for x, y in sorted(P):
                u, v = X[0] + (x - k[0]) / (k[1] - k[0]) * (X[1] - X[0]), Y[0] + (y - k[2]) / (k[3] - k[2]) * (Y[1] - Y[0])
                v = 10 ** v if log else v
                if h == "9" and v > 39.9 or h == "10" and v < 0.101:              # chỗ đường bị khung cắt, không phải điểm đo
                    continue
                R.append([h, LOAI[h], cell, round(u) if T is None else T, round(u) if soc is None else soc, f"{-40 * u:.0f}" if h in ("17", "18", "19", "20") else "", f"{v:.3f}"])
    with open(os.path.join(os.path.dirname(__file__), "..", "ket_qua", "dien_tro_pin_wg13.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["hinh", "loai", "cell", "T_C", "SOC", "I_A", "gia_tri"])
        w.writerows(R)
    print(len(R), "điểm")


if __name__ == "__main__":
    main()
