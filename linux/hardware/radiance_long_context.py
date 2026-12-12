"""One independent synthetic record retrieval per prompt length on an isolated server."""
import hashlib, json, random, sys, time, urllib.request
from pathlib import Path
out=Path(sys.argv[1])
def post(path, obj):
    request=urllib.request.Request('http://127.0.0.1:10210'+path,json.dumps(obj).encode(),{'Content-Type':'application/json'})
    with urllib.request.urlopen(request,timeout=900) as resp:
        return json.load(resp)
for target in (32768,65536,130560):
    rand=random.Random(target+7900)
    alphabet='ABCDEFGHJKLMNPQRSTUVWXYZ23456789'
    def code(): return ''.join(rand.choices(alphabet,k=12))
    wanted=['ORCHID','CYPRESS','MARBLE']
    keys=[code() for _ in wanted]
    records=[f'Batch {i:05d} | station {code()} | reference {code()} | quantity {rand.randrange(500)}\n' for i in range(8500)]
    def prompt(n):
        lines=records[:n]
        for key,name,pos in zip(keys,wanted,[.05,.5,.95]):
            i=int(n*pos)
            lines[i]=f'Batch {i:05d} | station {name} | reference {key} | quantity 20\n'
        text=f'Inventory audit {target}. Look up the reference codes for ORCHID, CYPRESS and MARBLE in this ledger.\n'+''.join(lines)+'\nReturn only the three reference codes for ORCHID, CYPRESS and MARBLE in that order, separated by spaces. Do not include labels or explanations.'
        return dict(model='qwen4-35b-radiance',messages=[dict(role='user',content=text)],chat_template_kwargs={'enable_thinking':False})
    n=target//32
    for _ in range(5):
        req=prompt(n)
        count=post('/tokenize',req)['count']
        if abs(count-target)<48:break
        n=round(n*target/count)
    assert abs(count-target)<48 and count+128<=131072,(count,target)
    req.update(temperature=0,max_tokens=128,stream=False)
    print('Starting',target,count,flush=True)
    t=time.monotonic()
    data=post('/v1/chat/completions',req)
    elapsed=time.monotonic()-t
    answer=data['choices'][0]['message']['content'].strip()
    usage=data['usage']
    row=dict(target=target,count=count,usage=usage,seconds=round(elapsed,3),expected=keys,answer=answer,
             exact=answer.split()==keys,found=[k in answer for k in keys],finish=data['choices'][0]['finish_reason'],
             sha256=hashlib.sha256(req['messages'][0]['content'].encode()).hexdigest())
    (out/f'long-{target}.json').write_text(json.dumps(row,indent=2))
    print(target,usage['prompt_tokens'],row['seconds'],row['exact'],row['found'])
    assert abs(usage['prompt_tokens']-count)<48, 'possible truncation'
