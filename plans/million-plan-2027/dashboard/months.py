# Splits each product's yearly number into 12 months so the quarters match the plan doc exactly.
import numpy as np,json
from scipy.optimize import milp,LinearConstraint,Bounds
I={ # price, total, ideal shape by month
'load':(12900,30,[0]+[3]*10+[0]),'ai_setup':(3500,38,[0,1,2,3,3,4,4,4,4,4,5,4]),'ai_month':(500,175,[0,0,1,3,6,9,14,19,24,28,33,38]),
'co_bale':(577,100,[2,4,5,7,8,9,10,10,10,11,12,12]),'co_truck':(2000,30,[0,1,2,2,3,3,3,3,3,3,4,3]),
'c_bale':(97,456,[14,18,22,30,35,40,44,46,48,50,57,52]),'c_truck':(997,48,[1,2,3,4,4,4,4,5,5,5,6,5]),'c_cont':(997,27,[0,0,0,2,3,3,3,3,3,3,4,3]),
'app_basic':(29,1125,[0,0,0,30,60,90,115,135,150,165,185,195]),'app_prem':(49,200,[0,0,0,5,10,15,20,24,28,30,33,35]),'app_year':(490,30,[0,0,0,2,3,3,3,3,4,4,4,4]),
'sys_setup':(2500,11,[0,0,0,1,1,1,1,1,2,1,2,1]),'sys_month':(500,50,[0,0,0,0,1,2,4,5,7,9,10,12]),
'br_deal':(750,20,[0,0,0,2,2,2,2,2,2,2,3,3]),'br_seat':(97,145,[0,0,36,0,0,36,0,0,36,0,0,37]),'br_talk':(1500,8,[0,0,0,0,1,1,1,1,1,1,1,1]),
'gp_month':(9,1200,[10,50,90,80,100,120,120,125,130,125,125,125])}
Q=[116373,247727,314104,327493]
fixed={'load','br_seat','gp_month','ai_setup'}
K=list(I);n=len(K);N=n*12;ix=lambda k,m:K.index(k)*12+m
c=np.r_[np.zeros(N),np.array([ (1 if p>400 else .25)*(p/max(1,1)) for k in K for p in [I[k][0]] for _ in range(12)])]
A=[];lo=[];hi=[]
def add(r,a,b):A.append(r);lo.append(a);hi.append(b)
for k in K:
    r=np.zeros(2*N);r[ix(k,0):ix(k,0)+12]=1;add(r,I[k][1],I[k][1])
for q in range(4):
    r=np.zeros(2*N)
    for k in K:
        for m in range(3*q,3*q+3):r[ix(k,m)]=I[k][0]
    add(r,Q[q],Q[q])
lb=np.zeros(2*N);ub=np.full(2*N,2000.)
for k in K:
    for m in range(12):
        v=I[k][2][m];j=ix(k,m)
        if k in fixed or v==0: lb[j]=ub[j]=v
        for s in(1,-1):
            r=np.zeros(2*N);r[N+j]=1;r[j]=-s;add(r,-s*v,np.inf)
r=milp(c,constraints=LinearConstraint(np.array(A),lo,hi),bounds=Bounds(lb,ub),integrality=np.r_[np.ones(N),np.zeros(N)],options={'time_limit':50})
print(r.message)
x=np.round(r.x[:N]).astype(int).reshape(n,12)
out={k:x[i].tolist() for i,k in enumerate(K)}
p=np.array([I[k][0] for k in K]);mo=(x.T@p)
for k in K:print(k,out[k],sum(out[k])==I[k][1])
print(mo.tolist(),[int(mo[i:i+3].sum()) for i in(0,3,6,9)],mo.sum())
json.dump(out,open('months.json','w'))
