import local, json, hashlib, run, sys
from pathlib import Path
if local.stage!='v2':sys.exit('Use python3 next_stage.py v2')
for t in local.tasks:
    for a in ['bare','v1']:
        z=json.loads((local.out/(t['id']+'_'+a+'.json')).read_text())
        assert z['signature']==local.fingerprint(a)
        assert z['csv_sha256']==hashlib.sha256(Path('data/'+t['id']+'.csv').read_bytes()).hexdigest()
        c=run.db(t['id'])
        assert z['messages'][3]['content'].startswith(run.query(c,json.loads(z['messages'][2]['content'])['sql']))
print('Verified 20 prior records')
local.main()
