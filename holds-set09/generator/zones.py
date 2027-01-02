"""Interior density regions for offline estimates in local mm. No physical validation."""
def band(H,version=1):
    p=H.p
    if H.so:return None
    a=H.w/2+5
    if version==3:
        if H.t=='pinch':return (-65,65,-34,34,0,H.P-7)
        if H.t=='sloper':return (-78,78,5,80,0,H.P-6)
        return (-a-14,a+14,3.0,H.Y+28,0,H.P+2)
    if H.t=='pinch':
        return (-58,58,-23,23,0,14) if version==1 else (-58,58,-31,31,0,20)
    if H.t=='sloper':
        return (-64,64,25,78,0,13) if version==1 else (-64,64,15,78,0,22)
    z=p['base']+p['b']
    if version==2:return (-a-4,a+4,H.Y-19,H.Y+24,0,z+10)
    if H.t in ('crimp','edge','fingeredge'):
        return (-a,a,H.Y-14,H.Y+18,0,z+6)
    return (-a,a,H.Y-12,H.Y+12,z-6,z+7)
