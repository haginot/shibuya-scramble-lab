import json,sys
def scen(mult,S):
    holds=[{"t0":300+600*k,"t1":420+600*k} for k in range(-1,13)]
    P={'S0':dict(idle=.85,cap=.45,cl=(600,1200,-400),plat=None),
       'S1':dict(idle=.85,cap=.45,cl=(600,1200,-400),plat=dict(gate=0,cap=1500,init=1400,board=40,headway=150,offset=60)),
       'S3':dict(idle=.85,cap=.45,cl=(600,1200,-400),plat=dict(gate=0,cap=1500,init=1400,board=20,headway=150,offset=60)),
       'S2':dict(idle=.90,cap=.30,cl=(900,1200,-300),plat=dict(gate=0,cap=1500,init=1400,board=40,headway=150,offset=60))}[S]
    d,per,o=P['cl']
    sc=dict(name=f"v7_x{mult}_{S}",mult=mult,tmax=7200,warmup=600,keyframe=2,weid=True,idle=P['idle'],moverScale=.5,start=[7,47],v7=True,lateDelay=3600,dumpStep=1000,dumpMax=0,partialEvery=300,
      holds=holds,gateClosures=[{"gate":"hachiko","t0":o+per*k,"t1":o+per*k+d} for k in range(0,8)],gateCapacity={"hachiko":P['cap']},
      inflow=dict(rate=1.0*mult,at=[-20,-10],radius=12,gate=0))
    if P['plat']: sc['platform']=P['plat']
    return sc
if __name__=='__main__': print(json.dumps(scen(float(sys.argv[1]) if '.' in sys.argv[1] else int(sys.argv[1]),sys.argv[2])))
