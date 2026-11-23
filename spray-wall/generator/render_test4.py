import details as T
O='/tmp/claude-0/-home-claude-repo/e08496cb-1f2d-5403-a681-dffccd81bc5b/scratchpad/sw/out/'
html='<html><body style="margin:0;display:flex;flex-wrap:wrap;gap:10px;width:1400px">'
for f in [T.tnut_detail, T.led_detail, T.seam_detail, T.hinge_detail, T.cleat_detail, T.lug_detail]:
    html+=f'<div style="width:300px;border:1px solid #ccc">{f().svg().replace("<svg ","<svg width=\"100%\" ")}</div>'
open(O+'details.html','w').write(html+'</body></html>')
