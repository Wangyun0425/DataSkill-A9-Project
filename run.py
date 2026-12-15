import sys,os,json,time,random,urllib.request,sqlite3,hashlib,math,csv
from pathlib import Path
from build import db,schema
def query(c,sql):
    c.execute('pragma query_only=on')
    c.setlimit(sqlite3.SQLITE_LIMIT_LENGTH,100000)
    c.setlimit(sqlite3.SQLITE_LIMIT_SQL_LENGTH,8000)
    c.set_authorizer(lambda op,a,b,*_:sqlite3.SQLITE_OK if op in (sqlite3.SQLITE_SELECT,sqlite3.SQLITE_READ,sqlite3.SQLITE_FUNCTION,sqlite3.SQLITE_RECURSIVE) and b!='load_extension' else sqlite3.SQLITE_DENY)
    end=time.monotonic()+2
    c.set_progress_handler(lambda:int(time.monotonic()>end),1000)
    try:
        cur=c.execute(sql)
        return str(([x[0] for x in cur.description],cur.fetchmany(30)))[:3000]
    except sqlite3.Error as e:return str(e)
    finally:c.set_authorizer(None);c.set_progress_handler(None,0)
def chat(messages):
    payload=dict(model=os.environ['MODEL'],messages=messages,temperature=0,max_tokens=800,thinking={'type':'disabled'})
    req=urllib.request.Request(os.environ['CHAT_URL'],json.dumps(payload).encode(),{'Content-Type':'application/json','Authorization':'Bearer '+os.environ['API_KEY']})
    with urllib.request.urlopen(req,timeout=100) as f:return json.load(f)
base="""You have a read-only SQLite table events("""+schema+"""). Days 1–14 inclusive are completely observed. Each eid is one event and identical replay rows can occur. Each uid has one signup and one channel (paid or organic). Events are signup, view, purchase, refund. Purchase and refund cents are positive amounts. Dn means exactly n days after signup. Return percentages on 0–100 scale, signed differences as requested. Keep at least four decimal places for fractional answers.
Each turn reply with one JSON object only, either {"sql":"SELECT ..."} for up to 30 rows, or {"answer":number,"reason":"brief calculation and evidence"}. You have four turns including the final answer. On the fourth turn answer directly."""
def run(t,arm):
    skill='' if arm=='bare' else Path(arm+'/csv-audit/SKILL.md').read_text()
    m=[dict(role='system',content=base+'\n'+skill),dict(role='user',content=t['question'])]
    c=db(t['id']);start=time.monotonic();trace=[];answer=None
    for j in range(4):
        response=chat(m);trace.append(response)
        x=response['choices'][0]['message']['content'] or ''
        m.append(dict(role='assistant',content=x))
        try:
            obj=json.loads(x.strip().removeprefix('```json').removesuffix('```'))
            if type(obj.get('answer')) in (int,float) and math.isfinite(obj['answer']):
                answer=obj['answer'];break
            msg=query(c,obj['sql'])
        except (ValueError,KeyError,TypeError,AttributeError):msg='Invalid JSON format'
        m.append(dict(role='user',content=msg+'\nTurns remaining: '+str(3-j)))
    return dict(id=t['id'],arm=arm,answer=answer,seconds=time.monotonic()-start,messages=m,trace=trace,
        model=os.environ['MODEL'],skill_bytes=len(skill.encode()),csv_sha256=hashlib.sha256(Path('data/'+t['id']+'.csv').read_bytes()).hexdigest())
def score(tasks,out):
    rows=[];blind=[]
    for t in tasks:
        for a in ['bare','v1','v2']:
            path=out/(t['id']+'_'+a+'.json')
            if not path.exists():continue
            z=json.loads(path.read_text());n=z['answer'];ok=n!=None and abs(n-t['gold'])<=.00500001
            usage=[r.get('usage') or {} for r in z['trace']]
            tokens=sum(u['total_tokens'] for u in usage) if all('total_tokens' in u for u in usage) else None
            rows.append([t['id'],a,t['category'],n,t['gold'],int(ok),tokens,z['seconds'],usage[0].get('prompt_tokens'),z['skill_bytes']])
            blind.append([path.stem,t['question'],json.dumps(z['messages'][2:])])
    def save(name,head,data):
        with open(out/(name+'.csv'),'w',newline='') as f:
            w=csv.writer(f);w.writerow(head.split());w.writerows(data)
    save('scores','id arm category answer gold correct tokens seconds first_prompt_tokens skill_bytes',rows)
    random.Random(319).shuffle(blind)
    save('blind','code question evidence population filters arithmetic explanation failure',[[j,*x[1:],'','','','',''] for j,x in enumerate(blind)])
    save('private_key','code file',[[j,x[0]] for j,x in enumerate(blind)])
    for a in ['bare','v1','v2']:
        r=[x for x in rows if x[1]==a]
        print(a,sum(x[5] for x in r),'correct /',len(r),'completed /',len(tasks),'planned')
if __name__=='__main__':
    action,split=sys.argv[1:3];assert split in ('dev','test')
    tasks=json.loads(Path(split+'.json').read_text());out=Path('results')/split;out.mkdir(exist_ok=True,parents=True)
    if action=='run':
        jobs=[(t,a) for t in tasks for a in sys.argv[3:] or ['bare','v1','v2']]
        random.Random(42).shuffle(jobs)
        for t,a in jobs:
            assert a in ('bare','v1','v2')
            p=out/(t['id']+'_'+a+'.json')
            if not p.exists():
                print(p,flush=True);p.write_text(json.dumps(run(t,a),indent=2))
    score(tasks,out)
