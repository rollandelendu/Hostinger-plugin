import numpy as np, sys
N=33
def grade(rgb):
    r,g,b=[rgb[...,i] for i in range(3)]
    # 1. warm white balance
    r=r*1.05; g=g*0.97; b=b*0.72
    x=np.clip(np.stack([r,g,b],-1),0,1)
    # 2. kill blues/cyans (window, sky), push them to warm neutral
    mx=x.max(-1); mn=x.min(-1); d=mx-mn+1e-6
    hue=np.where(mx==x[...,0],((x[...,1]-x[...,2])/d)%6,np.where(mx==x[...,1],(x[...,2]-x[...,0])/d+2,(x[...,0]-x[...,1])/d+4))*60
    sat=d/(mx+1e-6)
    blue=np.clip(1-np.abs(hue-200)/80,0,1)*np.clip(sat*12,0,1)
    lum=(0.3*x[...,0]+0.59*x[...,1]+0.11*x[...,2])[...,None]
    warmn=lum*np.array([1.06,0.98,0.84])
    x=x*(1-0.97*blue[...,None])+warmn*0.97*blue[...,None]
    # 3. saturation boost on warm hues (skin, wood, lamp, hoodie yellow)
    lum=(0.3*x[...,0]+0.59*x[...,1]+0.11*x[...,2])[...,None]
    warm=np.clip(1-np.abs(((hue+180)%360-180)-30)/45,0,1)[...,None]
    x=lum+(x-lum)*(0.97+0.2*warm)
    # 4. exposure down a touch, S-curve, crushed blacks, rolled highlights
    x=np.clip(x*0.86,0,1)
    # pull yellow-green highlights toward gold
    hl=np.clip((lum-0.45)/0.4,0,1); x[...,1]=x[...,1]*(1-0.06*hl[...,0])
    x=np.where(x<0.5, 0.5*(2*x)**1.22, 1-0.5*(2*(1-x))**1.08)
    x=np.clip((x-0.025)/0.975,0,1)*0.95
    return np.clip(x,0,1)
grid=np.linspace(0,1,N)
B,G,R=np.meshgrid(grid,grid,grid,indexing='ij')
out=grade(np.stack([R,G,B],-1)).reshape(-1,3)
with open(sys.argv[1],'w') as f:
    f.write(f'LUT_3D_SIZE {N}\n')
    for v in out: f.write(f'{v[0]:.5f} {v[1]:.5f} {v[2]:.5f}\n')
