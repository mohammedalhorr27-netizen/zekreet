out = {l.split()[0]: l for l in open('/tmp/zk_proto_out.txt').read().splitlines()}
fails = 0
for l in open('expected.txt').read().splitlines():
    name, *rest = l.split(' ', 1); exp = rest[0] if rest else ''
    if out[name].split('lit=')[1] != exp: fails += 1; print('FAIL', out[name][:120])
print(f'{len(out)} cases, {fails} failed')
raise SystemExit(1 if fails else 0)
