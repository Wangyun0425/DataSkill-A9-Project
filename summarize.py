import csv,statistics
for split in ('dev','test'):
 with open('results/'+split+'/scores.csv') as f: data=list(csv.DictReader(f))
 for a in ('bare','v1','v2'):
  r=[x for x in data if x['arm']==a]
  assert len(set(x['id'] for x in r))==len(r)==(10 if split=='dev' else 20)
  print(split,a,sum(int(x['correct']) for x in r),'/',len(r),'mean tokens, seconds, first prompt delta',*[round(statistics.mean(float(x[k]) for x in r),4) for k in ('tokens','seconds')],statistics.mean(int(x['first_prompt_tokens'])-int(y['first_prompt_tokens']) for x in r for y in data if y['id']==x['id'] and y['arm']=='bare'))
