# Builds the saved data for the dashboard: plan.json (one doc) and tasks.json (one doc per task).
import json,re
mo=json.load(open('months.json'));ns={}
src=open('months.py').read();exec(src[src.index('I={'):src.index('Q=[')],ns);I=ns['I']
fixed={'load','br_seat','gp_month','ai_setup'}
M={}
for k,x in mo.items():
    if k in fixed: M[k]=x;continue
    y=[]
    for q in range(4):
        s=sum(x[3*q:3*q+3]);w=I[k][2][3*q:3*q+3];t=sum(w) or 1;c=0;p=0
        for v in w:
            c+=v;r=int(s*c/t+.5);y.append(r-p);p=r
    M[k]=y
assert all(sum(M[k])==I[k][1] for k in M)
tot=[sum(M[k][m]*I[k][0] for k in M) for m in range(12)]
assert [sum(tot[i:i+3]) for i in(0,3,6,9)]==[116373,247727,314104,327493],tot
# text comes from the PDF's source so the two always match
cap={'st':[],'td':[]};b=open('../build.py').read()
b=b.replace('def st(','def _st(').replace('def todo(','def _todo(')
class W:
    def write(s,x):pass
def st(n,t,s,num,sell,steps):cap['st'].append((n,t,num,sell,steps));return ''
def todo(t,*x,note=''):cap['td'].append((t,x,note));return ''
exec(b,{'st':st,'todo':todo,'open':lambda *a:W()})
L={'load':('Truckload','truckloads'),'ai_setup':('Roofer setup','roofer setups'),'ai_month':('Roofer monthly fee','roofer monthly fees'),
'co_bale':('Bale coaching','bale students'),'co_truck':('Truckload and container coaching, upgrade','truckload and container students'),'co_full':('Truckload and container coaching, full price','full price students'),
'c_bale':('Bale course','bale courses'),'c_truck':('$0 truckload course','truckload courses'),'c_cont':('Container export course','container courses'),
'app_basic':('Bale finder Basic, 1 month','bale finder Basic months'),'app_prem':('Bale finder Premium, 1 month','bale finder Premium months'),'app_year':('Bale finder, yearly','bale finder yearly plans'),'sys_setup':('Social media system setup','social media setups'),'sys_month':('Social media system monthly fee','social media monthly fees'),
'br_deal':('Brand deal','brand deals'),'br_seat':('Workshop seat','workshop seats'),'br_talk':('Paid talk','paid talks'),
'gp_month':('Goal planner, 1 month','goal planner months'),'gp_year':('Goal planner, yearly','goal planner yearly members')}
G=[('trucks','Truckloads',['load']),('ai','AI systems for roofers',['ai_setup','ai_month']),('coach','Coaching',['co_bale','co_truck','co_full']),('courses','Courses',['c_bale','c_truck','c_cont']),
('apps','Bale finder and social media system',['app_basic','app_prem','app_year','sys_setup','sys_month']),('brand','Personal brand',['br_deal','br_seat','br_talk']),('planner','Goal planner app',['gp_month','gp_year'])]
P={'co_full':2997,'gp_year':79}
up=lambda s:s[0].upper()+s[1:]
plan={'name':"Rolland's $1 Million Year",'year':2027,'goal':1000000,'streams':[{'id':g,'name':n,'hit':up(cap['st'][i][2]),'about':cap['st'][i][3].replace('’',"'"),'steps':[s.replace('’',"'") for s in cap['st'][i][4]],
 'items':[{'id':k,'name':L[k][0],'many':L[k][1],'price':I[k][0] if k in I else P[k],'months':M.get(k,[0]*12)} for k in ks]} for i,(g,n,ks) in enumerate(G)]}
assert sum(i['price']*sum(i['months']) for s in plan['streams'] for i in s['items'])==1005697
json.dump(plan,open('plan.json','w'))
T=[];order={'Every workday':'day','Every week':'week','Every month':'month','Every quarter':'quarter'}
for t,x,note in cap['td']:
    g='routine' if t in order else 'week' if t.startswith('First week') else 'build' if re.match(r'\d\.',t) else 'ready'
    if g=='week':x=('Build my own dashboard',)+x
    for s in x:
        d={'t':s.replace('’',"'"),'g':g,'h':t,'n':(len(T)+1)*10,'done':'yes' if s=='Build my own dashboard' else ''}
        if note:d['note']=note.replace('’',"'")
        if t in order:d['every']=order[t]
        T.append(d)
json.dump(T,open('tasks.json','w'));print(tot,len(T));[print(k,v) for k,v in M.items()]

import os,shutil
shutil.rmtree('seed',ignore_errors=True);os.makedirs('seed')
json.dump(plan,open('seed/plan.json','w'))
for i,d in enumerate(T):json.dump(d,open(f'seed/t{i+1:02}.json','w'))
json.dump({'item':'load','qty':1,'amount':12900,'date':'2027-03-05','note':'Shoes load. This is the plan price, so change it to the real amount.','at':1},open('seed/sale.json','w'))
