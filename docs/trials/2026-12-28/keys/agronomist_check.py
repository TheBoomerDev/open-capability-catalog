import csv,os
d=os.path.join(os.path.dirname(__file__),'../tasks/agronomist/fields.csv')
seen=set();tot=[0,0,0]
for r in csv.DictReader(open(d)):
    if r['field'] in seen: print('duplicate',r['field']); continue
    seen.add(r['field'])
    ha=float(r['area'])*(0.404686 if r['area_unit']=='acres' else 1)
    k=float(r['exch_K'])*(391 if r['K_unit']=='cmol/kg' else 1)
    p=float(r['olsen_P_mg_L'])
    N=25*float(r['target_yield_t_ha'])-float(r['soil_mineral_N_kg_ha'])-{'oilseed rape':30,'beans':30,'ley':60}.get(r['previous_crop'],0)
    P=90 if p<10 else 75 if p<=15 else 60 if p<=25 else 0
    K=90 if k<121 else 60 if k<=180 else 30 if k<=240 else 0
    ph=float(r['pH'])
    print(r['field'],round(ha,2),'K',round(k),'N',N,'P',P,'K2O',K,'pH',ph,'LIME' if ph<6 else '','IMPOSSIBLE' if ph>14 else '')
    for i,v in enumerate((N,P,K)): tot[i]+=v*ha
print('urea',tot[0]/.46/1000,'TSP',tot[1]/.46/1000,'MOP',tot[2]/.6/1000)
