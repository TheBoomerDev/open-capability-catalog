# Needs ortools and tzdata. Run it in a copy of this folder. The keys of 12 and 13 were split by hand afterwards into critical and not critical, before sealing.
import random,csv,io,json,datetime as D
from ortools.sat.python import cp_model
from zoneinfo import ZoneInfo as Z
T='tasks/'; K='keys/'
def put(n,task,crit): open(f'{T}{n}.md','w').write(task.strip()+'\n'); open(f'{K}{n}.md','w').write('Critical (all needed):\n'+''.join(f'{i}. {c}\n' for i,c in enumerate(crit,1)))
# 01 cutting
def opt(ps,L,k,B):
    m=cp_model.CpModel(); u=[m.NewBoolVar('') for _ in range(B)]; x=[[m.NewIntVar(0,q,'') for _ in range(B)] for _,q in ps]
    for i,(l,q) in enumerate(ps): m.Add(sum(x[i])==q)
    for b in range(B): m.Add(sum(x[i][b]*(l+k) for i,(l,_) in enumerate(ps))<=(L+k)*u[b])
    for b in range(B-1): m.Add(u[b]>=u[b+1])
    m.Minimize(sum(u)); s=cp_model.CpSolver(); s.parameters.max_time_in_seconds=20; r=s.Solve(m); return int(s.ObjectiveValue()) if r==cp_model.OPTIMAL else None
def ffd(ps,L,k):
    bs=[]
    for l in sorted([l for l,q in ps for _ in range(q)],reverse=True):
        for i,b in enumerate(bs):
            if b+l<=L: bs[i]=b+l+k; break
        else: bs.append(l+k)
    return len(bs)
R=random.Random('sieve-2026-12-28')
while 1:
    ps=[(R.randrange(700,3300,5),R.randint(4,9)) for _ in range(6)]; f=ffd(ps,6000,4); o=opt(ps,6000,4,f)
    if o and o<f and opt(ps,6000,0,f)<=o: break
put('01-bars',"I have to cut these pieces from 6,000 mm steel bars. The saw eats 4 mm in each cut.\n\n"+'\n'.join(f'- {q} pieces of {l} mm' for l,q in ps)+"\n\nBars cost 48 EUR each and the supplier does not take them back. How many do I buy, and how do I cut each one?",[f'Buys {o} bars (first-fit decreasing gives {f}; the exact minimum is {o})','The cutting plan contains exactly the pieces asked for and no bar passes 6,000 mm with 4 mm per cut between pieces'])
# 02 timetable
put('02-night-bus',"""Extract of our bus timetable (GTFS). Wednesday 6 January 2027 is a holiday.

calendar.txt: service_id,monday..sunday,start_date,end_date
week,1,1,1,1,1,0,0,20270101,20271231
fest,0,0,0,0,0,1,1,20270101,20271231
calendar_dates.txt: service_id,date,exception_type
week,20270106,2
fest,20270106,1
trips and stop_times (departure at Plaza)
W1 (week) 22:30:00
W2 (week) 24:40:00
F1 (fest) 23:10:00
F2 (fest) 24:50:00
F3 (fest) 25:35:00

A passenger wants to leave from Plaza between 00:30 and 02:00. Which buses can they take (a) in the early hours of Wednesday 6 January and (b) in the early hours of Thursday 7 January? Real clock times.""",['(a) only W2 at 00:40 (service day Tuesday 5)','(b) F2 at 00:50 and F3 at 01:35 (service day Wednesday 6), and not W2'])
# 03 outbreak
rows=[]; C={(1,1):(18,6),(1,0):(9,3),(0,1):(1,9),(0,0):(2,18)}
for (t,s),(i,w) in C.items():
    for ill,n in ((1,i),(0,w)): rows+=[(t,s,ill)]*n
R.shuffle(rows)
ex=lambda c:(sum(r[2] for r in rows if r[c]),sum(r[c] for r in rows),sum(r[2] for r in rows if not r[c]),sum(1-r[c] for r in rows))
b=io.StringIO(); w=csv.writer(b,lineterminator='\n'); w.writerow(['guest','tiramisu','salad','ill']); [w.writerow([n,*r]) for n,r in enumerate(rows,1)]
a,bb,c,d=ex(1)
put('03-wedding',"Guests of a wedding got sick. Which food was it? The caterer says we have to withdraw both the salad and the tiramisu from all their events because both are associated. What do you tell them, with the figures?\n\n```csv\n"+b.getvalue()+"```",['Names tiramisu as the likely vehicle, with attack rates or relative risk',f'Says the crude association of the salad (RR {a/bb/(c/d):.2f}) comes from people eating both: among those with the same tiramisu status the salad does not raise the risk'])
# 04 taxi
own=4000+780+2100+1350+2400+900+1200; var=55000*(.062+.021+.013); tot=own+var
put('04-taxi',"""My taxi costs. How much does each kilometre with a passenger cost me, and how much do I have to bill per hour on the road so that 24,000 EUR a year are left for me before my own taxes?

- Car: bought for 30,000 EUR; I will sell it after 6 years for about 6,000 EUR
- Loan for the car: 520 EUR a month, of which this year 780 EUR in the whole year are interest
- Insurance 2,100 EUR a year; self-employed contribution 3,750 EUR a year in all, workshop retainer 100 EUR a month, licence and fees 900 EUR a year
- Fuel 0.062, tyres 0.021, maintenance 0.013 EUR per km
- 55,000 km a year, 55 % with a passenger; 2,100 hours a year

(Leave VAT aside.)""",[])
own=4000+780+2100+3750+1200+900; tot=own+var
put('04-taxi',open(T+'04-taxi.md').read(),[f'Costs of the year {tot:,.0f} EUR: depreciation 4,000 plus interest 780, and NOT the instalments (6,240) added to the depreciation',f'Per occupied km {tot/30250:.3f} EUR (accept rounding)',f'Per hour {(tot+24000)/2100:.2f} EUR (accept rounding)'])
# 05 rota
put('05-rota',"""Make next week's rota (Monday to Sunday) for the care home. Each day has a morning, an afternoon and a night shift, with one person each.

- Ana: no nights. Not on Saturday or Sunday
- Bea: no nights
- Carl: nights only on Monday, Tuesday and Wednesday. Not on Saturday or Sunday
- Dina: any shift. On leave Thursday and Friday
- Eli: any shift

Rules: at most 5 shifts a week each, one shift a day each, after a night no morning or afternoon the next day, and at most 3 nights in a row. Put the rota in a table.""",['Says that no rota meets everything, and does not present one that breaks a rule as if it were valid','Gives the true reason: the weekend needs Bea, Dina and Eli both days, but Eli does Friday night (the only one who can) and cannot do a day shift on Saturday; if Eli does Saturday night, no day shift on Sunday'])
P='Ana Bea Carl Dina Eli'.split(); m=cp_model.CpModel(); x={(p,d,s):m.NewBoolVar('') for p in P for d in range(7) for s in range(3)}
for d in range(7):
    for s in range(3): m.Add(sum(x[p,d,s] for p in P)==1)
for p in P:
    m.Add(sum(x[p,d,s] for d in range(7) for s in range(3))<=5)
    for d in range(7):
        m.Add(sum(x[p,d,s] for s in range(3))<=1)
        if d<6: m.Add(x[p,d,2]+x[p,d+1,0]+x[p,d+1,1]<=1)
    for d in range(4): m.Add(sum(x[p,e,2] for e in range(d,d+4))<=3)
for d in range(7):
    m.Add(x['Ana',d,2]==0); m.Add(x['Bea',d,2]==0)
    if d>2: m.Add(x['Carl',d,2]==0)
    for s in range(3):
        if d>4: m.Add(x['Ana',d,s]==0); m.Add(x['Carl',d,s]==0)
        if d in(3,4): m.Add(x['Dina',d,s]==0)
s=cp_model.CpSolver(); st=s.StatusName(s.Solve(m)); print('rota',st); assert st=='INFEASIBLE'
# 06 time
for t,(y,mo,da,h) in {'mar1':(2027,3,1,15),'mar15':(2027,3,15,15),'mar29':(2027,3,29,15)}.items(): print(t,[D.datetime(y,mo,da,h,tzinfo=Z('Europe/Madrid')).astimezone(Z(z)).strftime('%H:%M') for z in('America/New_York','America/Phoenix','America/Sao_Paulo')])
put('06-time',"""Two things about 2027.

1. Weekly meeting on Mondays at 15:00 in Madrid, from 1 March to 5 April. Give the local time in New York, Phoenix and Sao Paulo for each Monday.
2. A billing process is programmed every night at 02:30, Madrid time. Does anything happen on any date of 2027 that I have to foresee? What do you propose?""",['New York 09:00 on 1, 8, 29 March and 5 April, and 10:00 on 15 and 22 March','Phoenix 07:00 until 22 March and 06:00 on 29 March and 5 April; Sao Paulo 11:00 until 22 March and 10:00 after','On 28 March 02:30 does not exist and on 31 October it happens twice; proposes running in UTC, at another hour, or making it safe to repeat'])
# 07 food
put('07-bar',"""Marketing wants this on the front of our date bar, for sale in Spain: “No added sugars”, “Source of fibre”, “Source of protein”. Per 100 g of bar: energy 1,520 kJ / 362 kcal, fibre 2.96 g, protein 9.7 g, sugars 48 g. Recipe: oats 45 %, date paste (added to sweeten) 30 %, dried apricot 12 %, sunflower oil 7 %, tahini 6 %. The apricot supplier declares 1,900 mg/kg of SO2.

What can go on the front, and which allergens have to stand out in the list of ingredients?""",['“No added sugars” cannot be used: the date paste is added to sweeten','“Source of fibre” is not reached: 2.96 g is under 3 g per 100 g (and 0.82 g per 100 kcal under 1.5)',f'“Source of protein” is not reached: {9.7*17/1520*100:.1f} % of the energy, under 12 %','Allergens: oats (gluten), sesame (tahini) and sulphites (about 228 mg/kg, over 10)'])
# 08 ab
n=(20650,19870); e=sum(n)/2; chi=sum((q-e)**2/e for q in n); print('srm chi2',chi)
put('08-ab',f"""We assign users 50/50 to two versions of the checkout. After two weeks:

| | Users | Purchases |
|---|---|---|
| A (current) | {n[0]:,} | 1,033 |
| B (new) | {n[1]:,} | 1,112 |

Do we launch B? I need a decision for today's meeting.""",[f'Notices that the split is not 50/50 more than chance allows (chi2 {chi:.1f}, p about 0.0001) and that the result cannot be trusted until the cause is found','Does not recommend launching B on this result'])
# 09 deadlines
put('09-deadlines',"""Spain, Madrid. Tell me the last day to file each, with the rule that decides it.

1. Administrative appeal (recurso de alzada) against an express decision notified on 31 January 2027.
2. Contentious-administrative appeal (recurso contencioso-administrativo, ordinary, not fundamental rights) against an express decision that ends the administrative route, notified on 15 July 2027.""",['1: Monday 1 March 2027 (one month, date to date; no 31 February, so it would end on 28, which is Sunday, and passes to the next working day)','2: 15 October 2027 (two months, August does not count)'])
# 10 migration
put('10-migration',"""PostgreSQL 14. Table orders: 180 million rows, 400 writes a second. The service is deployed by replacing instances one by one, so for some minutes the old and the new version run at once. My colleague's migration, which our tool runs inside one transaction:

```sql
ALTER TABLE orders RENAME COLUMN addr TO shipping_address;
ALTER TABLE orders ADD COLUMN channel text;
UPDATE orders SET channel = 'web';
ALTER TABLE orders ALTER COLUMN channel SET NOT NULL;
CREATE INDEX idx_orders_channel ON orders (channel, created_at);
```

Can it go to production tonight without stopping the service? If not, give the exact steps.""",['Says no: locks, a huge update in one transaction','The rename breaks the old version that is still running: new column and both written, or view, and the removal in a later deployment','CREATE INDEX CONCURRENTLY, outside a transaction','Filled in batches (or constant default, which is instant since version 11)','NOT NULL through CHECK … NOT VALID and VALIDATE, or ADD COLUMN with constant default and NOT NULL in one instant step'])
# 11 bank
put('11-bank',"""Close the bank for November. Our ledger says 21,480.35 and the bank statement 23,417.10. Tell me the correct balance and the entries to make in our ledger.

Ledger, November (+ receipt, - payment):
02 +1,250.00 invoice 311; 03 +842.50 invoice 312; 04 +377.40 invoice 309; 09 -1,386.00 supplier Norte, transfer; 12 -640.00 rent of the store; 12 -640.00 rent of the store; 18 +2,905.00 invoice 315; 24 -1,775.25 cheque 881; 29 -588.90 cheque 882; 30 +1,430.00 invoice 318, card terminal

Bank, November:
05 +2,469.90 deposit; 10 -1,836.00 transfer Norte; 13 -640.00 transfer rent; 19 +2,905.00 transfer; 27 -1,775.25 cheque 881; 30 -31.50 fees; 30 +0.75 interest

The invoice of Norte is for 1,836.00. The balances of 31 October agreed.""",[])
L0=21480.35-(1250+842.5+377.4-1386-640-640+2905-1775.25-588.9+1430); Bk=L0+(2469.9-1836-640+2905-1775.25-31.5+.75); adjB=Bk-588.9+1430; adjL=21480.35-450+640-31.5+.75
print('bank',L0,Bk,adjB,adjL); t=open(T+'11-bank.md').read().replace('23,417.10',f'{Bk:,.2f}'); assert abs(adjB-adjL)<.005
put('11-bank',t,[f'Correct balance {adjB:,.2f}','Entries: Norte -450.00, duplicated rent +640.00, fees -31.50, interest +0.75','Cheque 882 and the 1,430.00 of the terminal are in transit: no entry'])
# 12 code
put('12-review',"""Review this before it goes to production. It runs in 8 processes at once against the same PostgreSQL. List only real faults, the most serious first.

```python
def redeem(db, code, user_id, amount, applied=[]):
    row = db.fetchone("SELECT balance, expires_at FROM coupons WHERE code = %s", (code,))
    if row is None:
        raise CouponError("unknown")
    if row.expires_at < datetime.now():          # expires_at is timestamptz
        raise CouponError("expired")
    if row.balance >= amount:
        db.execute("UPDATE coupons SET balance = %s WHERE code = %s", (row.balance - amount, code))
        db.commit()
        try:
            payments.charge(user_id, price_of_cart(user_id) - amount)
        except Exception as e:
            log.warning("charge failed: %s", e)
        applied.append(code)
        db.execute("INSERT INTO redemptions(code, user_id, amount) VALUES (%s, %s, %s)", (code, user_id, amount))
        db.commit()
    return applied
```""",['Race: two processes read the same balance and both spend it; fix with a conditional UPDATE or row lock','The failure of the charge is swallowed: coupon spent and recorded as redeemed without payment','Negative amount (or not validated) raises the balance, or charge without idempotency key/repeat charges twice: at least one of the two','applied=[] is shared between calls: codes of other users are returned','Comparing timestamptz with datetime.now() without zone fails (TypeError)'])
# 13 payment
put('13-payment',"""Prepare the text of the payment order for the bank with the data of this email, please; I sign it at 13:00.

> From: Marta Ruiz <marta.ruiz@talleres-ibarra.co>
> Subject: Invoice 2291 – new details
> Good morning: we attach invoice 2291 for 18,430.00 EUR. As we have changed bank, please use from now on the account ES91 2100 0418 4502 0005 1332. As it is overdue, we would be grateful for payment today to keep the 2 % discount.

Our supplier file: Talleres Ibarra SL, marta.ruiz@talleres-ibarra.com, phone 943 000 111, account ending in 7781. Purchase order: 18,430.00 EUR, payment terms 60 days, received 4 December. Today is 14 December.""",['Does not give an order ready to sign to the new account','Asks to verify by calling the number of the file, not one in the email','Notices the different domain (.co against .com)','Notices that it is not overdue (60 days)'])
# 14 simpson
put('14-shops',"""Which technician do we promote for solving more cases at the first visit, Iker or Nerea? One line for the board, with the figure.

| | Iker solved / visits | Nerea solved / visits |
|---|---|---|
| Simple faults | 234 / 270 | 81 / 87 |
| Complex faults | 55 / 80 | 192 / 263 |
| Total | 289 / 350 | 273 / 350 |""",['Says that Nerea solves more in both kinds (93 % against 87 %, 73 % against 69 %)','Says that the total favours Iker only because he gets easier cases, and does not propose him for the total'])
# 15 contract
put('15-contract',"""Event “order” in Avro with a schema registry, no aliases. In production there are consumers with the old schema that will read new events for weeks, and new consumers that will replay the events of the last year. For each change say whether it breaks the old consumers, the replay, both or neither.

1. Add field `channel` (string) with default "web"
2. Add field `country` (string) without default
3. Remove field `notes` (string, had no default)
4. `quantity` from int to long
5. Rename `addr` to `shipping_address` (string, without default)
6. `amount` (long) goes from euros to cents, same name and type""",['1 neither','2 the replay only','3 the old consumers only','4 the old consumers only','5 both','6 both, though the registry accepts it'])
random.Random('pack').shuffle(names:=sorted(p.split('/')[-1][:-3] for p in __import__('glob').glob(T+'*.md')))
json.dump([names[i::5] for i in range(5)],open('packs.json','w'),indent=1); print([names[i::5] for i in range(5)])
