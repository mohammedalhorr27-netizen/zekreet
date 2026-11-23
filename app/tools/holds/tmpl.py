# Left half A..F + G for each row (row 19 first). Right half mirrors A..F.
# J jug  U undercling jug  M mini-jug  E training edge  C crimp  S sloper  P pinch  K pocket
# X macro (monolith)  f foot-band low-profile hold  d foot-band dome  . empty
T = {
19: 'J.M.JEJ',
18: '.JME.SM',
17: 'J..S..J',
16: 'SM.EP.E',
15: '.CJEMKK',
14: 'SMEC.MJ',
13: 'CMPSJJK',
12: 'JECJKCS',
11: 'MKSE.CJ',
10: 'ECJMP.X',
 9: 'MSE.JCP',
 8: 'CSMK.EJ',
 7: 'E.JSCPS',
 6: 'MC.JM.S',
 5: 'J.M.EMJ',
 4: '.EMU.SP',
 3: '.f..f.d',
 2: '.f.f.f.',
 1: 'f.f.f.f',
}
def full(row):
    s = T[row]; return s[:6] + s[6] + s[:6][::-1]
if __name__ == '__main__':
    import collections
    cnt = collections.Counter(); g = collections.Counter()
    for r in range(19, 0, -1):
        f = full(r); print(f'{r:2} {" ".join(f)}  {sum(ch != "." for ch in f)}')
        for ch in f:
            if ch != '.': cnt[ch] += 1
        if T[r][6] != '.': g[T[r][6]] += 1
    print('   ' + ' '.join('ABCDEFGHIJKLM'))
    print(dict(cnt), 'total', sum(cnt.values())); print('G singles', dict(g))
