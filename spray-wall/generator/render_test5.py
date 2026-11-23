import steel as S, design as D
O='/tmp/claude-0/-home-claude-repo/e08496cb-1f2d-5403-a681-dffccd81bc5b/scratchpad/sw/out/'
html='<html><body style="margin:0;width:1400px">'
for sv in [S.side_frame_elev(), S.strut_drawing()[0], S.hinge_beam_drawing(), S.strongback_drawing(), S.cutting_plan(), S.piece_map(D.PIECES[1])[0]]:
    html+=f'<div style="width:{sv.svg() and sv.w:.0f}mm;border:1px solid #ccc;margin:4px;display:inline-block;vertical-align:top">{sv.svg().replace("<svg ","<svg width=\"100%\" ")}</div>'
open(O+'steel.html','w').write(html+'</body></html>')
