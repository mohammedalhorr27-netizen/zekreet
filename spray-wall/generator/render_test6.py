import steps3d as S
O='/tmp/claude-0/-home-claude-repo/e08496cb-1f2d-5403-a681-dffccd81bc5b/scratchpad/sw/out/'
html='<html><body style="margin:0;width:1500px;display:flex;flex-wrap:wrap">'
for n in range(1,7):
    sv=S.step(n).render(120)
    html+=f'<div style="width:480px;border:1px solid #ccc;margin:4px">{sv.svg().replace("<svg ","<svg width=\"100%\" ")}</div>'
open(O+'steps.html','w').write(html+'</body></html>')
