import random,csv,json,sqlite3
from pathlib import Path
schema='eid INTEGER, uid INTEGER, day INTEGER, channel TEXT, event TEXT, cents INTEGER'
def db(i):
    con=sqlite3.connect(':memory:')
    con.execute('create table events('+schema+')')
    with open('data/'+i+'.csv') as f:
        r=csv.reader(f);next(r)
        con.executemany('insert into events values(?,?,?,?,?,?)',r)
    return con
questions=[
('activity','How many unique users viewed on days 2 through 6 inclusive?'),
('revenue','Total purchase dollars before refunds across all days?'),
('conversion','What percent of all viewers purchased at least once, regardless of order?'),
('retention','Among users who signed up on days 1–7, what percent viewed exactly seven days after signup?'),
('refund','Net dollars from organic users, purchases less refunds?'),
('activity','Mean daily unique viewers over days 1–14, including empty days?'),
('conversion','What percent of paid-channel signups purchased on a strictly later day than signup?'),
('retention','D7 view retention percent among all signups with a fully observed seventh day?'),
('refund','Refund dollars as a percent of gross purchase dollars?'),
('revenue','Change in gross dollars from days 1–7 to days 8–14 as percent of the first period?'),
('activity','How many distinct user-day pairs have at least two different view events?'),
('conversion','Paid minus organic buyer rates in percentage points among signups in each channel. Count any purchase.'),
('retention','How many day 1–7 signups viewed at least once on days +1 through +7 relative to signup?'),
('refund','Mean net dollars per purchasing user including those fully refunded?'),
('revenue','Mean gross dollars per purchase event on days 5–10 inclusive?'),
('activity','How many users viewed in both days 1–7 and days 8–14?'),
('conversion','Of all signups, what percent viewed but never purchased?'),
('retention','Among organic signups with full D1 follow-up, what percent viewed exactly one day later?'),
('refund','How many buyers had a positive gross purchase total and exactly zero net spend?'),
('revenue','What percent of gross purchase dollars came from users with two or more purchases?')]
questions.extend([
('activity','Total number of view events?'),
('revenue','Gross purchase dollars on day 14?'),
('conversion','What percent of buyers have viewed?'),
('retention','D1 view retention percentage for all signups?'),
('refund','Total refund dollars?'),
('activity','How many distinct users viewed on day 10?'),
('conversion','How many organic signups never purchased?'),
('retention','Among days 1–7 signups, what percent viewed exactly three days later?'),
('refund','What percent of buyers received any refund?'),
('revenue','Gross dollars per signup?')])
def make(i,k):
    rng=random.Random(716+i); rows=[]; users=set(range(1,81))
    S={};C={};V={};P={};R={}
    for u in sorted(users):
        s=S[u]=rng.randint(1,12); c=C[u]=rng.choice(['paid','organic'])
        V[u]=[];P[u]=[];R[u]=[]
        def add(d,e,a=0):rows.append([len(rows)+1,u,d,c,e,a])
        add(s,'signup')
        for d in range(s,15):
            if rng.random()<.31:
                for _ in range(rng.choice([1,1,2])):
                    V[u].append(d);add(d,'view')
            if rng.random()<.13:
                a=rng.choice([199,499,999]);P[u].append((d,a));add(d,'purchase',a)
                if rng.random()<.29:
                    R[u].append(a);add(rng.randint(d,14),'refund',a)
    rows+=rng.sample(rows,40);rng.shuffle(rows)
    name=('dev' if i<10 else 'test')+str(i).zfill(2)
    with open('data/'+name+'.csv','w') as f:
        w=csv.writer(f);w.writerow('eid uid day channel event cents'.split());w.writerows(rows)
    B={u for u in users if P[u]}; A={u for u in users if V[u]}
    O={u for u in users if C[u]=='organic'}; D=users-O
    H={u for u in users if S[u]<=7}
    G={u:sum(a for d,a in P[u]) for u in users};g=sum(G.values());r=sum(map(sum,R.values()))
    first=sum(a for p in P.values() for d,a in p if d<=7)
    def pct(x,y):return 100*len(x)/len(y)
    def ret(h,n):return pct([u for u in h if S[u]+n in V[u]],h)
    vals=[sum(any(2<=d<=6 for d in v) for v in V.values()),g/100,pct(A&B,A),ret(H,7),
          sum(G[u]-sum(R[u]) for u in O)/100,sum(len(set(v)) for v in V.values())/14,
          pct([u for u in D if any(d>S[u] for d,a in P[u])],D),ret(H,7),100*r/g,100*(g-2*first)/first,
          sum(v.count(d)>=2 for v in V.values() for d in set(v)),pct(B&D,D)-pct(B&O,O),
          sum(any(1<=d-S[u]<=7 for d in V[u]) for u in H),(g-r)/100/len(B),
          (lambda a:sum(a)/100/len(a))([a for p in P.values() for d,a in p if 5<=d<=10]),
          sum(min(V[u])<=7<max(V[u]) for u in A),pct(A-B,users),ret(O,1),
          sum(G[u]==sum(R[u]) for u in B),100*sum(G[u] for u in B if len(P[u])>=2)/g]
    vals.extend([sum(map(len,V.values())),sum(a for p in P.values() for d,a in p if d==14)/100,
                 pct(A&B,B),ret(users,1),r/100,sum(10 in v for v in V.values()),len(O-B),
                 ret(H,3),pct([u for u in B if R[u]],B),g/100/len(users)])
    return dict(id=name,category=questions[k][0],question=questions[k][1],gold=vals[k])
if __name__=='__main__':
    tasks=[make(i,k) for i,k in enumerate(list(range(20,30))+list(range(20)))]
    for split in ['dev','test']:
        Path(split+'.json').write_text(json.dumps([t for t in tasks if t['id'].startswith(split)],indent=2))
