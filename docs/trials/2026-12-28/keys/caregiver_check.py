import csv,os
d=os.path.join(os.path.dirname(__file__),'../tasks/caregiver/notebook.csv')
g={}
for r in csv.DictReader(open(d)):
    w=r['what']
    if 'Paracetamol 500 mg x2' in w or 'Co-codamol 30/500 x2' in w: g[r['date']]=g.get(r['date'],0)+1.0
    for x in ('Warfarin','Apixaban','Ibuprofen'):
        if x in w: print(x,r['date'],r['time'])
print('paracetamol g per date',g,'max 4')
print('apixaban reduction criteria met: age 86>=80, weight 52<=60, creat 88>=133 False -> 2 of 3')
