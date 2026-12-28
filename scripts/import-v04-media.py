import json, pathlib, urllib.request, urllib.parse, concurrent.futures, sys, re
root=pathlib.Path(__file__).resolve().parents[1]
items=json.loads((root/'v04/media-manifest.json').read_text(encoding='utf-8'))
def fetch(item):
    target=root/item['path']
    target.parent.mkdir(parents=True,exist_ok=True)
    url=urllib.parse.quote(item['url'],safe=":/?&=%#")
    req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'})
    try:
        with urllib.request.urlopen(req,timeout=60) as r:
            data=r.read(95_000_001)
        if len(data)>95_000_000: raise ValueError('Exceeds safe GitHub file limit')
        if target.suffix=='.mp4':
            if b'ftyp' not in data[:32]: raise ValueError('Invalid MP4 response')
        elif not data.startswith(b'\xff\xd8\xff'): raise ValueError('Invalid JPEG response')
        target.write_bytes(data)
        print(f'OK {target.name}: {len(data)} bytes',flush=True)
        return item
    except Exception as exc:
        print(f'FAILED {target.name}: {exc}',flush=True)
        return None
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
    results=list(pool.map(fetch,items))
page=root/'v04/index.html'
html=page.read_text(encoding='utf-8')
for item in results:
    if item:
        rel=pathlib.PurePosixPath(item['path']).relative_to('v04').as_posix()
        html=html.replace(item['url'],rel)
page.write_text(html,encoding='utf-8')
report=[{'path':item['path'],'success':result is not None} for item,result in zip(items,results)]
(root/'v04/media-import-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(report,ensure_ascii=False))
