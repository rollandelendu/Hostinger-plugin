import numpy as np
X=np.load('X.npy').astype(float);Y=np.load('Y.npy').astype(float)
N=33; idx=np.clip(np.round(X/255*(N-1)).astype(int),0,N-1); flat=idx[:,0]*N*N+idx[:,1]*N+idx[:,2]
cnt=np.bincount(flat,minlength=N**3).astype(float)
S=np.stack([np.bincount(flat,Y[:,c],minlength=N**3) for c in range(3)],1)
# polynomial (deg 3) fallback / regulariser
def feats(P):
    P=P/255; r,g,b=P.T; f=[np.ones_like(r),r,g,b,r*r,g*g,b*b,r*g,r*b,g*b,r**3,g**3,b**3,r*r*g,r*r*b,g*g*r,g*g*b,b*b*r,b*b*g,r*g*b]; return np.stack(f,1)
sub=np.random.default_rng(0).choice(len(X),400000,replace=False)
coef,*_=np.linalg.lstsq(feats(X[sub]),Y[sub],rcond=None)
g=np.linspace(0,255,N); R,G,Bc=np.meshgrid(g,g,g,indexing='ij'); grid=np.stack([R.ravel(),G.ravel(),Bc.ravel()],1)
poly=feats(grid)@coef
k=20.0  # blend: bins with many samples use data, sparse bins lean on the polynomial
w=(cnt/(cnt+k))[:,None]; lut=w*(S/np.maximum(cnt,1)[:,None])+(1-w)*poly
lut=np.clip(lut,0,255)
# light smoothing of the lattice
L=lut.reshape(N,N,N,3)
for ax in range(3):
    L=(np.roll(L,1,ax)*0.15+L*0.7+np.roll(L,-1,ax)*0.15)*1.0 if False else L
np.save('lut.npy',L)
# residual check
pred=L[idx[:,0],idx[:,1],idx[:,2]]
e=np.abs(pred-Y).mean(1); print('mean abs err (0-255):',round(e.mean(),2),' poly-only:',round(np.abs(feats(X[sub])@coef-Y[sub]).mean(),2))
# vignette test: residual vs radius (frames 270x480)
H,W=480,270; yy,xx=np.mgrid[0:H,0:W]; rad=np.hypot((xx-W/2)/(W/2),(yy-H/2)/(H/2)).ravel()
rad=np.tile(rad,len(X)//(H*W)); d=(Y-pred).mean(1)
for a,b in [(0,.3),(.3,.6),(.6,.9),(.9,1.2),(1.2,1.5)]:
    m=(rad>=a)&(rad<b); print(f'radius {a}-{b}: mean diff {d[m].mean():+.2f}')
# write .cube (R fastest)
with open('look.cube','w') as f:
    f.write('TITLE "Rolland BGE grade"\nLUT_3D_SIZE 33\n')
    for b in range(N):
        for gg in range(N):
            for r in range(N): f.write('%.6f %.6f %.6f\n'%tuple(L[r,gg,b]/255))
