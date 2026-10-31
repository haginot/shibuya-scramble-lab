#!/usr/bin/env python3
# science-sim-v7 analysis of a long run (result.json or partial.json).
# Per walker route: time to reach inside (admitted) / to exit target, time stuck (<0.1 m/s over a 6 s window) while within X m of the Hachiko gate (85.9,18.9),
# time spent within X m, max 3x3 m density, unfinished counts.  All values measured; times in s of sim time since the walker was born.
import json,sys,os,math,statistics as st
GATE=(85.9,18.9)
def load(d):
    for n in('result.json','partial.json'):
        p=os.path.join(d,n)
        if os.path.exists(p): return json.load(open(p)),n
def med(v):
    return st.median(v) if v else None
def walker(T,k,j,X):
    pos=[];born=done=None
    for row in T:
        w=row['w'][k][j];t=row['t']
        if w[0] is not None:
            if born is None: born=t
            pos.append((t,w[0],w[1],w[3] if len(w)>3 and w[3] is not None else 0))
        elif born is not None and done is None: done=t
    if born is None: return None
    inzone=0;stuck={x:0 for x in X};zone={x:0 for x in X};first={x:None for x in X};longest={x:0 for x in X};run={x:0 for x in X}
    rmax=0;dt=pos[1][0]-pos[0][0] if len(pos)>1 else 2
    for a in range(len(pos)):
        t,x,z,r=pos[a];rmax=max(rmax,r);d=math.hypot(x-GATE[0],z-GATE[1])
        # speed over >=6 s window ending at a
        b=a
        while b>0 and t-pos[b][0]<6: b-=1
        sp=math.hypot(x-pos[b][1],z-pos[b][2])/max(1e-6,t-pos[b][0]) if b<a else 9
        for xx in X:
            if d<=xx:
                zone[xx]+=dt
                if first[xx] is None: first[xx]=t-born
                if sp<0.1: stuck[xx]+=dt;run[xx]+=dt;longest[xx]=max(longest[xx],run[xx])
                else: run[xx]=0
            else: run[xx]=0
    return dict(born=born,done=None if done is None else done-born,obs=pos[-1][0]-born,stuck=stuck,zone=zone,first=first,longest=longest,rmax=rmax,fin_d=math.hypot(pos[-1][1]-GATE[0],pos[-1][2]-GATE[1]))
def analyze(d,X=(10,20,40,400)):
    r,src=load(d);T=r['tracks'];last=T[-1]['t'];out={'scen':r['SC']['name'],'src':src,'tsim':last,'routes':{}}
    for k in T[0]['w']:
        W=[walker(T,k,j,X) for j in range(len(T[0]['w'][k]))];W=[w for w in W if w]
        n=len(W);fin=[w['done'] for w in W if w['done'] is not None];cens=[w['obs'] for w in W if w['done'] is None]
        o=dict(n=n,done=len(fin),unfinished=len(cens),median_done_s=med(fin),worst_done_s=max(fin) if fin else None,
               unfinished_obs_min_s=min(cens) if cens else None,unfinished_obs_max_s=max(cens) if cens else None,
               rho_max=max((w['rmax'] for w in W),default=0))
        # median over all walkers with censoring: if >half unfinished then median is "> observed"
        allv=sorted([w['done'] if w['done'] is not None else float('inf') for w in W])
        if allv:
            m=allv[len(allv)//2] if len(allv)%2 else (allv[len(allv)//2-1]+allv[len(allv)//2])/2
            o['median_all_s']=None if m==float('inf') else m
        for xx in X:
            o[f'stuck{xx}_median_s']=med([w['stuck'][xx] for w in W]);o[f'stuck{xx}_max_s']=max((w['stuck'][xx] for w in W),default=None)
            o[f'zone{xx}_median_s']=med([w['zone'][xx] for w in W]);o[f'zone{xx}_max_s']=max((w['zone'][xx] for w in W),default=None)
            o[f'longest_stop{xx}_max_s']=max((w['longest'][xx] for w in W),default=None)
            o[f'reached{xx}']=sum(1 for w in W if w['first'][xx] is not None)
        out['routes'][k]=o
    # system state
    last_row=T[-1];out['plat']=last_row.get('plat');out['platFull_s']=last_row.get('platFull');out['adm_hachiko']=(last_row.get('adm') or [None])[0];out['inflow_spawned']=last_row.get('inSp');out['inflow_retries']=last_row.get('inRetry')
    return out
if __name__=='__main__':
    for d in sys.argv[1:]: print(json.dumps(analyze(d),ensure_ascii=False,indent=1))
