from common import *
for r in ['m5_opus56','m5_opus56_s2312','m5_sonnet56','m5_opus55','m5_opus5']:
    g=T(r,'goods'); g=g[g.gain&(g.meals>0)&(g.source!='made')]
    p=g.pivot_table(index='day',columns='source',values='meals',aggfunc='sum',fill_value=0).round(0)
    p['tot']=p.sum(axis=1)
    print('==',r); print(p[(p.tot>40)].to_string())
