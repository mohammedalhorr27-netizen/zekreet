import model3d as M
O='/tmp/claude-0/-home-claude-repo/e08496cb-1f2d-5403-a681-dffccd81bc5b/scratchpad/sw/out/'
open(O+'iso_front.svg','w').write(M.build(30).render(200).svg())
open(O+'iso_back.svg','w').write(M.build(20, parts=('base','panel','struts'), view='back', panel_parts={'ply','joists','plates','strongback','backers'}).render(200).svg())
