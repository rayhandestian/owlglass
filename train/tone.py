"""The dark version of a colour: lightness turned over, hue kept. One matrix, so antialiased text stays smooth."""
import torch
L=(.30,.55,.15); LO=(.078,.082,.090); HI=(.914,.910,.902)     # white becomes LO, black becomes HI
M=[[ (HI[r]-LO[r])*((1. if r==c else 0.)-2*L[c]) for c in range(3)] for r in range(3)]
B=[HI[r] for r in range(3)]
MT,BT=torch.tensor(M),torch.tensor(B)
def dark(x): return (torch.einsum('rc,bchw->brhw',MT,x)+BT.view(1,3,1,1)).clamp(0,1)
