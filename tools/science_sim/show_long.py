import sys
sys.path.insert(0,'/workspace/projects/ssl-claude-halloween/tools/science_sim')
import rr_long
for n in sys.argv[1:]:
    o=rr_long.analyze(n); print('==',o['scen'],'t=',o['tsim'],o['src'],'| Hachiko admitted',o['adm_hachiko'],'| platform load',o['plat'],'full_s',o['platFull_s'],'| inflow spawned',o['inflow_spawned'],'spawn-retries',o['inflow_retries'])
    for k,v in o['routes'].items():
        if v['n']==0: print(' ',k,'none spawned'); continue
        print(' ',k,'n',v['n'],'inside/arrived',v['done'],'unfin',v['unfinished'],'med_done',v['median_done_s'],'worst_done',v['worst_done_s'],'unfin_obs',v['unfinished_obs_min_s'],'-',v['unfinished_obs_max_s'],
          '| stuck<10m med/max',v['stuck10_median_s'],v['stuck10_max_s'],'longest',v['longest_stop10_max_s'],'| stuck<20m med/max',v['stuck20_median_s'],v['stuck20_max_s'],'| inzone10 med/max',v['zone10_median_s'],v['zone10_max_s'],'| rho_max',v['rho_max'])
