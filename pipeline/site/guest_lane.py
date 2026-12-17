"""Move the guest-house road off the entrance. Preserve its width and endpoint intersections."""
def shift(x,y):
    if not 265.6323<x<333.9527:return 0.
    old=300.9493-(x-265.6323)*2.8971/68.3204
    weight=max(0.,min(1.,(12-abs(y-old))/6.5))
    if x<284:z=300.9493+(293.599-300.9493)*(x-265.6323)/(284-265.6323)
    elif x>322:z=293.079+(298.0522-293.079)*(x-322)/(333.9527-322)
    else:z=293.599-(x-284)*.520/38
    return (z-old)*weight
def adjust(a,key,H):
    if key not in ('edge','asphalt','plain','side','granite'):return
    for j in range(len(a)):
        x,y=a[j,:2];d=shift(x,y)
        if not d:continue
        a[j,1]+=d
        a[j,2]+=H(x,y+d)-H(x,y)
        if key!='plain':a[j,5]-=d/{'edge':3.2,'asphalt':3,'side':2.4,'granite':2}[key]

