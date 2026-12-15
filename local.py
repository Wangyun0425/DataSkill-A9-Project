import os,sys,random,getpass,json,hashlib,urllib.error,zipfile,time
from pathlib import Path
import run
os.chdir(Path(__file__).resolve().parent)
os.environ.update(MODEL='deepseek-flash',CHAT_URL='https://api.deepseek.com/chat/completions')
stage=sys.argv[1] if len(sys.argv)>1 else 'dev'
if stage not in ['dev','v2','test','check']:sys.exit('Use dev, v2, test or check')
split='test' if stage=='test' else 'dev'
out=Path('results')/split
out.mkdir(exist_ok=True,parents=True)
tasks=json.loads(Path(split+'.json').read_text())
arms={'dev':['bare','v1'],'v2':['v2'],'test':['bare','v1','v2'],'check':[]}[stage]
def key():
    if 'API_KEY' not in os.environ:
        token=os.getenv('DEEPSEEK_API_KEY') or getpass.getpass('DeepSeek API Key（输入不显示，回车确认）: ').strip()
        if not token:sys.exit('未输入密钥')
        os.environ['API_KEY']=token
def fingerprint(a):
    h=hashlib.sha256()
    for p in ['run.py','local.py','build.py',split+'.json']+['data/'+t['id']+'.csv' for t in tasks]+([] if a=='bare' else [a+'/csv-audit/SKILL.md']):
        h.update(Path(p).read_bytes())
    return h.hexdigest()
def main():
    if stage=='check':
        key()
        r=run.chat([dict(role='user',content='Reply with OK only.')])
        print('连接成功',r['model'],r['choices'][0]['message']['content'][:60]);return
    jobs=[(t,a) for t in tasks for a in arms]
    random.Random(42).shuffle(jobs)
    ids={a:fingerprint(a) for a in arms}
    for i,(t,a) in enumerate(jobs,1):
        p=out/(t['id']+'_'+a+'.json')
        if p.exists():
            if json.loads(p.read_text()).get('signature')!=ids[a]:sys.exit('版本发生变化，请先归档对应旧结果 '+str(p))
            continue
        key()
        print(f'[{i}/{len(jobs)}] {p.stem}',flush=True)
        z=run.run(t,a);z.update(signature=ids[a],timestamp=time.time())
        tmp=p.with_suffix('.tmp');tmp.write_text(json.dumps(z,indent=2));tmp.replace(p)
    run.score(tasks,out)
    dest='A9_'+stage+'_results.zip'
    with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED) as w:
        for p in sorted(out.iterdir()):
            if p.suffix in ('.json','.csv'):w.write(p)
    print('结果包',dest)
if __name__=='__main__':
    try:main()
    except urllib.error.HTTPError as e:
        sys.exit('HTTP '+str(e.code)+' '+{401:'请检查密钥',402:'请检查余额',429:'请求限速，稍后重试'}.get(e.code,'请核对模型与服务状态')+'。已完成任务保留。')
    except (urllib.error.URLError,TimeoutError,ConnectionError) as e:sys.exit('连接失败，检查网络后重跑即可。'+str(e))
