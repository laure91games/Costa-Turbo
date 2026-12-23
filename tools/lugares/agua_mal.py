from comun import *
C=(-20,100);D=json.load(open('mal.json'));n=2048;I=np.zeros((n,n),np.uint8)
for e in D['O']:
    u=e[1]
    if u.get('nat')=='coastline' or u.get('mm') in('quay','pier','breakwater'):
        for a in lineas(e,C):print(u.get('nat'),u.get('mm'),u.get('n'),len(a),a[0].round(),a[-1].round());cv2.polylines(I,[px(a,n)],False,255 if u.get('nat') else 120,1,cv2.LINE_4,4)
cv2.imwrite('/tmp/ag.png',cv2.resize(cv2.dilate(I,np.ones((3,3)))[::-1,::-1],(1200,1200),interpolation=cv2.INTER_AREA))
