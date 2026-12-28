import csv,os,math
d=os.path.join(os.path.dirname(__file__),'../tasks/operations-manager/stock.csv')
seen=set();tot=0
for r in csv.DictReader(open(d)):
    s=r['sku']
    if s in seen: print('duplicate',s); continue
    seen.add(s)
    dd,lt,ss,oh,oo,c=[float(r[k]) for k in ('daily_demand','lead_time_days','safety_stock','on_hand','on_order','case_qty')]
    if s=='C300': dd/=5
    if s=='E500': oo=0
    if s=='F600': lt=35
    if s=='D400': print('D400 on hand',oh,'-> assume 0'); oh=0
    q=math.ceil(max(0,dd*(lt+7)+ss-oh-oo)/c)*c
    v=q*float(r['unit_cost_eur']); tot+=v
    print(s,int(q),round(v,2))
print('total',round(tot,2),'over',round(tot-26000,2))
print('F600 old lead',max(0,1*14+4-9),'C300 uncorrected',math.ceil((70*11+15-55)/10)*10,'E500 counting PO',math.ceil((590-220-120)/50)*50)
