import sys, os
from rdkit import Chem
from rdkit.Chem import Draw, AllChem
from rdkit.Chem.Draw import rdMolDraw2D
out=sys.argv[1]; os.makedirs(out,exist_ok=True)
import io, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from PIL import Image
def grid(name, items, per_row=3, size=(300,220)):
    n=len(items); cols=min(per_row,n); rows=(n+cols-1)//cols
    fig,axs=plt.subplots(rows,cols,figsize=(cols*size[0]/100,rows*(size[1]+30)/100),squeeze=False)
    for ax in axs.flat: ax.axis("off")
    for ax,(smi,lab) in zip(axs.flat,items):
        m=Chem.MolFromSmiles(smi); assert m, smi
        ax.imshow(Draw.MolToImage(m,size=size)); ax.set_title(lab,fontsize=9)
    fig.tight_layout(); fig.savefig(f"{out}/{name}.png",dpi=110,facecolor="white"); plt.close(fig)
def rxn(name, smarts, size=(900,260)):
    r=AllChem.ReactionFromSmarts(smarts,useSmiles=True)
    d=rdMolDraw2D.MolDraw2DCairo(*size); d.DrawReaction(r); d.FinishDrawing()
    open(f"{out}/{name}.png","wb").write(d.GetDrawingText())
LiTFSI=("[Li+].FC(F)(F)S(=O)(=O)[N-]S(=O)(=O)C(F)(F)F","LiTFSI")
grid("jacs_pvdf", [("*C(F)(F)C*","PVDF (unité)"),LiTFSI,("C[N+]1(CCC)CCCC1.FS(=O)(=O)[N-]S(=O)(=O)F","Pyr13FSI"),("CN(C)C=O","DMF résiduel")],per_row=4,size=(260,200))
grid("cjps_graft", [("*C(F)(F)C*","VDF"),("*C(F)(F)C(F)(Cl)*","CTFE (site C–Cl d'amorçage)"),("*CC(C)(*)C(=O)OCCOCCOCCOC","PEGMA (ex. 3 EO ; longueur variée)"),LiTFSI],per_row=4,size=(260,200))
rxn("cjps_atrp","[*:1]C(F)(F)C(F)(Cl)[*:2].C=C(C)C(=O)OCCOCCOC>>[*:1]C(F)(F)C(F)([*:2])CC(C)(*)C(=O)OCCOCCOC")
grid("iecr_qtbp", [("*CCO*","PEO (unité)"),LiTFSI,("Cc1ccc2c(c1)CN1Cc3cc(C)ccc3N(C2)C1","Motif base de Tröger (avant quaternisation)")],size=(300,220))
grid("acsnano_sip", [("CCC(COCCOC(=O)C=C)(COCCOC(=O)C=C)COCCOC(=O)C=C","ETPTA (1 EO/bras représenté ; degré variable)")],per_row=1,size=(520,300))
rxn("acsnano_sip_rxn","[Si][Li].C=CC(=O)OC>>[Si]CC([Li])C(=O)OC")
grid("afm_pani", [("*Nc1ccc(cc1)Nc1ccc(cc1)N=C1C=CC(C=C1)=N*","PANI (émeraldine base)"),("FC(F)(F)S(=O)(=O)NS(=O)(=O)C(F)(F)F","HTFSI (dopant)")],per_row=2,size=(420,230))
grid("scm_anf", [("*Nc1ccc(NC(=O)c2ccc(C(*)=O)cc2)cc1","Aramide PPTA (unité, ANF)"),("*CCO*","PEO"),LiTFSI],size=(300,220))
print("ok")
