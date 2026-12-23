import json,sys,cv2,numpy as np
k,R=sys.argv[1],float(sys.argv[2]);D=json.load(open(k+'.json'));n=1500;I=np.zeros((n,n,3),np.uint8);I[:]=(60,40,20)
def dec(g):
    a=np.array(g,float).reshape(-1,2).cumsum(0)/10;return a
P=lambda a:np.round(np.column_stack([(-a[:,0]/R*.5+.5)*n,(-a[:,1]/R*.5+.5)*n])*16).astype(np.int32)
def geoms(e):
    return [dec(e[2][0])] if e[0]==1 else ([dec(g[1]) for g in e[2]] if e[0]==2 else [])
for e in D['O']:
    u=e[1]
    for a in geoms(e):
        if len(a)<2:continue
        q=[P(a)]
        if u.get('nat')=='coastline':cv2.polylines(I,q,False,(0,255,255),2,cv2.LINE_AA,4)
        elif u.get('mm') in('breakwater','pier','quay','groyne'):cv2.polylines(I,q,False,{'breakwater':(0,140,255),'pier':(255,0,255),'quay':(0,255,0)}.get(u['mm'],(255,255,255)),2,cv2.LINE_AA,4)
        elif u.get('nat')=='water':cv2.polylines(I,q,False,(255,160,60),2,cv2.LINE_AA,4)
        elif u.get('nat')=='beach':cv2.polylines(I,q,False,(120,220,250),1,cv2.LINE_AA,4)
        elif 'b' in u:
            h=float(str(u.get('h',0)).split()[0].replace(',','.') or 0) if u.get('h') else 3.2*float(str(u.get('l','2')).split(';')[0].replace(',','.') or 2);c=min(255,60+int(h*5));cv2.fillPoly(I,q,(c,c,c),cv2.LINE_AA,4)
        elif 'hw' in u:cv2.polylines(I,q,False,(70,70,110),1,cv2.LINE_AA,4)
        elif u.get('mm')=='bridge' or 'br' in u:cv2.polylines(I,q,False,(80,80,255),2,cv2.LINE_AA,4)
for v in range(-1400,1401,200):
    p=int((-v/R*.5+.5)*n);cv2.putText(I,str(v),(p,12),0,.4,(255,255,255),1);cv2.putText(I,str(v),(2,p),0,.4,(255,255,255),1);cv2.line(I,(p,0),(p,n),(90,70,50),1);cv2.line(I,(0,p),(n,p),(90,70,50),1)
cv2.imwrite(f'{k}.png',I)
for e in D['O']:
    if e[1].get('n') and ('b' in e[1] or 'mm' in e[1] or 'hi' in e[1]):
        a=geoms(e)
        if a and (e[1].get('h') or e[1].get('l') or 'mm' in e[1]) and float(re.sub('[^0-9.]','',str(e[1].get('h') or 0)) or 0)>28 if False else False:print(e[1]['n'])
