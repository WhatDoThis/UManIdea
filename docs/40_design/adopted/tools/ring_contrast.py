def L(h):
    h=h.lstrip('#');r=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    r=[c/12.92 if c<=0.04045 else ((c+0.055)/1.055)**2.4 for c in r]
    return 0.2126*r[0]+0.7152*r[1]+0.0722*r[2]
def cr(a,b):
    x,y=sorted([L(a),L(b)],reverse=True);return (x+0.05)/(y+0.05)
print('warn plate',round(cr('#ffd54a','#1d1b18'),2),'warn blank',round(cr('#ffd54a','#2b2824'),2))
ink={'R':'#ff3d6e','B':'#4a86ff','Y':'#fff04a','G':'#2fd6b0','P':'#e9a6ff','O':'#ff8f1f'}
for k,v in ink.items():
    print(k,'outer',round(cr('#fffdf8',v),2),'inner',round(cr('#1d1b18',v),2),'outer-vs-plate',round(cr('#fffdf8','#1d1b18'),2))
