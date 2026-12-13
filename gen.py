import json,re,sys
src=open('/Users/richard_han/.orca/bots/bot/memory/ai-money-cases.md',encoding='utf-8').read()
cases=[];rounds=[]
cur_round=''
inb=False;buf=[]
for line in src.splitlines():
    if line.startswith('## 第'):
        cur_round=line[3:].strip()
    if line.strip()=='```tsv':
        inb=True;buf=[];continue
    if inb and line.strip()=='```':
        inb=False
        for r in buf:
            f=r.split('\t')
            if len(f)!=13: continue
            cases.append({'time':f[0],'product':f[1],'type':f[2],'region':f[3],'what':f[4],'who':f[5],
                          'evidence':f[6],'period':f[7],'grade':f[8],'limits':f[9],'try':f[10],
                          'source':f[11],'key':f[12],'round':cur_round})
        continue
    if inb: buf.append(line)
seen={}
for c in cases:
    k=c['key']
    if not k: continue
    if k in seen: continue
    seen[k]=1;rounds.append(c)
cases=rounds
def band(g):
    g=g.strip()
    return g[0] if g and g[0] in 'ABCD' else 'C'
for c in cases: c['band']=band(c['grade'])
cases.sort(key=lambda c:c['time'],reverse=True)
json.dump({'updated':'2026-12-13','count':len(cases),'cases':cases},open('data.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
print(len(cases))
