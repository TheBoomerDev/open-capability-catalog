import csv,os
d=os.path.join(os.path.dirname(__file__),'../tasks/3d-printer/orders.csv')
seen=set();h={};g={}
for r in csv.DictReader(open(d)):
    if r['order'] in seen: print('duplicate',r['order']); continue
    seen.add(r['order']); q=int(r['qty'])
    t=float(r['print_time_each'])/(60 if r['time_unit']=='min' else 1)
    h[r['order']]=q*t; g[r['order']]=q*int(r['grams_each'])
    print(r['order'],r['part'],q*t,'h',g[r['order']],'g')
print('P3',h['102']+h['103']+h['104'],'P1',h['105']+h['107'],'P2',h['101']+h['106'],'of 100 each')
f=lambda *a:round(sum(g[x] for x in a)*1.1,1)
print('PACF',f('104'),'ABS',f('103'),'ABS+cradle',f('102','103'),'PETG',f('105'),f('105','107'),'PLA',f('101','106'))
