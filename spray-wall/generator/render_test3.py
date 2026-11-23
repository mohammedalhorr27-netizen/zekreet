import d2
O='/tmp/claude-0/-home-claude-repo/e08496cb-1f2d-5403-a681-dffccd81bc5b/scratchpad/sw/out/'
s,_=d2.side_view(40, ghost=[0,10,20,30]); open(O+'side40.svg','w').write(s.svg())
s,_=d2.plan_view(); open(O+'plan.svg','w').write(s.svg())
s,_=d2.back_frame(); open(O+'back.svg','w').write(s.svg())
s,_=d2.front_panel(); open(O+'front.svg','w').write(s.svg())
