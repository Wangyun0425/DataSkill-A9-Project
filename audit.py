import sys
sys.argv=['local.py','test']
import local,run,json,hashlib,statistics,math,csv,random
from pathlib import Path
arms=local.arms
records={}
for a in arms:
 rows=[]
 for t in local.tasks:
  i=t['id'];z=json.loads(Path('results/test/'+i+'_'+a+'.json').read_text());records[i,a]=z
  assert z['signature']==local.fingerprint(a) and z['csv_sha256']==hashlib.sha256(Path('data/'+i+'.csv').read_bytes()).hexdigest()
  m=z['messages'];c=run.db(i)
  for j in range(2,len(m)-1,2):
   if m[j+1]["content"].startswith("Invalid JSON"):print(i,a,"invalid");continue
   sql=json.loads(m[j]['content'])['sql']
   assert m[j+1]['content'].startswith(run.query(c,sql))
  assert all(x['model']=='deepseek-flash' for x in z['trace'])
  rows.append((abs(z['answer']-t['gold'])<.005,sum(x['usage']['total_tokens'] for x in z['trace']),z['seconds'],z['trace'][0]['usage']['prompt_tokens'],len(z['trace'])))
 print(a,list(map(statistics.mean,zip(*rows))),statistics.median(x[2] for x in rows))
 if a=='bare':base=rows
 else:
  d=[x[0]-y[0] for x,y in zip(rows,base)]
  r=random.Random(42);b=sorted(sum(r.choices(d,k=20))*5 for _ in range(100000))
  print(d,b[2500],b[97499])
for line in csv.DictReader(open('results/test/scores.csv')):
 i,a=line['id'],line['arm'];z=records[i,a]
 assert float(line['answer'])==z['answer']==json.loads(z['messages'][-1]['content'])['answer']
 assert int(line['correct'])==int(abs(z['answer']-next(t['gold'] for t in local.tasks if t['id']==i))<=.005)
 assert int(line['tokens'])==sum(x['usage']['total_tokens'] for x in z['trace'])
for a in arms[:2]:
 d=[int(abs(records[t['id'],'v2']['answer']-t['gold'])<=.005)-int(abs(records[t['id'],a]['answer']-t['gold'])<=.005) for t in local.tasks]
 n=sum(map(abs,d));print('Exact McNemar vs',a,min(1,2*sum(math.comb(n,k) for k in range(min(d.count(1),d.count(-1))+1))/2**n))
