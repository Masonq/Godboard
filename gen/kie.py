import json, os, sys, time, urllib.request, subprocess, functools
print=functools.partial(print,flush=True)
KEY=os.environ['KIE_API_KEY']; B=sys.argv[1]
RAW='https://raw.githubusercontent.com/Masonq/Godboard/'+os.environ.get('GITHUB_SHA','main')+'/'
jobs=json.load(open(f'gen/jobs/{B}.json'))
out=f'gen/out/{B}'; os.makedirs(out,exist_ok=True)
def api(method,url,body=None):
    r=urllib.request.Request(url,data=json.dumps(body).encode() if body else None,method=method,headers={'Authorization':'Bearer '+KEY,'Content-Type':'application/json'})
    return json.load(urllib.request.urlopen(r,timeout=60))
log=[]; tasks={}
for j in jobs['items']:
    inp={'prompt':j['prompt'],'aspect_ratio':j.get('aspect',jobs.get('aspect','1:1')),'resolution':j.get('res',jobs.get('res','1K')),'output_format':'png','image_input':[RAW+p for p in j.get('refs',jobs.get('refs',[]))]}
    if j.get('bg',jobs.get('bg')): inp['background']=j.get('bg',jobs.get('bg'))
    if jobs.get('model','').startswith('gpt-image-2'): inp={'prompt':j['prompt'],'input_urls':inp['image_input'],'aspect_ratio':inp['aspect_ratio'],'resolution':inp['resolution']}
    elif not jobs.get('model','nano-banana-3').startswith('nano-banana'): inp={'prompt':j['prompt'],'image_urls':inp['image_input'],'output_format':'png','image_size':inp['aspect_ratio']}
    for n in range(j.get('n',1)):
        try:
            r=api('POST','https://api.kie.ai/api/v1/jobs/createTask',{'model':jobs.get('model','nano-banana-3'),'input':inp})
            time.sleep(0.7)
            if r.get('code')==200: tasks[r['data']['taskId']]=f"{j['id']}" + (f"_{n}" if j.get('n',1)>1 else '')
            else: log.append(f"{j['id']}: create {r}")
        except Exception as e: log.append(f"{j['id']}: create err {e}")
t0=time.time(); pending=dict(tasks)
while pending and time.time()-t0<1500:
    time.sleep(10); print('pending',len(pending),int(time.time()-t0))
    for tid,name in list(pending.items()):
        time.sleep(0.6)
        try: d=api('GET','https://api.kie.ai/api/v1/jobs/recordInfo?taskId='+tid)['data']
        except Exception as e: continue
        if d['state']=='success':
            for k,u in enumerate(json.loads(d['resultJson'])['resultUrls']):
                urllib.request.urlretrieve(u,f"{out}/{name}{'' if k==0 else '_'+str(k)}.png")
            print(name,'ok'); log.append(f"{name}: ok {d.get('creditsConsumed')} cr {d.get('costTime')}ms"); del pending[tid]
        elif d['state']=='fail': print(name,'FAIL',d.get('failMsg')); log.append(f"{name}: FAIL {d.get('failCode')} {d.get('failMsg')}"); del pending[tid]
for tid,name in pending.items(): log.append(f'{name}: timeout {tid}')
try: log.append('balance: '+json.dumps(api('GET','https://api.kie.ai/api/v1/chat/credit')))
except Exception as e: log.append(f'balance err {e}')
open(f'{out}/log.txt','w').write('\n'.join(log)+'\n'); print('\n'.join(log))
