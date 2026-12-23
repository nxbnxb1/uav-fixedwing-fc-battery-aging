"""Rút số liệu lão hoá pin LCO/graphite dạng túi từ hai bộ dữ liệu mở (không lưu dữ liệu gốc vào repo).

calce : CALCE Battery Accelerated Cycle Life Testing Data, 192 cell 3,36 Ah, 3,0–4,4 V, 24 điều kiện.
        https://calce.umd.edu/battery-accelerated-cycle-life-testing-data (trích dẫn: Diao, Saxena, Pecht 2019, JPS 435:226830)
polito: Politecnico di Torino, một cell LiPo LCO/graphite 22 Ah, 1C xả, C/2 sạc, 1125 chu kỳ, doi:10.5281/zenodo.14914172 (CC BY 4.0)
Chạy: python scripts/rut_du_lieu_pin.py calce|polito  → ket_qua/du_lieu_pin_*.csv
"""
import csv, io, os, re, subprocess, sys, time, urllib.request, zipfile
from concurrent.futures import ProcessPoolExecutor
import numpy as np
OUT = os.path.join(os.path.dirname(__file__), "..", "ket_qua")
UA = {"User-Agent": "Mozilla/5.0 (compatible; du-lieu-nghien-cuu)"}
GOC = "https://web.calce.umd.edu/batteries/data/accelerated/"


def tai(u, f):
    for lan in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=25) as r, open(f, "wb") as o:
                while (b := r.read(1 << 22)):
                    o.write(b)
            return
        except OSError as e:
            if getattr(e, "code", 0) == 404 or lan == 3:
                raise
            time.sleep(5)


def dien_tro(wb, ch):
    """(V nghỉ − V sau 100–140 s xả)/I ở lần xả cuối, mΩ. Gồm cả phần sụt OCV do xả ~2% nên chỉ dùng để so tăng/giảm."""
    try:
        s = [x for x in wb.sheet_names if re.match(rf"Channel_{ch}(_|$)", x)]
        d = [x for y in s for x in wb.get_sheet_by_name(y).to_python()[1:]]
        h = [str(x).strip() for x in wb.get_sheet_by_name(s[0]).to_python()[0]]
        a = np.array([[float(x[h.index(k)]) for k in ("Step_Time(s)", "Voltage(V)", "Current(A)")] for x in d if x[h.index("Current(A)")] != ""])
        k = [i for i in range(1, len(a)) if a[i, 2] < -0.5 and a[i - 1, 2] > -0.05]
        for i in k[::-1]:
            j = [m for m in range(i, min(i + 20, len(a))) if 100 <= a[m, 0] <= 140]
            if j and abs(a[i - 1, 2]) < 0.01 and a[i - 1, 1] > 4.2:
                return 1e3 * (a[i - 1, 1] - a[j[0], 1]) / -a[j[0], 2]
    except Exception:
        pass
    return np.nan


def doc(a):
    """Trả [(cell, chu kỳ, dung lượng xả Ah, điện áp xả trung bình V, sheet)] của một file xlsx."""
    f, ten = a
    from python_calamine import CalamineWorkbook
    kq = []
    try:
        wb = CalamineWorkbook.from_filelike(io.BytesIO(zipfile.ZipFile(f).read(ten)))
        info = [r for r in wb.get_sheet_by_name("Global_Info").to_python()]
        i0 = next(i for i, r in enumerate(info) if any(str(x).strip().startswith("Sample No") for x in r))
        h = [str(x).strip().rstrip(".") for x in info[i0]]
        cs, cc = h.index("Sample No"), h.index("Channel")
        m = re.search(r"/(\d+) ?[Cc]apacity/", ten)
        n = int(m[1]) if m else 0
        for r in info[i0 + 1:]:
            if not str(r[cs]).strip():
                continue
            cell = int(re.findall(r"\d+", str(r[cs]))[-1])
            ch = int(float(r[cc]))
            sh = [s for s in wb.sheet_names if s.startswith(f"Statistics_{ch}") and re.fullmatch(rf"Statistics_{ch}(_\d+)?", s)]
            q = []
            for s in sh:
                d = wb.get_sheet_by_name(s).to_python()
                hh = [str(x).strip() for x in d[0]]
                iq, ie = hh.index("Discharge_Capacity(Ah)"), hh.index("Discharge_Energy(Wh)")
                q += [(float(x[iq]), float(x[ie])) for x in d[1:] if x[iq] not in ("", None) and float(x[iq]) > 0.3]
            if q:
                Q, E = q[-1]                       # chu kỳ đo sau cùng (sau khi đã sạc bằng quy trình chuẩn)
                kq.append((cell, n, Q, E / Q, dien_tro(wb, ch)))
    except Exception as e:
        return [("LOI", ten, repr(e)[:150])]
    return kq


def calce():
    subprocess.run([sys.executable, "-m", "pip", "-q", "install", "python-calamine"], check=True)
    viec = []
    for t in ("Initial_Characterization_Data", "Peoriodical_Characterization_Data"):
        tai(GOC + t + ".zip", f"/tmp/{t}.zip")
        L = [i.filename for i in zipfile.ZipFile(f"/tmp/{t}.zip").infolist() if i.filename.lower().endswith("xlsx")]
        print(t, len(L), L[:3])
        viec += [(f"/tmp/{t}.zip", x) for x in L]
    with ProcessPoolExecutor() as ex:
        kq = [r for k in ex.map(doc, viec) for r in k]
    for r in [r for r in kq if r[0] == "LOI"][:15]:
        print(r)
    kq = sorted(r for r in kq if r[0] != "LOI")
    with open(os.path.join(OUT, "du_lieu_pin_calce.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["cell", "dieu_kien", "T_C", "C_xa", "C_cat_sac", "chu_ky", "Q_Ah", "V_xa_tb", "R_120s_mOhm"])
        for c, n, Q, V, Rx in kq:
            dk = (c - 1) // 8 + 1
            w.writerow([c, dk, (10, 25, 45, 60)[(dk - 1) // 6], (0.7, 1, 2)[((dk - 1) % 6) // 2],
                        (0.2, 0.025)[(dk - 1) % 2], n, f"{Q:.4f}", f"{V:.4f}", f"{Rx:.2f}"])
    print("số dòng", len(kq), "số cell", len({r[0] for r in kq}), "chu kỳ", sorted({r[1] for r in kq}))
    for dk in range(1, 25):
        s = {}
        for c, n, Q, V, _ in kq:
            if (c - 1) // 8 + 1 == dk:
                s.setdefault(n, []).append((Q, _))
        print(dk, " ".join(f"{n}:{np.median([x[0] for x in v]):.3f}/{np.nanmedian([x[1] for x in v]):.0f}({len(v)})" for n, v in sorted(s.items())))


def polito():
    import scipy.io as sio
    for t in ("HPPC", "Cycling"):
        tai(f"https://zenodo.org/api/records/14914172/files/Aging_Dataset_{t}.mat/content", f"/tmp/{t}.mat")
    D = sio.loadmat("/tmp/Cycling.mat")["D"]
    print("cột 5–7:", [[getattr(D[i, j], "shape", None) for j in range(D.shape[1])] for i in range(D.shape[0])])
    for i in range(D.shape[0]):
        for j in range(4, D.shape[1]):
            print(i, j, np.array(D[i, j]).ravel()[:60])
    rows = []
    for i in (0, 1):
        for k in range(D[i, 0].shape[0]):
            for q in range(D[i, 0].shape[1]):
                x = D[i, 0][k, q]
                if x.dtype.names is None:
                    continue
                g = lambda n: np.asarray(x[n][0, 0], float).ravel()
                I, V, t, T = g("I_EL"), g("V_batt"), g("Time"), g("T_batt")
                m = I > (5 if i == 0 else 0.8)
                dt = np.diff(t, append=t[-1])
                Q = np.sum(I[m] * dt[m]) / 3600
                rows.append([("1C", "C/20")[i], k, q, f"{Q:.3f}", f"{np.sum(I[m]*V[m]*dt[m])/3600/max(Q,1e-9):.4f}",
                             f"{V.max():.3f}", f"{V[m].min() if m.any() else np.nan:.3f}", f"{T.mean():.1f}", f"{T.max():.1f}", f"{I[m].mean() if m.any() else 0:.2f}"])
    with open(os.path.join(OUT, "du_lieu_pin_polito_dung_luong.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["toc_do", "rpt", "lan", "Q_Ah", "V_tb", "V_max", "V_min", "T_tb", "T_max", "I_tb"]); w.writerows(rows)
    for r in rows:
        if r[2] == 1 or r[0] == "C/20":
            print(*r)
    H = sio.loadmat("/tmp/HPPC.mat"); print([k for k in H if k[0] != "_"]); H = H["D_HPPC"]
    rr = []
    for a in range(H.shape[0]):
        for s in range(H.shape[1]):
            x = H[a, s]
            if x.dtype.names is None:
                continue
            g = lambda n: np.asarray(x[n][0, 0], float).ravel()
            I, V, t = g("I_EL"), g("V_batt"), g("Time")
            k = np.flatnonzero((I[1:] > 5) & (I[:-1] <= 5))
            if not len(k):
                continue
            k = k[0]; V0 = V[max(k - 5, 0):k + 1].mean(); t0 = t[k]
            def R(d):
                j = np.searchsorted(t, t0 + d)
                return (V0 - V[j:j + 3].mean()) / I[j:j + 3].mean() * 1e3 if j < len(t) - 3 and I[j] > 5 else np.nan
            e = np.flatnonzero((I[k + 1:] < 5)); dur = t[k + 1 + e[0]] - t0 if len(e) else np.nan
            rr.append([a, s, f"{V0:.4f}", f"{I[k+5:k+10].mean():.1f}", f"{dur:.1f}", f"{R(0.1):.3f}", f"{R(1):.3f}", f"{R(9):.3f}"])
    with open(os.path.join(OUT, "du_lieu_pin_polito_dien_tro.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["rpt_B", "muc_soc", "V0", "I_A", "keo_dai_s", "R_0_1s_mOhm", "R_1s_mOhm", "R_9s_mOhm"]); w.writerows(rr)
    for r in rr:
        if r[1] in (1, 4, 7): print(*r)


def doc_pln(a):
    """Dung lượng cell PLN sau cất kho: [(cell, ngày, Q)]. Ánh xạ kênh → cell nằm trong ô Comments của sheet Info."""
    f, ten = a
    from python_calamine import CalamineWorkbook
    kq = []
    try:
        wb = CalamineWorkbook.from_filelike(io.BytesIO(zipfile.ZipFile(f).read(ten)))
        txt = " ".join(str(x) for r in wb.get_sheet_by_name("Info").to_python() for x in r if "PLN" in str(x) and "Ch" in str(x))
        mp = {int(c): int(p) for c, p in re.findall(r"[Cc][Hh]\s*-?\s*(\d+)\s*[:,]?\s*PLN\s*[-_]?\s*(\d+)", txt)}
        for s in wb.sheet_names:
            m = re.match(r"Channel_1-0*(\d+)", s)
            if not m:
                continue
            d = wb.get_sheet_by_name(s).to_python()
            h = [str(x).strip() for x in d[0]]
            iq, idt, ic = h.index("Discharge_Capacity(Ah)"), h.index("Date_Time"), h.index("Cycle_Index")
            q = {}
            for r in d[1:]:
                if isinstance(r[iq], float):
                    q[r[ic]] = max(q.get(r[ic], 0), r[iq])
            kq.append((mp.get(int(m[1]), -1), str(d[1][idt])[:10], [round(v, 4) for v in q.values()], ten))
    except Exception as e:
        return [("LOI", ten, repr(e)[:150])]
    return kq


def pln():
    subprocess.run([sys.executable, "-m", "pip", "-q", "install", "python-calamine"], check=True)
    from python_calamine import CalamineWorkbook
    from concurrent.futures import ThreadPoolExecutor
    import urllib.parse
    G = "https://web.calce.umd.edu/batteries/data/"
    F = {"idx": "pln/PLN_Number_SOC_Temp_StoragePeriod.zip", "q0": "pln/Capacity Characterization_Initialization.zip",
         "z0": "pln/Impedance Characterization_Initialization.zip"}
    F.update({f"q{T}": f"pln/Capacity_{T}C.zip" for T in (-40, -5, 25, 50)})
    F.update({f"z{T}": f"pln/Impedance_{T}C.zip" for T in (-40, -5, 25, 50)})
    F["q25"] = "pln/Capacity_25C.zip"

    def lay(k):
        for u in (F[k],):
            try:
                tai(G + urllib.parse.quote(u), f"/tmp/{k}.zip")
                return k
            except Exception as e:
                print(k, u, e)
    ok = [k for k in ThreadPoolExecutor(2).map(lay, F) if k]
    z = zipfile.ZipFile("/tmp/idx.zip")
    d = CalamineWorkbook.from_filelike(io.BytesIO(z.read(z.namelist()[0]))).get_sheet_by_name("Sheet1").to_python()
    idx = {int(r[0]): r[1:6] for r in d[1:] if isinstance(r[0], float)}
    viec = [(k, f"/tmp/{k}.zip", x) for k in ok if k[0] == "q" for x in zipfile.ZipFile(f"/tmp/{k}.zip").namelist() if x.lower().endswith(("xls", "xlsx"))]
    with ProcessPoolExecutor() as ex:
        kq = list(ex.map(doc_pln, [v[1:] for v in viec]))
    rows = []
    for v, k in zip(viec, kq):
        for r in k:
            if r[0] == "LOI":
                print(r)
                continue
            i = idx.get(r[0], ["?"] * 5)
            rows.append(["Q", v[0][1:], r[0], i[0], i[1], i[2], r[1], max(r[2], default=0), i[3], v[2].split("/")[-1]])
    for k in ok:
        if k[0] != "z":
            continue
        zz = zipfile.ZipFile(f"/tmp/{k}.zip")
        for x in zz.namelist():
            m = re.search(r"PLN[_ -]?(\d+)", x.split("/")[-1])
            if not x.lower().endswith("csv") or not m:
                continue
            try:
                a = np.array([[float(y) for y in l.split(",")[:2]] for l in zz.read(x).decode("latin1").splitlines() if l.count(",") >= 2 and re.match(r"\s*[\d.]", l)])
                R1 = np.interp(1.0, a[:, 0], a[:, 1])
            except Exception as e:
                print("loi", x, e)
                continue
            i = idx.get(int(m[1]), ["?"] * 5)
            rows.append(["R", k[1:], int(m[1]), i[0], i[1], i[2], x.split("/")[-1][:10], round(R1 * 1e3, 3), "", "/".join(x.split("/")[1:])])
    with open(os.path.join(OUT, "du_lieu_pin_calce_cat_kho.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["loai", "lo_do", "cell", "SOC", "T_C", "chu_ky_do", "ngay", "gia_tri", "Q0_bang", "file"]); w.writerows(rows)
    print(len(rows), "dòng; cell không rõ:", sum(r[2] == -1 for r in rows))
    for r in rows[::25]:
        print(r)


PL = ["0-60_HalfC", "40-60_HalfC", "40-60_2C", "0-100_HalfC", "0-100_2C", "20-80_2C", "40-100_HalfC", "20-80_HalfC"]


def doc_pl(a):
    """Một cell PL: [(điều kiện, cell, chu kỳ riêng phần, Ah xả luỹ kế, dung lượng đo ở phép thử đầy, thao tác, ngày)]."""
    import warnings
    warnings.filterwarnings("ignore")
    import matio
    dk, f, ten = a
    g = f"/tmp/{dk}_{os.path.basename(ten)}"
    open(g, "wb").write(zipfile.ZipFile(f).read(ten))
    kq, N, Ah = [], 0, 0.0
    try:
        d = matio.load_from_mat(g)
        v = np.asarray(next(x for k, x in d.items() if k[0] != "_"), object)
        for r in v[1:]:
            op = str(np.asarray(r[0], object).ravel()[0])
            ngay = str(np.asarray(r[1], object).ravel()[0])
            t = r[2]
            pr = getattr(t, "properties", None)
            if pr is None:
                m = re.match(r"(\d+)", op)
                N += int(m[1]) if m else 0
                kq.append((dk, ten.split("/")[-1][:-4], N, Ah, np.nan, op, ngay))
                continue
            pr = pr if isinstance(pr, dict) else np.asarray(pr).ravel()[0]
            C = [np.asarray(x, float).ravel() for x in np.asarray(pr["data"], object).ravel()]
            step, cyc, I, V, Qd = C[2], C[3], C[4], C[5], C[7]
            # mỗi đoạn xả liên tục: Ah là phần tăng của Qd
            dq = np.diff(Qd, prepend=Qd[0]); dq[dq < 0] = 0
            seg = np.cumsum((I > -0.01).astype(int))
            xa = I <= -0.01
            tong = dq[xa].sum()
            b = np.bincount(seg[xa], dq[xa]) if xa.any() else np.array([0.0])
            # phép đo dung lượng đầy: đoạn xả dài nhất kết thúc ở ≤ 2,80 V
            Vm = np.full(len(b), 9.0); np.minimum.at(Vm, seg[xa], V[xa])
            Vx = np.zeros(len(b)); np.maximum.at(Vx, seg[xa], V[xa])
            ok = (Vm < 2.80) & (Vx > 4.0)
            kq.append((dk, ten.split("/")[-1][:-4], N, Ah, b[ok].max() if ok.any() else np.nan, op, ngay))
            m = re.match(r"(\d+)", op)
            N += int(m[1]) if m else 1
            Ah += tong
    except Exception as e:
        kq.append(("LOI", ten, repr(e)[:200], 0, 0, 0, 0))
    return kq


def pl():
    """PL: sạc xả nông, 25 °C, cell 1,5 Ah, 4,2 V. File .mat chứa bảng MATLAB nên cần thư viện mat-io."""
    from concurrent.futures import ThreadPoolExecutor
    subprocess.run([sys.executable, "-m", "pip", "-q", "install", "mat-io"], check=True)
    list(ThreadPoolExecutor(8).map(lambda k: tai(f"https://web.calce.umd.edu/batteries/data/pl/SOC_{k}.zip", f"/tmp/{k}.zip"), PL))
    viec = [(k, f"/tmp/{k}.zip", x) for k in PL for x in zipfile.ZipFile(f"/tmp/{k}.zip").namelist() if x.endswith("mat")]
    with ProcessPoolExecutor() as ex:
        kq = [r for k in ex.map(doc_pl, viec) for r in k]
    with open(os.path.join(OUT, "du_lieu_pin_calce_xa_nong.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["SOC_dong", "cell", "chu_ky_truoc", "Ah_xa_truoc", "Q_do_Ah", "thao_tac", "ngay"])
        w.writerows([(*r[:3], *(f"{x:.4f}" if isinstance(x, float) else x for x in r[3:5]), *r[5:]) for r in kq])
    for r in kq:
        print(*r, sep=" | ")


if __name__ == "__main__":
    {"calce": calce, "polito": polito, "pln": pln, "pl": pl}[sys.argv[1]]()
