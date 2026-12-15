import run,json,tempfile,os
from pathlib import Path
prefix="""with e as (select distinct * from events),
u as (select uid,channel,min(day) s,sum(event='purchase') b,sum(event='view') v,
sum(case when event='purchase' then cents else 0 end) g,sum(case when event='refund' then cents else 0 end) r
from e group by uid),
t as (select u.*,max(event='view' and day=s+1) d1,max(event='view' and day=s+3) d3,
max(event='view' and day=s+7) d7,max(event='view' and day between s+1 and s+7) w,
max(event='purchase' and day>s) later from u join e using(uid,channel) group by uid)
select """
queries="""count(*) from e where event='view'
sum(cents)/100.0 from e where event='purchase' and day=14
100*avg(v>0) from t where b>0
100*avg(d1) from t
sum(r)/100.0 from t
count(distinct uid) from e where event='view' and day=10
count(*) from t where channel='organic' and b=0
100*avg(d3) from t where s<=7
100*avg(r>0) from t where b>0
avg(g)/100 from t
count(distinct uid) from e where event='view' and day between 2 and 6
sum(g)/100.0 from t
100*avg(b>0) from t where v>0
100*avg(d7) from t where s<=7
sum(g-r)/100.0 from t where channel='organic'
count(*)/14.0 from (select distinct uid,day from e where event='view')
100*avg(later) from t where channel='paid'
100*avg(d7) from t where s+7<=14
100.0*sum(r)/sum(g) from t
100.0*sum(case when day>7 then cents else -cents end)/sum(cents*(day<=7)) from e where event='purchase'
count(*) from (select uid,day from e where event='view' group by uid,day having count(*)>=2)
100*(avg(b>0) filter(where channel='paid')-avg(b>0) filter(where channel='organic')) from t
sum(w) from t where s<=7
avg(g-r)/100 from t where b>0
avg(cents)/100 from e where event='purchase' and day between 5 and 10
count(*) from (select uid from e where event='view' group by uid having min(day)<=7 and max(day)>7)
100*avg(v>0 and b=0) from t
100*avg(d1) from t where channel='organic' and s<14
count(*) from t where g>0 and g=r
100.0*sum(g*(b>=2))/sum(g) from t""".splitlines()
tasks=sum([json.loads(Path(s+'.json').read_text()) for s in ['dev','test']],[])
assert len(queries)==len(tasks)==30
for t,q in zip(tasks,queries):
    c=run.db(t['id'])
    x=c.execute(prefix+q).fetchone()[0]
    assert abs(x-t['gold'])<1e-7,(t,x)
    assert 'authorized' in run.query(c,'delete from events')
print('30 independent SQL checks passed. Writes rejected.')
os.environ['MODEL']='offline-mock'
with tempfile.TemporaryDirectory() as d:
    out=Path(d)
    for a,y in zip(['bare','v1','v2'],[284,285,284]):
        def mock(m):
            x={'sql':queries[0].replace('from e ','from events ').join(['select ','']).replace('count(*)','count(distinct eid)')} if len(m)==2 else {'answer':y}
            return {'choices':[{'message':{'content':json.dumps(x)}}],'usage':{'total_tokens':42,'prompt_tokens':20}}
        run.chat=mock
        z=run.run(tasks[0],a)
        assert '284' in z['messages'][3]['content']
        (out/('dev00_'+a+'.json')).write_text(json.dumps(z))
    print('Mock scoring only:')
    run.score(tasks[:1],out)
    assert [r['correct'] for r in run.csv.DictReader((out/'scores.csv').open())]==['1','0','1']
