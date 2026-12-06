import sys, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
out=sys.argv[1]
d=[ # label, T(°C), sigma, t+, type
("PVDF/COF/Pyr13FSI (JACS) – quasi-solide",25,2.2e-3,0.79,"q"),
("PVDF-CTFE-g-PPEGMA (CJPS)",30,7.0e-5,None,"s"),
("PVDF-CTFE-g-PPEGMA (CJPS)",60,4.2e-4,0.37,"s"),
("PEO/LiTFSI + QTBP (IECR)",60,7.83e-5,0.57,"s"),
("ANF/PEO/LiTFSI (Sci. China Mater.)",60,2.721e-4,0.75,"s")]
col={"PVDF/COF/Pyr13FSI (JACS) – quasi-solide":"#d62728","PVDF-CTFE-g-PPEGMA (CJPS)":"#1f77b4","PEO/LiTFSI + QTBP (IECR)":"#2ca02c","ANF/PEO/LiTFSI (Sci. China Mater.)":"#9467bd"}
fig,(a,b)=plt.subplots(1,2,figsize=(11,5))
seen=set()
for l,T,s,t,k in d:
    a.scatter(1000/(T+273.15),s,color=col[l],marker="s" if k=="q" else "o",s=55,label=None if l in seen else l,zorder=3); seen.add(l)
g=[x for x in d if x[0].startswith("PVDF-CTFE")]
a.plot([1000/(x[1]+273.15) for x in g],[x[2] for x in g],color=col[g[0][0]],ls="--",lw=1)
a.set_yscale("log"); a.set_xlabel("1000/T (K$^{-1}$)"); a.set_ylabel("σ (S cm$^{-1}$)")
sec=a.secondary_xaxis("top",functions=(lambda x:1000/np.maximum(x,1e-6)-273.15,lambda T:1000/(T+273.15))); sec.set_xlabel("T (°C)")
a.axhline(1e-4,color="grey",lw=.8,ls=":"); a.text(3.33,1.15e-4,"10$^{-4}$ S cm$^{-1}$",fontsize=8,color="grey")
a.set_title("A. Conductivité ionique (valeurs des résumés)",fontsize=10); a.legend(fontsize=7,loc="upper center",bbox_to_anchor=(0.5,-0.16),ncol=2)
for l,T,s,t,k in d:
    if t is None: continue
    b.scatter(s,t,color=col[l],marker="s" if k=="q" else "o",s=55,zorder=3)
    b.annotate(f"{T} °C",(s,t),textcoords="offset points",xytext=(6,4),fontsize=8)
xs=np.logspace(-5,-2,100)
for c in (1e-5,1e-4,1e-3):
    b.plot(xs,c/xs,color="grey",lw=.7,ls=":"); 
    x,y=(c/0.9*1.08,0.9) if c/0.9>3e-5 else (3.3e-3,c/3.3e-3+0.02)
    b.text(x,y,f"t⁺σ = 10$^{{{int(np.log10(c))}}}$",fontsize=7,color="grey")
b.set_xscale("log"); b.set_xlim(3e-5,5e-3); b.set_ylim(0,1); b.set_xlabel("σ (S cm$^{-1}$)"); b.set_ylabel("t$_{Li^+}$ (méthode non précisée)")
b.set_title("B. Carte t⁺ – σ (■ quasi-solide, ● SPE)",fontsize=10)
fig.text(0.01,0.005,"Source : valeurs extraites des résumés (DOI dans la synthèse). Conditions de mesure non homogènes ; isolignes t⁺σ calculées.",fontsize=7,color="#555")
fig.tight_layout(rect=(0,0.03,1,1)); fig.savefig(f"{out}/graph_sigma_tplus.png",dpi=120,facecolor="white")
print("ok")
