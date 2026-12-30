"""Tổng hợp ghép cặp từ hiện vật GitHub Actions, không mô phỏng lại.
Mục tiêu và quy tắc bác bỏ ở qa_bbsp và qa_chuyen. Số liệu bay so trên tập
cùng đạt, xác suất hoàn thành so trên cả tập, tuyệt đối không bỏ ca trượt.
"""
import csv
import json
import os
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.stats import binomtest
from matplotlib import pyplot as plt
from qa_bbsp import CHINH, GIO, HAT, NHIET, TEN
from qa_chuyen import viec

OUT = Path("bao_cao")
OUT.mkdir(exist_ok=True)
D = defaultdict(dict)
CS = ("H2", "USD", "SOC", "U", "C", "FC", "pin", "Ucat", "Uha", "SOC_ha", "Ecat", "Eha", "Ethieu_s", "dSoA")
NG = ("HS","Cu","BB","Pha")
rng = np.random.default_rng(30122026)


def ghi(ten, ds):
    with (OUT/ten).open("w", encoding="utf8") as f:
        w = csv.DictWriter(f, fieldnames=ds[0].keys())
        w.writeheader()
        w.writerows(ds)


def doc():
    for a in range(len(TEN)):
        for g in GIO:
            f = Path(f"mau/{a}-{g}.csv")
            with f.open(encoding="utf8") as inp:
                for r in csv.DictReader(inp):
                    k = (int(r["tuoi"]), r["gio"], int(r["nhiet"]), int(r["hat"]), r["thu"])
                    assert k[:2] == (a,g) and r["ma"] not in D[k]
                    D[k][r["ma"]] = {t: x if t in ("gio","thu","ma","chuyen") else float(x) for t,x in r.items()}
            for k in viec(a,g):
                can = NG if k[-1]=="goc" else (("Tai","M0","M52","M100","Bu","Tumo","Tugia") if k[-1]=="khoi" else ("HS","BB","Pha"))
                assert set(D[k]) == set(can), k
    for k in list(D):
        if k[-1] == "khoi":
            D[k].update(D[k[:-1]+("goc",)])
        assert len({r["chuyen"] for r in D[k].values()}) == 1
        assert all(np.isfinite(r[c]) for r in D[k].values() for c in CS)
    print("Số dòng mô phỏng", sum(len(v)-(4 if k[-1]=="khoi" else 0) for k,v in D.items()))
    print("Số dòng ngoài giới hạn cổng", sum(r["loi_cong"]>0 for v in D.values() for r in v.values()))


def tom(x):
    if not len(x):
        return [None]*5
    return list(map(float, np.percentile(x,[5,25,50,75,95])))


def cap(ds, m, b, nhom, bien=None):
    # Ghép đúng hạt, nhiệt độ, nguồn và môi trường. Không xem mỗi giây là một mẫu.
    pairs = [(k,v[m],v[b]) for k,v in ds.items() if m in v and b in v]
    for c in bien or ("dat","cho","dat335","ve_nc6",*CS):
        if c=="ve_nc6" and nhom!="hong":
            continue
        full = c not in CS
        diff, cum = [], defaultdict(list)
        for k,x,y in pairs:
            if full or (x["dat"] and y["dat"]):
                d = x[c]-y[c]
                diff.append(d)
                # Một hạt tương ứng cả khối gồm các mức tuổi, gió và nhiệt.
                cum[k[3]].append(d)
        q = tom(diff)
        tt = dict(nhom=nhom, ma=m, moc=b, bien=c, tong=len(pairs), n=len(diff),
                  p05=q[0], p25=q[1], trung_vi=q[2], p75=q[3], p95=q[4],
                  so_cum=len(cum), hieu_tb=None, duoi95=None, tren95=None, p_dau=None)
        if cum:
            s = np.array([sum(z) for z in cum.values()])
            n = np.array([len(z) for z in cum.values()])
            j = rng.integers(len(n),size=(10000,len(n)))
            ci = np.percentile(s[j].sum(1)/n[j].sum(1),[2.5,97.5])
            nz = int(np.count_nonzero(s))
            tt.update(hieu_tb=float(np.mean(diff)),duoi95=float(ci[0]),tren95=float(ci[1]),
                      p_dau=float(binomtest(int((s>0).sum()),nz).pvalue) if nz else 1.)
        yield tt


def tong(ds, nhom):
    out = []
    for m in sorted({t for v in ds.values() for t in v}):
        a = [v[m] for v in ds.values() if m in v]
        x = [r for r in a if r["dat"]]
        out.append(dict(nhom=nhom,ma=m,n=len(a),dat=len(x),cho=sum(int(r["cho"]) for r in a),
                        cho_truot=sum(int(r["cho"] and not r["dat"]) for r in a),
                        dat335=sum(int(r["dat335"]) for r in a),ve=sum(int(r["ve_nc6"]) for r in a),
                        **{c:tom([r[c] for r in x])[2] for c in CS}))
    return out


def ve(goc):
    fig,ax = plt.subplots(2,2,figsize=(10,6),layout="constrained")
    mau = ["#252525","#987000","#2166ac","#b43a22"]
    for t,sub in enumerate(ax.flat):
        for m,c,nhan,dau in zip(NG,mau,["HS không tụ","HS + tụ cũ","BB SP 4C","BB SP theo pha"],["o","^","s","x"]):
            ds = [[v[m]["dat"] for k,v in goc.items() if k[0]==t and k[2]==n] for n in sorted(NHIET)]
            sub.plot(sorted(NHIET),[100*np.mean(x) for x in ds],color=c,marker=dau,
                     label=nhan,linestyle="--" if m in ("Cu","Pha") else "-")
        sub.set_title("("+chr(97+t)+") "+TEN[t],loc="left")
        sub.set_xticks(sorted(NHIET))
        sub.set_ylim(-5,105)
        sub.grid(alpha=.23)
        if t%2==0:
            sub.set_ylabel("Chuyến đạt (%)")
        if t>=2:
            sub.set_xlabel("Nhiệt độ (°C)")
    fig.legend(*ax[0,0].get_legend_handles_labels(),ncol=4,loc="outside upper center",frameon=False)
    for ext in ("png","svg"):
        fig.savefig(OUT/f"ti_le_dat.{ext}",dpi=300,bbox_inches="tight")
    # Bản xem nhanh để soát nhãn qua log khi chưa tải gói ZIP.
    from io import BytesIO
    import base64
    x = BytesIO()
    fig.savefig(x,format="png",dpi=96,bbox_inches="tight")
    chuoi = base64.b64encode(x.getvalue()).decode()
    for j in range(0,len(chuoi),2000):
        print("XEMNHANH",chuoi[j:j+2000])
    plt.close(fig)


def bo_sung():
    """Cùng tiêu chí ghép cặp cho ý 2 và ý 40, tháng kết thúc ghi riêng."""
    kq, lich, do = [],defaultdict(dict),defaultdict(dict)
    for T in NHIET:
        with open(f"bo_sung/lich{T}.csv",encoding="utf8") as f:
            for r in csv.DictReader(f):
                k = (0,r["gio"],T,int(r["hat"]),"lich")
                v = lich[k].setdefault(r["ma"],dict(lap=0,doi_fc=0,doi_pin=0,thang=0))
                for j in ("lap","doi_fc","doi_pin"):
                    v[j] += int(r[j])
                v["thang"] += int(r["dat"])
                v.update(USD=float(r["USD"]),H2=float(r["H2"]),dat=int(v["thang"]==60))
    assert len(lich)==len(NHIET)*len(GIO)*len(HAT)
    for T in (*NHIET,"tat_ca"):
        d = {k:v for k,v in lich.items() if k[2]==T or T=="tat_ca"}
        kq.extend(cap(d,"LinhHoat","HS","lich"+str(T),("dat","thang","USD","H2","doi_pin","doi_fc","lap")))
        for m in ("HS","LinhHoat"):
            a = [v[m] for v in d.values()]
            print("LICH",T,m,len(a),sum(r["dat"] for r in a),sum(r["lap"] for r in a),
                  sum(r["lap"]>0 for r in a),sum(r["doi_fc"] for r in a),sum(r["doi_pin"] for r in a))
    with open("bo_sung/do.csv",encoding="utf8") as f:
        for r in csv.DictReader(f):
            k=(int(r["tuoi"]),r["gio"],int(r["nhiet"]),int(r["hat"]),r["cam"])
            assert r["ma"] not in do[k]
            do[k][r["ma"]] = {t:float(r[t]) for t in ("cap_nhat","sai","dat","USD","H2","C","SOC","U","FC","pin")}
    assert len(do)==2*len(TEN)*len(GIO)*len(NHIET)*len(HAT)
    for cb in sorted({k[-1] for k in do}):
        d = {k:v for k,v in do.items() if k[-1]==cb}
        for m in ("HS","chung","doclap"):
            x = [v[m] for v in d.values()]
            print("DO",cb,m,len(x),sum(r["dat"] for r in x),sum(r["cap_nhat"] for r in x),np.median([r["sai"] for r in x]))
            if m!="HS":
                kq.extend(cap(d,m,"HS",cb,("dat","sai","USD","H2","C","SOC","U","FC","pin")))
    ghi("doi_chieu_bo_sung.csv",kq)
    for r in kq:
        if (r["nhom"]=="lichtat_ca" and r["bien"] in ("USD","dat")) or (r["ma"]!="LinhHoat" and r["bien"]=="dat"):
            print("THEM",json.dumps(r))


def main():
    doc()
    goc = {k:v for k,v in D.items() if k[-1]=="goc"}
    ds = {s:{k:v for k,v in D.items() if k[-1]==s} for s in sorted({k[-1] for k in D})}
    ds.update({f"tuoi{t}":{k:v for k,v in goc.items() if k[0]==t} for t in range(4)})
    for i,vals in [(1,GIO),(2,NHIET)]:
        ds.update({str(t):{k:v for k,v in goc.items() if k[i]==t} for t in vals})
    chia, bang = [], []
    for nhom,d in ds.items():
        bang.extend(tong(d,nhom))
        ca = [("BB","HS"),("Pha","BB"),("Pha","HS")]
        if "Cu" in next(iter(d.values())):
            ca += [("BB","Cu")]
        if nhom=="khoi":
            ca += [("BB","Tai"),("Tai","HS"),("BB","Bu"),("BB","M0"),("M52","BB"),("M100","BB"),("Tugia","Tumo")]
        for m,b in ca:
            chia.extend(cap(d,m,b,nhom))
    vo = {}
    with open("vo/vo.csv",encoding="utf8") as f:
        for r in csv.DictReader(f):
            k = (int(r["tuoi"]),r["gio"],int(r["nhiet"]),int(r["hat"]),"khoi")
            assert r["chuyen"] == D[k]["BB"]["chuyen"] and k not in vo
            vo[k] = {"BB":D[k]["BB"],"Vo":{c:float(z) for c,z in r.items() if c not in ("ma","gio","chuyen")}}
    assert set(vo)==set(ds["khoi"])
    for m in ("BB","Vo"):
        print("VO",m,len(vo),sum(v[m]["dat"] for v in vo.values()),next(iter(vo.values()))[m]["kg"])
    chia.extend(cap(vo,"Vo","BB","vo",("dat","cho","dat335",*CS[:9])))
    ghi("phan_vi_ghep_cap.csv",chia)
    ghi("theo_nhom.csv",bang)
    # Bảng chính dùng đúng cùng một tập đạt của cả bốn phương án.
    chung = [v for v in goc.values() if all(v[m]["dat"] for m in NG)]
    print("Đạt chung",len(chung))
    a = [dict(ma=m,n=len(chung),**{c:tom([v[m][c] for v in chung])[2] for c in CS}) for m in NG]
    ghi("cung_dat.csv",a)
    with (OUT/"bang_chinh.md").open("w",encoding="utf8") as f:
        print("## Kết quả chung theo chuyến",file=f)
        print(f"Trung vị trên {len(chung)} ca cả bốn phương án cùng đạt. Cột đạt tính trên mọi ca.",file=f)
        print("|Phương án|Đạt|H₂ (g)|USD|SOC min (%)|V/cell|Đỉnh (C)|FC (µV/cell)|Pin thô (%)|",file=f)
        print("|---|---:|---:|---:|---:|---:|---:|---:|---:|",file=f)
        for r,nhan in zip(a,("HS","HS + tụ cũ","BB SP 4C","BB SP theo pha")):
            n=sum(int(v[r["ma"]]["dat"]) for v in goc.values())
            dong = [format(r[c],fmt).replace(".",",") if r[c] is not None else "—"
                    for c,fmt in zip(CS,(".2f",".3f",".2f",".3f",".3f",".2f",".7f"))]
            print(f"|{nhan}|{n}/{len(goc)}|"+"|".join(dong)+"|",file=f)
    for line in (OUT/"bang_chinh.md").read_text(encoding="utf8").splitlines():
        print("BANG",line)
    for r in a:
        print("CUNG",json.dumps(r))
    for r in bang:
        if r["nhom"] in ("goc","hong","khoi","Hall","shunt","loc17","loc150","ha_lai","R20") or r["nhom"].startswith("tuoi"):
            print("DAT",*(r[c] for c in ("nhom","ma","dat","n","cho","cho_truot","dat335","ve")))
    for r in chia:
        if (r["nhom"]=="goc" and r["bien"] in ("C","USD","dat","U","H2")) or (r["nhom"] in ("khoi","vo") and r["bien"] in ("U","H2","dat")):
            print("CAP",json.dumps(r))
    ve(goc)
    for nhom in ("goc","khoi"):
        for ma in ("HS","Cu","BB","Pha","Tai","Bu","M0","M52","M100","Tumo","Tugia"):
            x = [v[ma] for v in ds[nhom].values() if ma in v]
            if x:
                print("DINH",nhom,ma,*(round(float(np.median([r[c] for r in x])),5)
                    for c in ("kg","Etran","Ecat","Eha","Ethieu_s","H2","Ucat","Uha")))
    bo_sung()
    (OUT/"nguon.txt").write_text("Lượt mô phỏng "+os.environ["LUOT"]+"\nMã tổng hợp "+os.environ["GITHUB_SHA"]+"\n",encoding="utf8")


if __name__=="__main__":
    main()
