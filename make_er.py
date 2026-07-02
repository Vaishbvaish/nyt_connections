#!/usr/bin/env python3
# Generates ER_diagram.png for the NYT Connections schema (run: python make_er.py)
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

NAVY="#0e1224"; CARD="#1c2340"; INK="#eaf0ff"; MUT="#9aa6d0"
ACC="#ff5da2"; PATH="#22e0c8"; LINE="#2a3358"

ENT = {
 "PUZZLE":     (0.4, 3.3, ["puzzle_id  (PK)","puzzle_date","title"]),
 "CATEGORY":   (3.7, 3.2, ["category_id (PK)","puzzle_id  (FK)","name","difficulty  (1-4)"]),
 "WORD":       (7.1, 4.4, ["word_id  (PK)","text","category_id (FK)"]),
 "ASSOCIATION":(10.4,2.4, ["word_id     (PK,FK)","category_id (PK,FK)","confidence  (0-1)"]),
}
W=2.9
def box(ax,name,x,y,fields):
    h=0.78+0.34*len(fields)
    ax.add_patch(FancyBboxPatch((x,y),W,h,boxstyle="round,pad=0.02,rounding_size=0.12",
        fc=CARD,ec=PATH,lw=1.6,zorder=3))
    ax.text(x+W/2,y+h-0.30,name,ha="center",va="center",color=PATH,
            fontsize=11,fontweight="bold",family="monospace",zorder=4)
    ax.plot([x+0.1,x+W-0.1],[y+h-0.54,y+h-0.54],color=LINE,lw=1,zorder=4)
    for i,f in enumerate(fields):
        pk="(PK" in f or "PK," in f
        ax.text(x+0.16,y+h-0.86-0.34*i,f,ha="left",va="center",
                color=INK if pk else MUT,fontsize=9.2,family="monospace",
                fontweight="bold" if pk else "normal",zorder=4)
    return (x,y,W,h)

def center(b,side):
    x,y,w,h=b
    return {"L":(x,y+h/2),"R":(x+w,y+h/2),"T":(x+w/2,y+h),"B":(x+w/2,y)}[side]

def rel(ax,b1,s1,b2,s2,c1,c2,label,rad=0.06):
    p1=center(b1,s1); p2=center(b2,s2)
    ax.add_patch(FancyArrowPatch(p1,p2,arrowstyle='-',color=ACC,lw=2,zorder=2,
        connectionstyle=f"arc3,rad={rad}"))
    ax.text(p1[0],p1[1]+0.16,c1,color=ACC,fontsize=10,ha="center",fontweight="bold")
    ax.text(p2[0],p2[1]+0.16,c2,color=ACC,fontsize=10,ha="center",fontweight="bold")
    mx,my=(p1[0]+p2[0])/2,(p1[1]+p2[1])/2
    ax.text(mx,my+0.14,label,color=MUT,fontsize=8.5,ha="center",style="italic")

fig,ax=plt.subplots(figsize=(13.6,7.6)); fig.patch.set_facecolor(NAVY); ax.set_facecolor(NAVY)
ax.set_xlim(0,13.7); ax.set_ylim(0.6,8.4); ax.axis("off")
ax.text(0.4,8.1,"EVAC X · NYT Connections — Entity–Relationship Diagram",color=INK,
        fontsize=16,fontweight="bold",family="monospace")
ax.text(0.4,7.72,"A word belongs to one true CATEGORY; ASSOCIATION stores how strongly each word "
        "signals any category (incl. red herrings).",color=MUT,fontsize=10)

B={k:box(ax,k,x,y,f) for k,(x,y,f) in ENT.items()}

rel(ax,B["CATEGORY"],"L",B["PUZZLE"],"R","N","1","belongs to")
rel(ax,B["WORD"],"L",B["CATEGORY"],"R","N","1","true category")
rel(ax,B["ASSOCIATION"],"T",B["WORD"],"R","N","1","signals (word)")
rel(ax,B["ASSOCIATION"],"L",B["CATEGORY"],"R","N","1","signals (category)",rad=-0.25)

ax.text(6.9,1.05,"ASSOCIATION is the junction that models the many-to-many "
        "“word signals category” relationship — the solver's knowledge.",
        color=MUT,fontsize=9,ha="center",style="italic")

plt.tight_layout(); plt.savefig("ER_diagram.png",dpi=170,facecolor=NAVY)
print("Saved ER_diagram.png")
