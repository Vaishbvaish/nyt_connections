#!/usr/bin/env python3
# Renders connections_grid.png : a solved Connections board for the slides.
import matplotlib, re, json
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

NAVY="#0e1224"; INK="#151515"; MUT="#9aa6d0"; WHITE="#eaf0ff"
COL={1:"#f9df6d",2:"#a0c35a",3:"#b0c4ef",4:"#ba81c5"}
DIFF={1:"YELLOW · easy",2:"GREEN",3:"BLUE",4:"PURPLE · hard"}

DATA=json.loads(re.search(r"const DATA = (\{.*?\});\n",
      open("index.html",encoding="utf-8").read(), re.S).group(1))

def render(pz, fname):
    cats=pz["categories"]          # already in solver order (conf desc)
    fig,ax=plt.subplots(figsize=(12,7.4)); fig.patch.set_facecolor(NAVY); ax.set_facecolor(NAVY)
    ax.set_xlim(0,12); ax.set_ylim(0,10); ax.axis("off")
    ax.text(0.3,9.55,f"EVAC X · Solved board — “{pz['title']}”",color=WHITE,fontsize=18,fontweight="bold")
    ax.text(0.3,9.1,"Groups revealed top-to-bottom in the solver's confidence order (start with the top row).",
            color=MUT,fontsize=11)
    y=8.2
    for c in cats:
        col=COL[c["difficulty"]]
        ax.add_patch(FancyBboxPatch((0.3,y-1.5),11.4,1.45,boxstyle="round,pad=0.02,rounding_size=0.12",
            fc=col,ec="none"))
        ax.text(0.6,y-0.35,c["name"],color=INK,fontsize=15,fontweight="bold")
        ax.text(0.6,y-0.85,DIFF[c["difficulty"]]+f"   ·   group confidence {c['conf']}",color=INK,fontsize=10)
        ws=[w["text"] for w in pz["words"] if w["cat"]==c["id"]]
        ax.text(11.4,y-0.62,"   ".join(ws),color=INK,fontsize=13,fontweight="bold",ha="right")
        if c is cats[0]:
            ax.text(11.4,y-1.15,"★ solver starts here",color=INK,fontsize=9,ha="right",style="italic")
        y-=1.75
    plt.tight_layout(); plt.savefig(fname,dpi=150,facecolor=NAVY,bbox_inches="tight")
    print("Saved",fname)

# Fruit Basket (id 2) has a genuine trap (AMAZON) and clean difficulty order
render(next(p for p in DATA["puzzles"] if p["title"]=="Fruit Basket"), "connections_grid.png")
