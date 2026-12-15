"""Run from this folder with python3 replay.py /path/to/03_GitHub. No API calls."""
import sys,csv,json,sqlite3,math
from pathlib import Path
root=Path(sys.argv[1]).resolve()
out=[]
for t in json.loads((root/'test.json').read_text()):
 for a in ['bare','v1','v2']:
  i=t['id'];z=json.loads((root/f'results/test/{i}_{a}.json').read_text())
  sql=json.loads(z['messages'][-3]['content'])['sql']
  db=sqlite3.connect(':memory:')
  db.execute('create table events(eid integer,uid integer,day integer,channel text,event text,cents integer)')
  with (root/f'data/{i}.csv').open() as f:
   r=csv.reader(f);next(r);db.executemany('insert into events values(?,?,?,?,?,?)',r)
  def result():
   db.execute('pragma query_only=on')
   try:return db.execute(sql).fetchall()
   finally:db.execute('pragma query_only=off')
  x=result();assert str(x) in z['messages'][-2]['content']
  n=db.execute('insert into events select distinct * from events where eid%3=0').rowcount
  y=result()
  same=len(x)==len(y) and all(u==v or (isinstance(u,(int,float)) and isinstance(v,(int,float)) and math.isclose(u,v,rel_tol=1e-10,abs_tol=1e-10)) for r,s in zip(x,y) for u,v in zip(r,s))
  out.append([i,a,n,str(x),str(y),int(same),int(abs(z['answer']-t['gold'])<=.005)])
  db.close()
with open('SQL_Replay.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow('task arm copies original replayed unchanged original_correct'.split());w.writerows(out)
for a in ['bare','v1','v2']:
 rows=[r for r in out if r[1]==a];print(a,'unchanged',sum(r[-2] for r in rows),'of',len(rows),'changed IDs',[r[0] for r in rows if not r[-2]])
