# Materiales de ciudad y suelo: color normalizado (media gris) con la oclusion dentro y normal+rugosidad
import cv2,numpy as np,os,sys,glob
PH='/home/claude/dl/ph/';OUT='/home/claude/pc/site/data/'
L=['white_plaster_02','concrete_wall_003','brick_wall_09','clay_roof_tiles_02','sandstone_blocks_05','rock_wall_11','stone_wall_05','pavement_06','asphalt_02','concrete_layers_02','red_brick_floor','brown_planks_03','painted_metal_shutter','container_side','ThatchedRoof001A','Grass001','coast_sand_01','coast_sand_03']
lin=lambda a:(a.astype(np.float32)/255)**2.2
def f(n,*k):
    for q in k:
        g=[p for p in glob.glob(f'{PH}{n}/*{q}*.jpg') if 'rough_ao' not in p]
        if g:return cv2.imread(g[0])
S=1024
def carga(n):
    c=cv2.resize(f(n,'_diff_','_Color'),(S,S),interpolation=cv2.INTER_AREA);nn=cv2.resize(f(n,'_nor_gl_','_NormalGL'),(S,S),interpolation=cv2.INTER_AREA);r=cv2.resize(f(n,'_rough_1k','_Roughness'),(S,S))[...,1];a=cv2.resize(f(n,'_ao_1k','_AmbientOcclusion'),(S,S))[...,1]
    return c,nn,r,a
if __name__=='__main__':
    P=[];
    for i,n in enumerate(L):
        c,nn,r,a=carga(n);C=lin(c)*(a[...,None]/255.)**.8
        # quita el degradado de gran escala para que no se note la repeticion
        w=np.pad(C,((S//2,S//2),(S//2,S//2),(0,0)),'wrap');b=cv2.GaussianBlur(cv2.resize(w,(256,256),interpolation=cv2.INTER_AREA),(0,0),16);b=cv2.resize(b,(2*S,2*S),interpolation=cv2.INTER_CUBIC)[S//2:-S//2,S//2:-S//2];m=C.mean((0,1))
        k=.55 if n not in('concrete_wall_003',) else .15;C=C*(m/np.maximum(b,1e-3))**k;m=C.mean((0,1));print(i,n,'media sRGB',(m[::-1]**(1/2.2)*255).round(),'rug',r.mean().round(),'desv',C.std((0,1)).round(3)/m)
        C=C/(m if i not in(3,10,15) else m@np.array([.07,.72,.21]))*.25;D=(np.clip(C,0,1)**(1/2.2)*255).round().astype(np.uint8)
        cv2.imwrite(f'{OUT}c{i}_d.webp',D,[cv2.IMWRITE_WEBP_QUALITY,82])
        N=np.stack([r,nn[...,1],nn[...,2]],-1)   # BGR: azul=rugosidad, verde=ny, rojo=nx
        cv2.imwrite(f'{OUT}c{i}_n.webp',N,[cv2.IMWRITE_WEBP_QUALITY,84]);P.append(cv2.resize(D,(400,400),interpolation=cv2.INTER_AREA))
    while len(P)%6:P.append(np.zeros_like(P[0]))
    cv2.imwrite('mats.jpg',np.vstack([np.hstack(P[i:i+6]) for i in range(0,len(P),6)]))
