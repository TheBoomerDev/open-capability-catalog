import csv,os
B=os.path.join(os.path.dirname(__file__),'../tasks/food-technologist/')
s={r['ingredient']:r for r in csv.DictReader(open(B+'specs.csv'))}
tot=0;n=dict.fromkeys(['fat_g','saturates_g','carbohydrate_g','sugars_g','protein_g','na'],0)
for r in csv.DictReader(open(B+'recipe.csv')):
    kg=float(r['quantity'])/(1000 if r['unit']=='g' else 1); tot+=kg; x=s[r['ingredient']]
    for k in n:
        v=float(x['sodium_value'])/(1000 if x['sodium_unit']=='mg' else 1) if k=='na' else float(x[k])
        n[k]+=v*kg*10  # grams
out=tot*0.92
p={k:v/(out*10) for k,v in n.items()}
salt=p['na']*2.5
print('batch',tot,'finished',out)
print({k:round(v,3) for k,v in p.items()},'salt',round(salt,3),'reduction %',round((1.6-salt)/1.6*100,1))
print('kJ',37*p['fat_g']+17*p['carbohydrate_g']+17*p['protein_g'],'kcal',9*p['fat_g']+4*p['carbohydrate_g']+4*p['protein_g'])
print('SO2 mg',60*160,'mg/kg',60*160/out)
