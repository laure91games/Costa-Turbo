// Lugares reales: edificios a partir de su planta (OpenStreetMap), muelles, tejados, palmeras y barrios lejanos
import * as THREE from 'three';
import {WORLD,LITE,T as TS} from './gl.js';
import {W,S,hAt,tAt,rng,clamp,trackDist,nearest,course} from './world.js';
const CE=LITE?.5:1; // hasta dónde se modelan balcones, cornisas y azoteas
export const HEX=h=>{const n=parseInt(h.slice(1),16);return[n>>16&255,n>>8&255,n&255]};
// materiales fotográficos (cD, cN) y módulos de fachada (mD, mN): ver tools/lugares/tx
// superficies: 0 fachada, 1 azotea, 2 teja, 3 liso, 4 barandilla, 5 luz, 6 muelle, 7 pavimento, 8 sillería, 9 chapa, 10 brezo, 11 hierro, 12 vidrio de color, 13 ladrillo, 14 madera, 15 toldo
export const K={FACH:0,AZOT:1,TEJA:2,LISO:3,BARRA:4,LUZ:5,MUELLE:6,PAVI:7,PIEDRA:8,CHAPA:9,BREZO:10,HIERRO:11,VIDRIO:12,LADR:13,MADERA:14,TOLDO:15};
const GL=`varying vec3 vW,vN;varying vec4 vA,vB;varying vec3 vC;`;
const FS=`precision highp float;precision highp sampler2DArray;${WORLD}${GL}uniform float clip,luz,pie;uniform vec3 tri[2];uniform sampler2DArray cD,cN,mD,mN;
vec2 Dx,Dy;vec3 Px,Py;float Fd=0.;vec3 Tgn(vec3 N){return normalize(vec3(N.z,0.,-N.x)+1e-5);}
float h1(float n){return fract(sin(n*12.9898+4.1414)*4375.5453);}float h2(vec2 p){p=fract(p*vec2(.1031,.1130)+.17);p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x*7.3+p.y);}
float chorro(vec2 p){return smoothstep(.45,.80,texture2D(noi,p).a)*smoothstep(.38,.70,texture2D(noi,p*vec2(.17,.31)+.4).a);}
vec3 kc(float l,vec2 q,float e){return textureGrad(cD,vec3(q/e,l),Dx/e,Dy/e).rgb*4.;}
vec3 kn(float l,vec2 q,float e){${LITE?'if(Fd>80.)return vec3(0.,0.,.85);':''}vec3 t=textureGrad(cN,vec3(q/e,l),Dx/e,Dy/e).rgb;return vec3(t.rg*2.-1.,t.b);}
// relieve: base tangente a partir de las derivadas de la posición y de las coordenadas de la pieza
vec3 rel(vec3 N,vec2 n){vec3 a=cross(Py,N),b=cross(N,Px),T=a*Dx.x+b*Dy.x,B=a*Dx.y+b*Dy.y;float m=inversesqrt(max(max(dot(T,T),dot(B,B)),1e-20));return normalize(N*sqrt(max(1.-dot(n,n),.05))+(T*n.x+B*n.y)*m);}
const vec3 RC[17]=vec3[17](vec3(.475,.95,2.15),vec3(.475,.95,2.15),vec3(.475,.95,2.15),vec3(.475,.95,2.15),vec3(.525,.14,2.64),vec3(.525,.95,2.65),vec3(.525,.08,2.3),vec3(.7,1.,2.3),vec3(.7,1.,2.3),vec3(.7,1.,2.3),vec3(1.2,.05,2.65),vec3(1.2,.05,2.65),vec3(.5,.02,2.22),vec3(.75,.02,2.72),vec3(1.25,.0,2.4),vec3(.525,.08,2.3),vec3(1.1,.06,2.24));
const float AN[17]=float[17](1.2,1.3,1.98,1.4,1.7,1.7,1.45,1.8,1.6,1.75,2.85,2.95,1.5,2.,2.9,1.5,2.3);
const vec3 PE[6]=vec3[6](vec3(.80,.79,.75),vec3(.66,.60,.47),vec3(.075,.15,.085),vec3(.20,.105,.05),vec3(.36,.37,.37),vec3(.06,.12,.22));
void fachada(inout vec3 al,inout vec3 N,inout float ro,inout float sp,inout vec3 em,vec3 V,float E,float sd){
 vec3 N0=N,Tg=vec3(N0.z,0.,-N0.x),base=al;vec3 vt=vec3(dot(V,Tg),V.y,max(dot(V,N0),.16));float L=vA.z,H=vA.w,u=vA.x,v=vA.y,px=max(fwidth(u),fwidth(v))*.8;
 float fh0=E<.5?2.95:E<1.5?3.7:2.9,par=E>1.5&&E<2.5?.7:1.,nf=max(1.,floor((H-par)/fh0+.35)),fh=(H-par)/nf,bw0=2.+floor(vB.w+.5)*.01,nb=floor((L-.4)/bw0);
 float g1=fract(sd*.137),g2=fract(sd*.271),g3=fract(sd*.531),g4=fract(sd*.7177);
 float n1=texture2D(noi,vec2(u/9.+sd*.37,v/11.)).a,st=texture2D(noi,vec2(u/3.1+sd*.61,v/19.)).a*.55+texture2D(noi,vec2(u/11.+sd*.3,v/29.)).a*.45,n3=texture2D(noi,vec2(u,v)/2.3+sd*.13).r;
 // revoco, revoco viejo o ladrillo
 bool lad=base.r>base.b*2.6&&base.r<.42&&E<1.5;vec2 q0=vec2(u,v)+sd*vec2(1.37,.73);vec3 m,mn;
 if(lad){m=kc(2.,q0,2.2);mn=kn(2.,q0,2.2);m=mix(vec3(dot(m,vec3(.33))),m,1.25);}
 else{vec3 a=kc(0.,q0,3.1),b=kc(1.,q0*vec2(1.,.8)+n1,5.3);float w=smoothstep(.46,.78,n1*.75+.35*st-(v/H-.5)*.12)*(E<.5?.35:E<1.5?.55:.34)*(g3<.55?1.:.35);m=mix(mix(vec3(1.),a,E<1.5?.55:.40),clamp(b,0.,1.35),w);mn=mix(kn(0.,q0,3.1),kn(1.,q0,5.3),w);}
 al*=m*(.90+.16*n1)*(1.-(E>1.5?.10:.20)*smoothstep(.50,.82,st)*smoothstep(H+1.,H*.25,v));
 bool tr=E>.5&&E<1.5&&g1<.66;vec3 tc=tri[g2<.62?0:1];if(E>1.5&&E<2.5)tc=g2<.35?vec3(.30,.28,.24):g2<.6?vec3(.12,.22,.36):g2<.8?vec3(.44,.27,.10):vec3(.62,.60,.55);
 if(tr&&v<1.05&&v>-.8)al=tc*m*(.8+.3*n1);if(E>1.5&&E<2.5&&v<.55&&v>-.5&&g4<.45)al=tc*m*.9;
 al*=mix(.55,1.,smoothstep(-.2,1.6,v+n1*.8));{float c=H-par-v;if(c>0.)al*=1.-.45*exp(-c*2.8)*(.6+.8*st);}
 N=rel(N0,mn.xy*(lad?1.:.75));ro=mix(.92,mn.z,.5);
 if(nb<1.||v<0.||v>nf*fh)return;
 float bw=(L-.4)/nb,x=(u-.2)/bw,i=clamp(floor(x),0.,nb-1.),fx=(x-i-.5)*bw,j=min(floor(v/fh),nf-1.),fy=v-j*fh,r1=h2(vec2(i+sd*1.7,j*3.1+sd)),r2=h2(vec2(j+sd*.7,i*2.3+7.)),r3=h2(vec2(i*1.3+sd,sd+3.)),r4=h2(vec2(i*3.7+j,sd*.37+j*1.9));
 bool pb=j<.5;int F=16,B=9;float on=1.;vec3 pc=PE[int(g3*5.99)];
 if(E<.5){if(pb){if(r3<.16){F=16;B=12;}else if(r3<.34){F=14;B=15;}else if(r3<.66){F=10;B=r1<.5?13:14;}else{F=11;B=r1<.5?14:13;}}
  else if(r3<.42||g1<.12){F=r4<.24?7:g2<.34&&r4<.62?9:8;B=r2<.34?1:r2<.70?2:r2<.84?3:1;}else{F=16;B=r2<.55?9:10;}pc=mix(pc,PE[0],step(.5,g4));}
 else if(E<1.5){if(pb){if(r3<.20){F=13;B=12;}else if(r3<.42){F=13;B=r1<.5?14:13;}else if(r3<.56){F=12;B=11;}else if(r3<.70&&bw>2.4){F=11;B=14;}else{F=5;B=r1<.5?0:4;}}
  else{F=g3<.62||r3<.35?4:5;if(F==4)B=r2<.26?5:r2<.50?6:r2<.72?8:7;else B=r2<.5?0:r2<.8?4:17;}pc=g4<.5?PE[2]:g4<.8?PE[3]:PE[0];if(pb&&B==11)pc=PE[3];}
 else if(E<2.5){on=step(pb?.10:.16,r1);if(pb&&r3<.30){F=r4<.4?12:6;B=11;}else if(pb&&r3<.36){F=14;B=15;}else if(!pb&&r3>.62){F=15;B=r2<.45?5:r2<.75?6:7;}else{F=r4<.24?0:r4<.52?1:r4<.76?2:3;B=r2<.42?0:r2<.70?4:r2<.86?17:0;}pc=g4<.34?PE[3]:g4<.56?PE[2]:g4<.74?PE[5]:PE[0];}
 else{B=16;pc=PE[4];}
 vec3 R=RC[F];if(E>2.5)R=vec3(bw*.5-.04,.05,fh-.25);float sx=min(1.,(bw-.06)/AN[F]),sy=min(1.,(fh-.02)/(R.z+.45));if(E>2.5)sx=sy=1.;R*=vec3(sx,sy,sy);
 float dp=F==16?.16:F==10||F==11?.12:F==14?.16:F==13?.32:.20;
 // frente: recercado, reja, toldo...
 vec4 fr=vec4(0.);vec3 fn=vec3(.5,.5,0.);if(F<16&&on>.5){vec2 f=vec2(fx/sx/3.2+.5,fy/sy/3.2);if(f.x>.002&&f.x<.998&&f.y>.002&&f.y<.998){vec2 e=1./(3.2*vec2(sx,sy));fr=textureGrad(mD,vec3(f,float(18+F)),Dx*e,Dy*e);fn=textureGrad(mN,vec3(f,float(18+F)),Dx*e,Dy*e).rgb;}}
 // hueco con fondo real: jambas, dintel y sombra del sol dentro
 float d=min(R.x-abs(fx),min(fy-R.y,R.z-fy)),a=smoothstep(-px,px,d)*on;
 if(a>.003){vec2 q=vec2(fx,fy)-vt.xy/vt.z*dp;vec2 cq=vec2(clamp(q.x,-R.x,R.x),clamp(q.y,R.y,R.z)),ex=abs(q-cq);float jb=smoothstep(0.,px+.004,max(ex.x,ex.y));
  vec2 b=vec2(cq.x/(2.*R.x)+.5,(cq.y-R.y)/(R.z-R.y)),e=1./vec2(2.*R.x,R.z-R.y);if(h1(i*7.+j*13.+sd)<.5&&B!=13)b.x=1.-b.x;b=clamp(b,.003,.997);
  vec4 t=textureGrad(mD,vec3(b,float(B)),Dx*e,Dy*e);vec3 n=textureGrad(mN,vec3(b,float(B)),Dx*e,Dy*e).rgb;vec3 c=mix(t.rgb,t.rgb*pc/.60,n.b);if(B==5||B==14||B==4)c=mix(t.rgb,t.rgb*(g4<.5?vec3(1.):vec3(.55,.5,.45)),n.b);
  float gl=t.a;gl=gl<.02?0.:gl;c*=mix(1.,.62+.5*r1,gl);vec3 Nv=normalize(N0+Tg*((n.r*2.-1.)*(1.-gl)+(r1-.5)*.05*gl)+vec3(0.,(n.g*2.-1.)*(1.-gl)+(r2-.5)*.04*gl,0.));
  vec3 jn=ex.x>ex.y?-sign(q.x)*Tg:vec3(0.,q.y>R.z?-1.:1.,0.);vec3 jc=base*m*(q.y>R.z?.62:.85);
  vec3 s=vec3(dot(sun,Tg),sun.y,dot(sun,N0));float sh=1.;if(s.z>.02){vec2 o=cq+s.xy/s.z*dp;float k=min(R.x-abs(o.x),min(o.y-R.y,R.z-o.y));sh=mix(smoothstep(-.03,.03,k),.72,smoothstep(.15,.6,px));}
  float ao=mix(.62,1.,smoothstep(0.,.22,min(R.x-abs(cq.x),R.z-cq.y)));
  float enc=step(1.-luz,r1*.55+r2*.45+(pb&&E<2.5&&(B==13||B==14)?.34:0.)+(E>2.5?.4:0.));em+=(c*3.+.05)*vec3(1.,.56,.24)*(.6+.7*r3)*enc*a*gl*(1.-jb)*(1.-fr.a);
  vec3 vd=mix(c*ao,jc*.8,jb);al=mix(al,vd,a);ro=mix(ro,mix(mix(.62,.05,gl),.9,jb),a);sp=mix(sp,mix(mix(.45,1.,gl),.4,jb),a);N=normalize(mix(N,mix(Nv,jn,jb),a));gSh=mix(1.,mix(sh,.55+.45*sh,jb),a);}
 if(fr.a>.004){vec3 tn=E>.5&&E<1.5?(tr?tc:vec3(.60,.57,.50)):F==2?pc:F==9||F==11?(g2<.3?vec3(.05,.22,.12):g2<.55?vec3(.07,.16,.34):g2<.8?vec3(.42,.06,.04):vec3(.50,.36,.10)):F==10?pc:tc;if(E>.5&&E<1.5&&F==11)tn=vec3(.40,.30,.12);
  vec3 c=mix(fr.rgb,fr.rgb*tn/.60,fn.b);al=mix(al,c,fr.a);ro=mix(ro,.78,fr.a);sp=mix(sp,.4,fr.a);vec2 f=fn.rg*2.-1.;N=normalize(mix(N,normalize(N0*sqrt(max(1.-dot(f,f),.05))+Tg*f.x+vec3(0.,f.y,0.)),fr.a));gSh=mix(gSh,1.,fr.a);}}
void main(){${LITE?'':'if(vW.y<clip)discard;'}vec3 V=cameraPosition-vW;float D=length(V);V/=D;Fd=D;vec3 N=normalize(vN);bool bk=dot(N,V)<0.;if(bk)N=-N;vec3 Ng=N,al=vC*vC,em=vec3(0.),mn;float al4=1.,k=floor(vB.z+.5),E=floor(vB.y+.5),sd=floor(vB.x+.5),ro=.88,sp=.5,ao=1.,tl=0.;
 vec2 q=vA.xy;Dx=dFdx(q);Dy=dFdy(q);Px=dFdx(vW);Py=dFdy(vW);
 float n1=texture2D(noi,vW.xz/31.+vW.y/47.).a,n2=texture2D(noi,vec2(vA.x+vA.y*.3,vA.y)/4.7+sd*.11).a,n3=texture2D(noi,vW.xz/1.3+vW.y/1.1).r;float px=max(fwidth(vA.x),fwidth(vA.y));
 if(k<.5){if(bk)al*=.8;else fachada(al,N,ro,sp,em,V,E,sd);}
 else if(k<1.5){bool rj=al.r>al.b*1.9;float l=rj?10.:fract(sd*.37)<.5?17.:9.,e=rj?2.4:l>10.?2.6:3.4;vec3 m=kc(l,q,e);mn=kn(l,q,e);al=(rj?m*vec3(.30,.215,.165)*1.25:al*mix(vec3(1.),m,.8))*(.62+.62*n1)*(.85+.3*n2);al=mix(al,vec3(.05,.05,.045),smoothstep(.60,.85,n2)*.45);N=rel(N,mn.xy*.8);ro=mn.z;}
 else if(k<2.5){vec2 p=q+vec2(sd*.61,sd*.37);vec3 m=kc(3.,p,4.4);mn=kn(3.,p,4.4);float t=fract(sd*.173);al=m*mix(vec3(.20,.18,.165),vec3(.27,.255,.24),t)*(.72+.55*n1);al=mix(al,vec3(dot(al,vec3(.4)))*vec3(1.,.93,.78),.22+.3*smoothstep(.45,.8,n2));N=rel(N,mn.xy*1.1);ro=.92;}
 else if(k<3.5){if(E>20.&&E<61.){al*=.93+.10*n2;al*=1.-.16*smoothstep(.55,.85,chorro(vec2(vA.x/1.7+vW.x*.07,vW.y/7.)))*(1.-abs(Ng.y));ro=max(.25,E*.01-.08);sp=.75;}
  else{bool rv=E>80.;vec3 m=rv?mix(kc(0.,q,3.1),clamp(kc(1.,q+n1,5.3),0.,1.4),smoothstep(.35,.75,n1)*.7):kc(9.,q,2.6);mn=rv?kn(1.,q+n1,5.3):kn(9.,q,2.6);al*=mix(vec3(1.),m,rv?.8:.65)*(.80+.34*n2);N=rel(N,mn.xy*.8);ro=E<.5?.8:E*.01;al*=1.-.42*chorro(vec2(vA.x/1.3+vW.x*.1,vW.y/9.))*(1.-abs(Ng.y));}}
 else if(k<4.5){float s=vA.x/.125,b=smoothstep(.0,px/.125,.17-abs(fract(s)-.5)),h=min(vA.y,vA.w-vA.y);float o=max(b,smoothstep(px,0.,h-.05));o=max(o,smoothstep(px,0.,abs(vA.y-.16)-.012));o=mix(o,.34,smoothstep(.05,.16,px));if(o<.06)discard;al4=o;ro=.45;sp=.8;N=normalize(N+Tgn(N)*(fract(s)-.5)*2.6);}
 else if(k<5.5){em=al*(.35+luz*7.);al*=.6;}
 else if(k<6.5){vec3 m=kc(6.,q,3.7);mn=kn(6.,q,3.7);al*=mix(vec3(1.),m,.85)*(.66+.62*n2);N=rel(N,mn.xy*1.2);float l=vW.y-.22-n2*.55;al=mix(al,vec3(.020,.026,.011)*(.6+.8*m.g),smoothstep(.75,.15,l)*.92);al*=mix(1.,.5,smoothstep(1.4,.5,l));al*=1.-.62*chorro(vec2(vA.x/.9,vW.y/9.));al=mix(al,vec3(.33,.31,.27),smoothstep(.72,.9,texture2D(noi,vec2(vA.x/1.7+.3,vW.y/9.)).a)*.35);ro=mix(mn.z,.28,smoothstep(.8,.1,l));}
 else if(k<7.5){vec3 m=kc(7.,q,3.2);mn=kn(7.,q,3.2);al*=mix(vec3(1.),m,.9)*(.66+.55*n1)*(.85+.3*n2);al=mix(al,al*.45,smoothstep(.62,.8,texture2D(noi,vW.xz/3.7).a)*.6);N=rel(N,mn.xy);ro=mn.z;}
 else if(k<8.5){float e=pie>4.5?2.7:2.6;vec3 m=kc(pie,q,e),b=kc(pie,q.yx*vec2(1.,-1.)/2.7+n1,e);mn=kn(pie,q,e);al*=mix(vec3(1.),m,.95)*mix(vec3(1.),b,.18)*(.70+.5*n2);al*=1.-.55*chorro(vec2(vA.x/2.3,vA.y/13.));N=rel(N,mn.xy*1.15);ro=mn.z;}
 else if(k<9.5){vec3 m=kc(13.,q,2.3);mn=kn(13.,q,2.3);al*=m*(.75+.4*n2);al=mix(al,vec3(.10,.045,.02),smoothstep(.62,.84,n2)*.6);N=rel(N,mn.xy);ro=.5;sp=.8;}
 else if(k<10.5){vec3 m=kc(14.,q,1.7);mn=kn(14.,q,1.7);float t=texture2D(noi,vec2(vA.x*.6,vA.y*.1)).a;al*=mix(vec3(dot(m,vec3(.33))),m,.6)*(.6+.7*t);N=rel(N,mn.xy*1.2);ro=.98;}
 else if(k<11.5){al*=(.85+.25*n2);ro=.42;sp=1.;}
 else if(k<12.5){ro=.06;sp=1.;em=al*.10*(1.+luz*2.);al*=.55;}
 else if(k<13.5){vec3 m=kc(2.,q,2.2);mn=kn(2.,q,2.2);al*=mix(vec3(1.),m,1.1)*(.74+.48*n2);al*=1.-.45*chorro(vec2(vA.x/2.1,vA.y/12.));N=rel(N,mn.xy*1.1);ro=mn.z;}
 else if(k<14.5){vec3 m=kc(11.,q,1.3);mn=kn(11.,q,1.3);al*=m*(.75+.45*n2);N=rel(N,mn.xy);ro=mn.z;}
 else{float s=step(.5,fract(vA.x/.36));al=mix(al,vec3(.62,.60,.55),s*step(.5,E))*(.82+.2*n2);if(vA.w<.5&&vA.y<.06*(1.+cos(vA.x/.36*12.566)))discard;tl=.55;ro=.95;sp=.2;}
 ao*=smoothstep(-.6,2.2,vW.y-textureLod(ter,vW.xz/${TS}+.5,0.).r+1.4)*.45+.55;
 vec3 c=lit(al,N,Ng,V,vW,ro,ao,sp,ign(gl_FragCoord.xy)*6.28)+em;if(tl>0.&&dot(Ng,sun)<0.)c+=al*sunL*tl*.31831*-dot(Ng,sun)*sunVis(vW,-Ng,0.);gl_FragColor=vec4(applyFog(c,-V,D,vW.y),al4);}`;
export function matCiudad(U,tri,A,pie=4){return new THREE.ShaderMaterial({side:THREE.DoubleSide,alphaToCoverage:true,uniforms:{...U,...A,clip:{value:-999},luz:{value:0},pie:{value:pie},tri:{value:tri.map(h=>new THREE.Vector3(...HEX(h).map(v=>(v/255)**2.2)))}},vertexShader:`attribute vec4 fa,fb;attribute vec3 fc;${GL}void main(){vW=(modelMatrix*vec4(position,1.)).xyz;vN=mat3(modelMatrix)*normal;vA=fa;vB=fb;vC=fc;gl_Position=projectionMatrix*viewMatrix*vec4(vW,1.);}`,fragmentShader:FS})}
// ---------- constructor de mallas ----------
const G=(t,n)=>({t,n});
export class Obra{
 constructor(){this.p=[];this.n=[];this.a=[];this.b=[];this.c=[];this.i=[]}
 pon(x,y,z,nx,ny,nz,u,v,L,H,o){this.p.push(x,y,z);this.n.push(nx,ny,nz);this.a.push(u,v,L,H);this.b.push(o.s||0,o.e||0,o.k??3,o.w??100);const c=o.c||[200,196,188];this.c.push(c[0],c[1],c[2])}
 // cara de 4 puntos, contraria a las agujas del reloj vista desde fuera
 cara(a,b,c,d,o,f){const ux=b[0]-a[0],uy=b[1]-a[1],uz=b[2]-a[2],vx=d[0]-a[0],vy=d[1]-a[1],vz=d[2]-a[2];let x=uy*vz-uz*vy,y=uz*vx-ux*vz,z=ux*vy-uy*vx,l=Math.hypot(x,y,z);if(l<1e-7){const p=[c[0]-a[0],c[1]-a[1],c[2]-a[2]],q=[d[0]-b[0],d[1]-b[1],d[2]-b[2]];x=p[1]*q[2]-p[2]*q[1];y=p[2]*q[0]-p[0]*q[2];z=p[0]*q[1]-p[1]*q[0];l=Math.hypot(x,y,z);if(l<1e-9){y=l=1;x=z=0}} // con dos esquinas juntas la normal sale de las diagonales
  x/=l;y/=l;z/=l;const L=Math.hypot(ux,uy,uz),H=Math.hypot(vx,vy,vz),[u0,v0,L2,H2]=f||[0,0,L,H],k=this.p.length/3;
  this.pon(...a,x,y,z,u0,v0,L2,H2,o);this.pon(...b,x,y,z,u0+L,v0,L2,H2,o);this.pon(...c,x,y,z,u0+L,v0+H,L2,H2,o);this.pon(...d,x,y,z,u0,v0+H,L2,H2,o);this.i.push(k,k+1,k+2,k,k+2,k+3)}
 // pared de a hacia b (la cara buena queda a la derecha de la marcha en planta x,z)
 pared(ax,az,bx,bz,y0,y1,o,yb=y0,H=y1-yb){const L=Math.hypot(bx-ax,bz-az);this.cara([bx,y0,bz],[ax,y0,az],[ax,y1,az],[bx,y1,bz],o,[0,y0-yb,L,H])}
 // polígono horizontal
 suelo(R,y,o,up=1){const q=R.map(p=>new THREE.Vector2(p[0],p[1])),t=THREE.ShapeUtils.triangulateShape(q,[]),k=this.p.length/3;for(const p of R)this.pon(p[0],y,p[1],0,up,0,p[0],p[1],10,10,o);for(const f of t)up>0?this.i.push(k+f[0],k+f[2],k+f[1]):this.i.push(k+f[0],k+f[1],k+f[2])}
 prisma(R,y0,y1,o,t=o,yb=y0){for(let i=0;i<R.length;i++){const a=R[i],b=R[(i+1)%R.length];this.pared(a[0],a[1],b[0],b[1],y0,y1,o,yb)}if(t)this.suelo(R,y1,t)}
 caja(x,y,z,w,h,d,g,o,t=o,ab=0){const c=Math.cos(g||0),s=Math.sin(g||0),R=[[-w/2,-d/2],[w/2,-d/2],[w/2,d/2],[-w/2,d/2]].map(p=>[x+p[0]*c+p[1]*s,z-p[0]*s+p[1]*c]);this.prisma(R,y,y+h,o,t);if(ab)this.suelo(R,y,o,-1)}
 // sólido de revolución: perfil [[radio,altura],...]
 torno(x,z,P,n,o,giro=0,arco=1){for(let j=0;j<P.length-1;j++){const[r0,y0]=P[j],[r1,y1]=P[j+1],dl=Math.hypot(r1-r0,y1-y0);if(dl<1e-4)continue;const ny=(r0-r1)/dl,nr=(y1-y0)/dl,k=this.p.length/3;for(let i=0;i<=n;i++){const a=giro+i/n*6.28318*arco,c=Math.cos(a),s=Math.sin(a),u=-a*Math.max(r0,r1);this.pon(x+c*r0,y0,z+s*r0,c*nr,ny,s*nr,u,y0-P[0][1],6.28*r0,P[P.length-1][1]-P[0][1],o);this.pon(x+c*r1,y1,z+s*r1,c*nr,ny,s*nr,u,y1-P[0][1],6.28*r1,P[P.length-1][1]-P[0][1],o)}for(let i=0;i<n;i++){const a=k+i*2;this.i.push(a,a+1,a+3,a,a+3,a+2)}}}
 poligonal(x,z,r,n,y0,y1,o,t,g=0){const R=[];for(let i=0;i<n;i++){const a=g+i/n*6.28318;R.push([x+Math.cos(a)*r,z+Math.sin(a)*r])}this.prisma(R,y0,y1,o,t)}
 cono(x,z,r,n,y0,y1,o,g=0){for(let i=0;i<n;i++){const a=g+i/n*6.28318,b=g+(i+1)/n*6.28318,k=this.p.length/3,m=(a+b)/2,h=y1-y0,l=Math.hypot(h,r),N=[Math.cos(m)*h/l,r/l,Math.sin(m)*h/l];this.pon(x+Math.cos(a)*r,y0,z+Math.sin(a)*r,...N,0,0,1,h,o);this.pon(x+Math.cos(b)*r,y0,z+Math.sin(b)*r,...N,r*6.28/n,0,1,h,o);this.pon(x,y1,z,...N,r*3.14/n,l,1,h,o);this.i.push(k,k+2,k+1)}}
 tubo(a,b,r,n,o,r2=r){const d=[b[0]-a[0],b[1]-a[1],b[2]-a[2]],L=Math.hypot(...d)||1,w=d.map(v=>v/L),q=Math.abs(w[1])>.9?[1,0,0]:[0,1,0];let e=[w[1]*q[2]-w[2]*q[1],w[2]*q[0]-w[0]*q[2],w[0]*q[1]-w[1]*q[0]];const el=Math.hypot(...e);e=e.map(v=>v/el);const f=[w[1]*e[2]-w[2]*e[1],w[2]*e[0]-w[0]*e[2],w[0]*e[1]-w[1]*e[0]],k=this.p.length/3;for(let i=0;i<=n;i++){const t=i/n*6.28318,c=Math.cos(t),s=Math.sin(t),N=[0,1,2].map(j=>e[j]*c+f[j]*s);this.pon(a[0]+N[0]*r,a[1]+N[1]*r,a[2]+N[2]*r,...N,t*r,0,1,L,o);this.pon(b[0]+N[0]*r2,b[1]+N[1]*r2,b[2]+N[2]*r2,...N,t*r,L,1,L,o)}for(let i=0;i<n;i++){const m=k+i*2;this.i.push(m,m+2,m+3,m,m+3,m+1)}}
 // pared con arcos: vano de medio punto con fondo rehundido
 arcos(ax,az,bx,bz,y0,y1,n,ancho,alto,o,fondo,prof=.6,pie=0){const L=Math.hypot(bx-ax,bz-az),tx=(bx-ax)/L,tz=(bz-az)/L,nx=tz,nz=-tx,H=y1-y0,s=new THREE.Shape();s.moveTo(0,0);s.lineTo(L,0);s.lineTo(L,H);s.lineTo(0,H);const r=ancho/2,P=(u,v,d=0)=>[bx-tx*u-nx*d,y0+v,bz-tz*u-nz*d],vs=[];
  for(let i=0;i<n;i++){const c=(i+.5)*L/n,h=[];h.push([c-r,pie]);h.push([c+r,pie]);for(let j=0;j<=10;j++){const a=j/10*Math.PI;h.push([c+Math.cos(a)*r,pie+alto-r+Math.sin(a)*r])}vs.push(h);const q=new THREE.Path();h.forEach((p,j)=>j?q.lineTo(...p):q.moveTo(...p));q.closePath();s.holes.push(q)}
  const g=new THREE.ShapeGeometry(s),gp=g.attributes.position,k=this.p.length/3;for(let i=0;i<gp.count;i++){const u=gp.getX(i),v=gp.getY(i);this.pon(...P(u,v),nx,0,nz,u,v,L,H,o)}for(const f of g.index.array)this.i.push(k+f);
  for(const h of vs){for(let j=0;j<h.length;j++){const a=h[j],b=h[(j+1)%h.length];this.cara(P(...b),P(...a),P(a[0],a[1],prof),P(b[0],b[1],prof),o)}if(fondo){const k2=this.p.length/3;for(const p of h)this.pon(...P(p[0],p[1],prof),nx,0,nz,p[0],p[1],L,H,fondo);for(let j=1;j<h.length-1;j++)this.i.push(k2,k2+j,k2+j+1)}}}
 geo(){const g=new THREE.BufferGeometry(),A=(n,d,s,z)=>g.setAttribute(n,new THREE.BufferAttribute(d,s,!!z));A('position',new Float32Array(this.p),3);A('normal',Int8Array.from(this.n,v=>Math.round(v*127)),3,1);A('fa',new Float32Array(this.a),4);A('fb',Uint8Array.from(this.b,v=>v),4);A('fc',Uint8Array.from(this.c),3,1);g.setIndex(this.p.length/3>65535?new THREE.BufferAttribute(new Uint32Array(this.i),1):new THREE.BufferAttribute(new Uint16Array(this.i),1));g.computeBoundingSphere();return g}
}
// ---------- barrios ----------
const PAL={
 malaga:{0:['#e9e4d8','#dcd3c1','#efece4','#d9c3a0','#cfc8bb','#e6d6bd'],1:['#ecdfc3','#e2c48f','#e9e3d6','#d9a878','#e8cfae','#cfc3ae','#d8b48e','#f0ebe0'],2:['#f1efe9'],3:['#cdbb98'],4:['#e9ebec'],7:['#cfd2d2','#b9c0c4','#d8d3c8']},
 sevilla:{0:['#b9785a','#d8c7a8','#e8e1d2','#a9694c','#cdb491','#d9cdb8'],1:['#f3f0e8','#f3f0e8','#efe9dc','#e6b45a','#d98f52','#c9684a','#f0e3c4','#a9c0c9'],2:['#f3f0e8'],3:['#d2b98d'],4:['#dfe3e4'],7:['#cfd2d2']},
 burriana:{0:['#e6d9c4','#d9c2a0','#c58d66','#e7dfd2','#b9795a','#efe6d6'],1:['#ecdfc8'],2:['#f3ede0','#f0e4cd','#e8cfa6','#dba67a','#f4f0e6','#e6d8bd','#cfd6d2','#efe0c0'],3:['#e2cfa8'],4:['#eceeee'],7:['#c9cdce','#dfe0dc','#a9b4b8']},
 umbria:{0:['#e9e2d4','#dfd3bd','#c98f6a','#e7e1d6','#efe9dc'],1:['#f1ece0'],2:['#f6f5f0','#f5f3ed','#f4f1e8','#f3e4c4','#eecb96','#e3a978','#f6f4ee','#efe0c0'],3:['#e9dcc0'],4:['#eceeee'],7:['#dddddd']},
 santander:{0:['#ece6d8','#dccfb6','#c99a74','#e6e0d2','#b9785a'],1:['#efe6d2','#e4cfa6','#e9dfc8','#d9b98c','#f1ece0'],2:['#f1ece0','#efe3c8','#f3efe4','#e6d2ae','#ece6d8','#e2c9a0'],3:['#d3bd92'],4:['#e9ebec'],7:['#cfd2d2']},
 donostia:{0:['#e6dcc6','#d9c39c','#ece6d8','#cbb48c'],1:['#e2c893','#d9bd88','#e9d6ac','#ead9b8','#efe6d0','#d6b981','#e6cfa0'],2:['#f1ece0','#efe3c8','#ead9b8','#f3efe4','#e2c9a0'],3:['#cdb487'],4:['#e9ebec'],7:['#cfd2d2']},
 nerja:{0:['#f2f0ea','#efe9dc','#e9dcc4'],1:['#f4f2ec'],2:['#f6f5f0','#f5f3ed','#f6f5f1','#f4f1e8','#f3e9d2','#efe0c0'],3:['#e9dcc0'],4:['#eceeee'],7:['#dddddd']}};
const ROOF=['#a8583a','#b06a48','#9a9790','#8f8a80','#b87a56','#c9c4b8'];
export function barrios(n,Q){const CZ=LITE&&n==='burriana'?600:330;const D=W.d,P=PAL[n],E=D.Eh,V=D.Ev,out=new Map(),fino=new Map();const get=(m,x,z)=>{const k=Math.floor((x+4000)/CZ)+'_'+Math.floor((z+4000)/CZ);let o=m.get(k);if(!o)m.set(k,o=new Obra());return o};let q=0;
 for(let b=0;b<D.En.length;b++){const m=D.En[b],R=[];let cx=0,cz=0;for(let i=0;i<m;i++,q++){const x=V[q*2]/10,z=V[q*2+1]/10;R.push([x,z]);cx+=x/m;cz+=z/m}const[y0,yb,h,est,sd,tj]=E.subarray(b*6,b*6+6),Y0=y0/10,YB=yb/10,H=h/10,r=rng(sd*331+b+7);r();
  const pal=P[est]||P[1],c=HEX(pal[(r()*pal.length)|0]).map(v=>clamp(v*(.95+r()*.08),0,255)),o=get(out,cx,cz),top=YB+H,w=est===0?Math.round(95+r()*70):est===1?Math.round(20+r()*75):est===4?20:Math.round(50+r()*110),k=est===3?K.PIEDRA:est===7?K.CHAPA:K.FACH,O={k,e:est===7?0:est,s:sd,w,c};const td=Math.hypot(course.x[nearest(cx,cz)[0]]-cx,course.z[nearest(cx,cz)[0]]-cz),F=nearest(cx,cz)[0],fx=course.x[F]-cx,fz=course.z[F]-cz;
  let area=0;for(let i=0;i<m;i++){const a=R[i],d=R[(i+1)%m];area+=(a[0]*d[1]-d[0]*a[1])/2;if(Math.hypot(a[0]-d[0],a[1]-d[1])>.3)o.pared(a[0],a[1],d[0],d[1],Y0-2.5,top-(tj?.15:0),O,YB,H)}
  const rc=HEX(est===2?(r()<.4?'#b8704c':'#e4e0d6'):ROOF[(r()*6)|0]);
  if(tj&&m>=4){tejado(o,R,top-.15,sd)}else{o.suelo(R,top-(est===2?.5:.9),{k:est===7?K.CHAPA:K.AZOT,c:rc,s:sd});
   if(area>60&&H<70&&est!==3&&est!==7&&r()<.8){const n=area>240?2:1;for(let i=0;i<n;i++){const e=R[(r()*m)|0],t=.45+r()*.35,x=e[0]+(cx-e[0])*t,z=e[1]+(cz-e[1])*t;o.caja(x,top-.9,z,2.4+r()*2.2,2.6+r()*.8,2.4+r()*1.6,Math.atan2(R[1][0]-R[0][0],R[1][1]-R[0][1]),{k:K.LISO,c},{k:K.AZOT,c:rc})}}}
  // azotea habitada: antenas, depósitos, chimeneas, placas solares y casetas de aire
  if(td<420*CE&&!tj&&est<3&&area>30){const f=get(fino,cx,cz),y=top-(est===2?.5:.9),pt=()=>{const e=R[(r()*m)|0],e2=R[(r()*m)|0],t=.35+r()*.4,u=r()*.5;return[(e[0]*(1-u)+e2[0]*u)*t+cx*(1-t),(e[1]*(1-u)+e2[1]*u)*t+cz*(1-t)]},g=Math.atan2(R[1][0]-R[0][0],R[1][1]-R[0][1]),HI={k:K.HIERRO,c:[120,122,124]};
   for(let i=0,n=1+(area>140?2:0);i<n;i++){if(r()<.35)continue;const[x,z]=pt(),h=2.4+r()*2;f.tubo([x,y,z],[x,y+h,z],.028,4,HI);const c=Math.cos(g+i),q=Math.sin(g+i);for(let j=0;j<4;j++){const w=.55-j*.09,yy=y+h-.12-j*.02,dx=(j-1.5)*.24;f.tubo([x+c*dx-q*w,yy,z+q*dx+c*w],[x+c*dx+q*w,yy,z+q*dx-c*w],.012,3,HI)}f.tubo([x-c*.5,y+h-.14,z-q*.5],[x+c*.5,y+h-.14,z+q*.5],.014,3,HI)}
   for(let i=0,n=1+(area>200?3:0);i<n;i++){const[x,z]=pt(),t=r();if(t<.30){o.torno(x,z,[[.55,y+.25],[.58,y+1.35],[.45,y+1.5],[0,y+1.55]],12,{k:K.LISO,e:55,c:r()<.5?[196,198,196]:[60,78,96]})}else if(t<.55)o.caja(x,y,z,.62,1.3+r()*.7,.62,g,{k:K.LISO,c},{k:K.TEJA,c:[180,110,80]});else if(t<.8){o.caja(x,y+.25,z,1.5,1.05,.8,g,{k:K.CHAPA,c:[198,200,198],s:sd});}else{const c=Math.cos(g),q=Math.sin(g),P=(a,h,b)=>[x+a*c+b*q,y+h,z-a*q+b*c];o.cara(P(-1,.25,.8),P(1,.25,.8),P(1,1.35,-.7),P(-1,1.35,-.7),{k:K.VIDRIO,c:[22,30,58]});o.cara(P(1,.2,.8),P(-1,.2,.8),P(-1,1.3,-.7),P(1,1.3,-.7),{k:K.HIERRO,c:[90,92,94]});o.tubo(P(-1,1.45,-.75),P(1,1.45,-.75),.2,8,{k:K.LISO,e:40,c:[214,216,214]})}}}
  if(td<330*CE&&est<3&&!tj){const f=get(fino,cx,cz);for(let i=0;i<m;i++){const a=R[i],d=R[(i+1)%m],L=Math.hypot(d[0]-a[0],d[1]-a[1]);if(L<3.4)continue;const tx=(d[0]-a[0])/L,tz=(d[1]-a[1])/L,nx=tz,nz=-tx;if(nx*fx+nz*fz<.12*td)continue;
    const fh0=est===0?2.95:est===1?3.7:2.9,par=est===2?.7:1,nf=Math.max(1,Math.floor((H-par)/fh0+.35)),fh=(H-par)/nf,bw0=2+w*.01,nb=Math.floor((L-.4)/bw0),bw=(L-.4)/nb;
    // losa volada con barandilla: u se mide desde el extremo d, como en la fachada
    const losa=(u0,u1,y,dp,rail)=>{const A=[d[0]-tx*u0,d[1]-tz*u0],B=[d[0]-tx*u1,d[1]-tz*u1],q=[[B[0],B[1]],[A[0],A[1]],[A[0]+nx*dp,A[1]+nz*dp],[B[0]+nx*dp,B[1]+nz*dp]].reverse(),oL={k:K.LISO,c:est===0?c.map(v=>Math.min(255,v*1.03)):[186,178,164]};o.prisma(q,y-.17,y,oL);o.suelo(q,y-.17,oL,-1);const g=rail===2?o:f,oR=rail===2?oL:{k:K.BARRA,c:rail===1?[30,31,32]:[196,200,202]};for(const[p,s]of[[q[0],q[1]],[q[1],q[2]],[q[2],q[3]],[q[3],q[0]]]){const mx=(p[0]+s[0])/2-(a[0]+d[0])/2,mz=(p[1]+s[1])/2-(a[1]+d[1])/2;if(mx*nx+mz*nz<.08)continue;g.pared(p[0],p[1],s[0],s[1],y,y+(rail===2?.92:1.02),oR)}};
    if(est===0&&nf>2&&sd%10<7&&L>5){const ra=sd%3===0?2:1+(sd%2)*2;for(let j=1;j<nf;j++)losa(.6,L-.6,YB+j*fh,1.15,ra===3?0:ra)}
    else if(est===1&&nb>0&&td<230*CE){if(sd%7<5)for(let j=1;j<nf;j++)for(let e=0;e<nb;e++)if((e+j*2+sd)%4!==3)losa(.2+(e+.5)*bw-.95,.2+(e+.5)*bw+.95,YB+j*fh+.1,.52,1);{const A=.3,yc=top-par;const q=[[a[0]-tx*.05,a[1]-tz*.05],[d[0]+tx*.05,d[1]+tz*.05],[d[0]+tx*.05+nx*A,d[1]+tz*.05+nz*A],[a[0]-tx*.05+nx*A,a[1]-tz*.05+nz*A]];const oC={k:K.LISO,c:[214,206,190]};o.prisma([q[3],q[2],q[1],q[0]].reverse(),yc-.1,yc+.16,oC);o.suelo(q,yc-.1,oC,-1)}}
    else if(est===2&&td<260*CE){const q=[[a[0],a[1]],[d[0],d[1]],[d[0]+nx*.09,d[1]+nz*.09],[a[0]+nx*.09,a[1]+nz*.09]],oC={k:K.LISO,e:85,c:c.map(v=>Math.min(255,v*1.02))};o.prisma([q[3],q[2],q[1],q[0]].reverse(),top-.12,top+.03,oC);o.suelo(q,top-.12,oC,-1)}
    if(est===2&&td<230*CE&&nb>0&&sd%3===0&&nf>1)for(let e=0;e<nb;e++)if((e+sd)%3===0)losa(.2+(e+.5)*bw-1.1,.2+(e+.5)*bw+1.1,YB+fh+.02,.8,sd%2?1:2)}}}
 return{out,fino}}
function tejado(o,R,y,sd){ // a cuatro aguas sobre plantas de 4 lados; en las demás, a un punto
 let c=[0,0];for(const p of R){c[0]+=p[0]/R.length;c[1]+=p[1]/R.length}const al=.38,O={k:K.TEJA,s:sd,c:[180,110,80]},X=R.map(p=>{const dx=p[0]-c[0],dz=p[1]-c[1],l=Math.hypot(dx,dz)||1;return[p[0]+dx/l*al,p[1]+dz/l*al]});
 const agua=(a,b,t)=>{const k=o.p.length/3,L=Math.hypot(b[0]-a[0],b[1]-a[1]),tx=(b[0]-a[0])/L,tz=(b[1]-a[1])/L,P=t.map(q=>[q[0],q[2],q[1]]),n=new THREE.Vector3().crossVectors(new THREE.Vector3(P[0][0]-a[0],P[0][1]-y,P[0][2]-a[1]),new THREE.Vector3(b[0]-a[0],0,b[1]-a[1])).normalize();if(n.y<0)n.negate();for(const p of[[a[0],y-.1,a[1]],[b[0],y-.1,b[1]],...P.slice().reverse()]){const u=(p[0]-a[0])*tx+(p[2]-a[1])*tz,w=Math.hypot(p[0]-a[0]-u*tx,p[1]-y,p[2]-a[1]-u*tz);o.pon(p[0],p[1],p[2],n.x,n.y,n.z,u,w,L,1,O)}for(let i=1;i<t.length+1;i++)o.i.push(k,k+i+1>k+t.length+1?k+t.length+1:k+i+1,k+i)};
 if(X.length===4){const e=(i,j)=>Math.hypot(X[i][0]-X[j][0],X[i][1]-X[j][1]),s=e(0,1)+e(2,3)>=e(1,2)+e(3,0)?0:1,A=X[s],B=X[(s+1)%4],C=X[(s+2)%4],D=X[(s+3)%4],m=(p,q)=>[(p[0]+q[0])/2,(p[1]+q[1])/2],M=m(D,A),N=m(B,C),l=Math.hypot(N[0]-M[0],N[1]-M[1]),w=(Math.hypot(D[0]-A[0],D[1]-A[1])+Math.hypot(B[0]-C[0],B[1]-C[1]))/4,f=Math.min(.45,w*.9/l),h=y+w*.46,r1=[M[0]+(N[0]-M[0])*f,M[1]+(N[1]-M[1])*f,h],r2=[N[0]+(M[0]-N[0])*f,N[1]+(M[1]-N[1])*f,h];agua(A,B,[r1,r2]);agua(B,C,[r2]);agua(C,D,[r2,r1]);agua(D,A,[r1])}
 else{let w=1e9;for(const p of R)w=Math.min(w,Math.hypot(p[0]-c[0],p[1]-c[1]));for(let i=0;i<X.length;i++)agua(X[i],X[(i+1)%X.length],[[c[0],c[1],y+w*.42]])}}
// ---------- muelles: pared con bloques, remate y franja pavimentada ----------
export function muelles(n,o,f){const D=W.d,V=D.Wv;let q=0;const col=HEX(n==='sevilla'?'#b59a74':'#a9a398'),cop=HEX(n==='sevilla'?'#c9b48f':'#bdb8ac'),alto=HEX(n==='sevilla'?'#cdb083':'#b8b0a2'),nor=[];
 for(let w=0;w<D.Wn.length;w++){const m=D.Wn[w],h=D.Wh[w*2]/10,t=D.Wh[w*2+1],P=[];for(let i=0;i<m;i++,q++)P.push([V[q*2]/10,V[q*2+1]/10]);if(t===2)continue;let acc=0,u0=0;const an=t?7:n==='sevilla'?4.6:5.4,base=t?.9:-4;
  // lado del agua: donde el fondo baja más
  let v=0;for(let i=0;i<m-1;i++){const a=P[i],b=P[i+1],L=Math.hypot(b[0]-a[0],b[1]-a[1]);if(L<1)continue;const nx=(b[1]-a[1])/L,nz=-(b[0]-a[0])/L,x=(a[0]+b[0])/2,z=(a[1]+b[1])/2,e=t?6:3.2;v+=(hAt(x-nx*e,z-nz*e)-hAt(x+nx*e,z+nz*e))*L}const Q=v>0?P:P.reverse();
  const nn=Q.map((p,i)=>{const a=Q[Math.max(0,i-1)],b=Q[Math.min(m-1,i+1)],f=(s,e)=>{const l=Math.hypot(e[0]-s[0],e[1]-s[1])||1;return[(e[1]-s[1])/l,-(e[0]-s[0])/l]},g=i?f(a,p):f(p,b),j=i<m-1?f(p,b):g,s=[g[0]+j[0],g[1]+j[1]],l=Math.hypot(...s)||1,k=1/Math.max(.45,Math.sqrt((1+g[0]*j[0]+g[1]*j[1])/2));return[s[0]/l*k,s[1]/l*k]});
  for(let i=0;i<m-1;i++){const a=Q[i],b=Q[i+1],na=nn[i],nb=nn[i+1],L=Math.hypot(b[0]-a[0],b[1]-a[1]);if(L<.05)continue;const A=d=>[a[0]+na[0]*d,a[1]+na[1]*d],B=d=>[b[0]+nb[0]*d,b[1]+nb[1]*d],Z=(p,y)=>[p[0],y,p[1]],oW={k:t?K.PIEDRA:K.MUELLE,c:t?alto:col,s:w},oC={k:K.LISO,c:cop};
   o.cara(Z(b,base),Z(a,base),Z(a,h-.34),Z(b,h-.34),oW,[u0,0,L,h]);const e=.22;o.cara(Z(B(e),h-.34),Z(A(e),h-.34),Z(A(e),h+.02),Z(B(e),h+.02),oC,[u0,0,L,1]);o.cara(Z(A(e),h-.34),Z(B(e),h-.34),Z(b,h-.34),Z(a,h-.34),oC);o.cara(Z(B(e),h+.02),Z(A(e),h+.02),Z(A(-.7),h+.02),Z(B(-.7),h+.02),oC);
   o.cara(Z(B(-.7),h+.01),Z(A(-.7),h+.01),Z(A(-an),h+.01),Z(B(-an),h+.01),{k:K.PAVI,c:HEX(n==='sevilla'?'#c0ab88':'#aaa59a')});
   if(t){const y=h+.02,oB={k:K.LISO,c:HEX('#e2d3b2')};f.pared(A(0)[0],A(0)[1],B(0)[0],B(0)[1],y,y+.95,{k:K.BARRA,c:[42,44,42]});for(let s=0;s<L;s+=5.2){const x=a[0]+(b[0]-a[0])*s/L,z=a[1]+(b[1]-a[1])*s/L;o.caja(x,y,z,.42,1.12,.42,Math.atan2(b[0]-a[0],b[1]-a[1]),oB)}}
   else{for(let s=8-acc;s<L;s+=n==='sevilla'?26:19){const k=s/L,x=a[0]+(b[0]-a[0])*k-(na[0]+(nb[0]-na[0])*k)*1.1,z=a[1]+(b[1]-a[1])*k-(na[1]+(nb[1]-na[1])*k)*1.1;o.torno(x,z,[[.30,h],[.22,h+.12],[.18,h+.34],[.30,h+.44],[.30,h+.52],[0,h+.56]],10,{k:K.HIERRO,c:[34,35,37]});
     if(n==='malaga'&&(s*7|0)%3===0){const X=x+nn[i][0]*1.75,Z2=z+nn[i][1]*1.75;for(const y of[.75,1.45]){const d=[(b[0]-a[0])/L,(b[1]-a[1])/L];o.tubo([X-d[0]*.55,y,Z2-d[1]*.55],[X+d[0]*.55,y,Z2+d[1]*.55],.36,10,{k:K.LISO,e:90,c:[24,24,25]})}}}acc=(acc+L)%19}u0+=L}}}
// ---------- palmeras ----------
export function palmeras(U,L,Q){const g=new THREE.Group();if(!L.length)return{g,s:null};const mk=(nf,ns)=>{const p=[],a=[],ix=[];const v=(x,y,z,k,u,w,e)=>{p.push(x,y,z);a.push(k,u,w,e);return p.length/3-1};
  for(let j=0;j<=6;j++)for(let i=0;i<=8;i++){const t=i/8*6.28318,r=j===0?.30:.21-.05*j/6+(j===6?.05:0);v(Math.cos(t)*r,j/6,Math.sin(t)*r,0,i/8,j/6,0)}for(let j=0;j<6;j++)for(let i=0;i<8;i++){const b=j*9+i;ix.push(b,b+9,b+1,b+1,b+9,b+10)}
  const r=rng(77);for(let f=0;f<nf;f++){const az=f*2.39996,e=1.38-2.15*Math.pow((f+.5)/nf,.92)+(r()-.5)*.22,ln=2.9+r()*.8,ca=Math.cos(az),sa=Math.sin(az);let x=0,y=0,el=e,b0=p.length/3;for(let s=0;s<=ns;s++){const t=s/ns,w=(nf>40?.36:nf>24?.40:.46)*Math.sin(Math.PI*Math.min(1,.20+t*.82))+.015,dn=.30*w/.4;for(const q of[-1,0,1])v(ca*x-sa*q*w,y-Math.abs(q)*(dn+.10),sa*x+ca*q*w,1,t,q,f/nf);x+=Math.cos(el)*ln/ns;y+=Math.sin(el)*ln/ns;el-=(1.25+.5*Math.max(0,Math.cos(e)))/ns}for(let s=0;s<ns;s++)for(const q of[0,1]){const m=b0+s*3+q;ix.push(m,m+3,m+1,m+1,m+3,m+4)}}
  const G=new THREE.InstancedBufferGeometry();G.setAttribute('position',new THREE.Float32BufferAttribute(p,3));G.setAttribute('q',new THREE.Float32BufferAttribute(a,4));G.setIndex(ix);return G};
 const VS=s=>`attribute vec4 q,ia,ib;varying vec3 vW,vN;varying vec4 vQ;varying float vS;uniform float time;void main(){vec3 p=position;float c=cos(ib.x),s=sin(ib.x);if(q.x<.5){p.xz*=.55+ia.w*.055;p.y*=ia.w;}else{p*=ib.y;p.y+=sin(time*1.7+ia.x*.3+q.y*2.+q.w*20.)*.05*q.y;p.y+=ia.w-.1;}p.x+=ib.z*pow(max(p.y/ia.w,0.),2.)*1.2;p=vec3(p.x*c+p.z*s,p.y,-p.x*s+p.z*c);vW=ia.xyz+p;vQ=q;vS=ib.w;vN=q.x<.5?vec3(position.x*c+position.z*s,0.,-position.x*s+position.z*c)*4.:normalize(vec3(p.x,2.2+p.y-ia.w,p.z)*vec3(.6,1.,.6));gl_Position=projectionMatrix*viewMatrix*vec4(vW,1.);}`,
 AL=`float hoja(vec4 q,float px){float w=abs(q.z),s=q.y*38.-w*4.6;float b=.5-abs(fract(s)-.5),h=.13+.20*w*w;float a=smoothstep(.0,.16+px*22.,b-h);a=max(a,smoothstep(.07,.03,w));a=mix(a,.66-.42*w,smoothstep(.01,.05,px));return a;}`;
 const u={...U,clip:{value:-999}},mat=new THREE.ShaderMaterial({uniforms:u,side:THREE.DoubleSide,alphaToCoverage:true,vertexShader:VS(0),fragmentShader:`precision highp float;${WORLD}uniform float clip;varying vec3 vW,vN;varying vec4 vQ;varying float vS;${AL}void main(){if(vW.y<clip)discard;vec3 V=cameraPosition-vW;float D=length(V);V/=D;vec3 N=normalize(vN),al;float ao=1.,al4=1.;if(vQ.x<.5){float r=fract(vQ.z*26.);al=mix(vec3(.14,.10,.065),vec3(.27,.21,.145),texture2D(noi,vec2(vQ.y*3.,vQ.z*4.)+vS).a)*(.6+.5*r);ao=mix(1.,.55,smoothstep(.8,1.,vQ.z));}
  else{float a=hoja(vQ,fwidth(vQ.y));if(a<${LITE?'.5':'.35'})discard;al4=clamp((a-.35)/max(fwidth(a),.05)+.5,0.,1.);al=mix(vec3(.034,.052,.020),vec3(.088,.102,.044),vQ.y*.5+.5*fract(vS*7.+vQ.w*13.));al=mix(al,vec3(.19,.135,.066),smoothstep(.80,1.,vQ.w)*.85);al*=.72+.5*fract(vQ.w*37.+vS*3.);ao=mix(.45,1.,smoothstep(0.,.5,vQ.y))*(1.-.3*vQ.w);if(dot(N,V)<0.)N=normalize(N+V*.5);}
  vec3 c=lit(al,N,N,V,vW,.72,ao,.5,ign(gl_FragCoord.xy)*6.28);if(vQ.x>.5)c+=al*sunL*.09*max(dot(-V,sun),0.)*sunVis(vW,sun,0.);gl_FragColor=vec4(applyFog(c,-V,D,vW.y),al4);}`}),sm=new THREE.ShaderMaterial({uniforms:u,side:THREE.DoubleSide,vertexShader:VS(1),fragmentShader:`varying vec4 vQ;${AL}void main(){if(vQ.x>.5&&hoja(vQ,.004)<.4)discard;gl_FragColor=vec4(1.);}`}),sh=new THREE.Group();
 const dc=LITE?70:170,cer=L.filter(p=>p.d<dc),lej=L.filter(p=>p.d>=dc);for(const[l,geo]of[[cer,LITE?mk(34,5):mk(68,8)],[lej,LITE?mk(16,3):mk(40,5)]]){if(!l.length)continue;const A=new Float32Array(l.length*4),B=new Float32Array(l.length*4);l.forEach((p,i)=>{A.set([p.x,p.y-.15,p.z,p.h],i*4);B.set([p.g,p.t,p.i,p.s],i*4)});geo.setAttribute('ia',new THREE.InstancedBufferAttribute(A,4));geo.setAttribute('ib',new THREE.InstancedBufferAttribute(B,4));geo.instanceCount=l.length;const m=new THREE.Mesh(geo,mat);m.frustumCulled=false;g.add(m);const c=new THREE.Mesh(geo,sm);c.frustumCulled=false;sh.add(c)}
 return{g,s:sh,u}}
// barrios que rodean el cuadro central, para que la ciudad no se corte
export function lejania(n,o){const CANT=n==='santander'||n==='donostia';const F=W.far;if(!F)return;const h=(x,z)=>{const i=clamp((x/F.w+.5)*(F.n-1),0,F.n-1.01),j=clamp((z-F.z0)/F.d*(F.n-1),0,F.n-1.01);return F.h[(j|0)*F.n+(i|0)]},r=rng(4711),P=PAL[n],R=S/2+20,M=n==='nerja'?1500:n==='umbria'||n==='burriana'?3000:2700,st=(n==='nerja'?46:44)*(LITE?1.45:1);let c=0;
 for(let X=-M;X<=M;X+=st)for(let Z=-M;Z<=M;Z+=st){if(Math.abs(X)<R&&Math.abs(Z)<R)continue;const x=X+(r()-.5)*16,z=Z+(r()-.5)*16,y=h(x,z),d=Math.hypot(x,z);if(y<1.2||h(x+40,z)<.5||h(x-40,z)<.5||h(x,z+40)<.5||h(x,z-40)<.5)continue;if(n==='malaga'&&(y>70||z>900&&x<-250&&y>26))continue;if(n==='nerja'&&(y>95||r()<.62||Math.max(Math.abs(h(x+45,z)-y),Math.abs(h(x-45,z)-y),Math.abs(h(x,z+45)-y),Math.abs(h(x,z-45)-y))>7))continue;if(n==='sevilla'&&Math.abs(x+z*.62-200)<150&&Math.abs(z)<M)continue;if(n==='umbria'&&(x<R||z>x+400||y>16||r()<.45))continue;if(n==='burriana'&&(y>20||r()<(x>1500?.86:z<-900?.80:.55)))continue;if(CANT&&(y>95||r()<.52))continue;if(r()<.12)continue;
  const nb=n==='nerja'||n==='umbria'||n==='burriana'||CANT,e=nb?2:r()<.5?0:1,H=nb?6+r()*4:n==='malaga'?12+r()*r()*34:11+r()*r()*26,w=(nb?9+r()*8:15+r()*15)*(LITE?1.35:1),l=(nb?9+r()*9:14+r()*18)*(LITE?1.35:1),p=P[e],C=HEX(p[(r()*p.length)|0]),g=.35+(r()<.5?0:1.5708)+(r()-.5)*.2;o.caja(x,y-6,z,w,H+6,l,g,{k:K.FACH,e,s:(r()*255)|0,w:120,c:C},{k:K.AZOT,c:HEX(ROOF[(r()*6)|0])});c++}return c}
