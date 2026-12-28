import json, pathlib, urllib.request, concurrent.futures
root = pathlib.Path(__file__).resolve().parents[1]
items = json.loads((root / 'assets' / 'manifest.json').read_text(encoding='utf-8'))
def download(item):
    target = root / item['path']
    target.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(item['url'], headers={'User-Agent':'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=35) as r:
        data = r.read(20_000_001)
    if len(data)>20_000_000 or not (data.startswith(b'\xff\xd8\xff') or data.startswith(b'\x89PNG\r\n\x1a\n')):
        raise ValueError('Not a supported image: '+item['path'])
    target.write_bytes(data)
    print(item['path'],len(data))
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
    list(pool.map(download,items))
