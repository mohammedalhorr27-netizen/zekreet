# Step 1. Unpack the owner's hold-review HTML (a Claude Design offline bundle) and write gen/gen.mjs, which runs the
# design file's own hold generator in Node and saves gen/holds.json.
# usage: python3 unpack.py "Zekreetboard Hold Review v6 - offline.html"
import re, json, base64, gzip, zlib, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); GEN = os.path.join(HERE, 'gen'); os.makedirs(GEN, exist_ok=True)
s = open(sys.argv[1], encoding='utf-8').read()
block = lambda t: re.search(r'<script type="__bundler/' + t + r'">(.*?)</script>', s, re.S).group(1)
man, tpl = json.loads(block('manifest')), json.loads(block('template'))
for k, v in man.items():
    d = base64.b64decode(v['data'])
    if v.get('compressed'):
        try: d = gzip.decompress(d)
        except Exception: d = zlib.decompress(d)
    if v.get('mime') == 'text/javascript' and d.startswith(b'/**\n * @license') and b"const REVISION" in d[:400]:
        open(os.path.join(GEN, 'three.core.js'), 'wb').write(d)          # three.js core (no renderer needed)
main = re.search(r'<script type="module-deferred">(.*?)</script>', tpl, re.S).group(1)
lines = main.split('\n')
cut = next(i for i, l in enumerate(lines) if l.startswith('let R = null;'))   # stop before the WebGL renders
body = '\n'.join(lines[:cut]).replace("import * as THREE from 'three';", "import * as THREE from './three.core.js';")
body += open(os.path.join(HERE, 'export.mjs')).read()
open(os.path.join(GEN, 'gen.mjs'), 'w').write(body)
print('wrote gen/gen.mjs; now run: node gen/gen.mjs')
