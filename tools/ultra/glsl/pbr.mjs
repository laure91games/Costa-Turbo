// Materiales de objetos, moto y personas para el motor Ultra
const NOI=`float sq(float x){return x*x;}
float h3(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float n3(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+1.),f.x),f.y),f.z);}
`;
export const PBR=`struct Sup{vec3 al;float me,ro,cc,cr;vec3 em;float ao,ei;vec3 f0;};
float Dg(float nh,float a2){float d=nh*nh*(a2-1.)+1.;return a2/(3.14159*d*d);}
float Vg(float nl,float nv,float a2){return .5/max(nl*sqrt(nv*nv*(1.-a2)+a2)+nv*sqrt(nl*nl*(1.-a2)+a2),1e-5);}
float p5(float x){float y=x*x;return y*y*x;}
vec2 dfg(float nv,float r){vec4 q=r*vec4(-1.,-.0275,-.572,.022)+vec4(1.,.0425,1.04,-.04);float a=min(q.x*q.x,exp2(-9.28*nv))*q.x+q.y;return vec2(-1.04,1.04)*a+q.zw;}
float ocE(float nv,float ao,float ro,vec3 R,vec3 Ng){float s=clamp(pow(nv+ao,exp2(-16.*ro-1.))-1.+ao,0.,1.),h=clamp(1.+1.15*dot(R,Ng),0.,1.);return s*h*h;}
vec3 amb(vec3 R,float ro){return textureLod(env,R,ro*6.).rgb;}
float gV=1.;
vec3 bajo(vec3 c,vec3 p){return p.y<-.05?c*exp(AB*p.y*1.6):c;}
vec3 pbr(Sup s,vec3 N,vec3 Nc,vec3 Ng,vec3 V,vec3 p,float rot){float nv=max(dot(N,V),.02),nl=max(dot(N,sun),0.);gV=sunVis(p,Ng,rot);vec3 H=normalize(V+sun);float vh=max(dot(V,H),0.),nh=max(dot(N,H),0.),a=max(s.ro*s.ro,.003),a2=a*a;vec3 dif=s.al*(1.-s.me),F0=mix(s.f0,s.al,s.me),Es=sunL*nl*gV;gAo=s.ao;
 vec3 E=irr(N)*s.ao+rebote(N)*s.ao+focos(p,N,.25)*s.ao;vec3 c=dif*.31831*(Es+E);
 vec3 F=F0+(1.-F0)*p5(1.-vh);c+=Es*min(Dg(nh,a2)*Vg(nl,nv,a2),60.)*F;
 vec3 R=reflect(-V,N);vec2 q=dfg(nv,s.ro);vec3 fe=F0*q.x+q.y;fe*=1.+F0*(1./max(q.x+q.y,.1)-1.);c+=amb(mix(R,N,a*.4),s.ro)*fe*ocE(nv,s.ao,s.ro,R,Ng)*s.ei;
 if(s.cc>.003){float nvc=max(dot(Nc,V),.02),nlc=max(dot(Nc,sun),0.),b=max(s.cr*s.cr,.0016),fc=.04+.96*p5(1.-nvc),nhc=max(dot(Nc,H),0.);vec3 Rc=reflect(-V,Nc);c*=1.-s.cc*fc;c+=s.cc*(sunL*nlc*gV*min(Dg(nhc,b*b)*Vg(nlc,nvc,b*b),260.)*(.04+.96*p5(1.-vh))+amb(Rc,s.cr)*fc*ocE(nvc,s.ao,s.cr,Rc,Ng)*s.ei);}
 return bajo(c,p)+s.em;}
// base tangente a partir de las derivadas, como hace falta cuando la malla no trae tangentes
vec3 rel3(vec3 N,vec3 p,vec2 u,vec3 n){vec3 a=cross(dFdy(p),N),b=cross(N,dFdx(p));vec2 x=dFdx(u),y=dFdy(u);vec3 T=a*x.x+b*y.x,B=a*x.y+b*y.y;float m=inversesqrt(max(max(dot(T,T),dot(B,B)),1e-20));return normalize(T*m*n.x+B*m*n.y+N*n.z);}
// piel: la luz entra y sale teñida de rojo en el borde de la sombra; brillo suave en dos capas, sin aspecto de plástico
vec3 piel(vec3 al,vec3 N,vec3 Nb,vec3 Ng,vec3 V,vec3 p,float ro,float ao,float rot,float tela){float nl=dot(N,sun),nb=dot(Nb,sun);gV=sunVis(p,Ng,rot);float v=gV;gAo=ao;vec3 w=mix(vec3(.46,.20,.12),vec3(.05),tela),q=clamp((vec3(nb)*vec3(.65,.35,.25)+vec3(nl)*vec3(.35,.65,.75)+w)/((1.+w)*(1.+w*.5)),0.,1.),sv=mix(vec3(v),pow(vec3(v),vec3(.62,.92,1.)),1.-tela);
 vec3 Es=sunL*q*sv,E=(irr(mix(N,Nb,.5))+rebote(N)+focos(p,N,.35))*mix(vec3(ao),pow(vec3(ao),vec3(.72,.95,1.05)),1.-tela);vec3 c=al*.31831*(Es+E);
 float nv=max(dot(N,V),.03),l=max(nl,0.);vec3 H=normalize(V+sun);float vh=max(dot(V,H),0.),nh=max(dot(N,H),0.),a1=ro*ro,b1=a1*.42,F=.028+.972*p5(1.-vh);c+=sunL*l*v*F*min(mix(Dg(nh,a1*a1)*Vg(l,nv,a1*a1),Dg(nh,b1*b1)*Vg(l,nv,b1*b1),.22*(1.-tela)),30.);
 vec3 R=reflect(-V,N);vec2 k=dfg(nv,ro);c+=amb(mix(R,N,a1*.4),ro)*(.028*k.x+k.y)*ocE(nv,ao,ro,R,Ng)*mix(.72,.5,tela);
 c+=al*irr(V)*.10*tela*pow(1.-nv,3.);return bajo(c,p);}
`;
const VAR=`varying vec3 vW,vN;varying vec4 vCl,vPc;`,FIN=`vW=(modelMatrix*vec4(transformed,1.)).xyz;vN=mat3(nm0_.xyz,nm1_.xyz,nm2_.xyz)*objectNormal;vCl=VP0*vec4(vW,1.);vPc=pVP*(pModel*vec4(transformed,1.));gl_Position=projectionMatrix*viewMatrix*vec4(vW,1.);`;
const VEL=`vec2 vel(){return clamp((vCl.xy/vCl.w-vPc.xy/vPc.w)*vec2(.5,-.5),-1.,1.);}
`;
const INI=`vec3 V=cameraPosition-vW;float D=length(V);V/=D;vec3 N=normalize(vN);if(!gl_FrontFacing)N=-N;vec3 Ng=N;float rot=ign(gl_FragCoord.xy)*6.28;`;
// objetos corrientes: color, textura, luz propia y barniz
export const std=f=>{const M=f.map?1:0,E=f.emi?1:0,I=f.inst?1:0,C=f.ic?1:0,G=f.gorra?1:0;return{u:{map:'R',emissiveMap:'R'},
 vs:`${M||E?'attribute vec2 uv;varying vec2 vU;':''}${C?'attribute vec3 instanceColor;varying vec3 vIc;':''}${G?'attribute float zn;varying float vZn;varying vec3 vR;':''}${VAR}void main(){vec3 transformed=position,objectNormal=normal;${M||E?'vU=uv;':''}${C?'vIc=instanceColor;':''}${G?'vZn=zn;vR=position;':''}${I?'transformed=(instanceMatrix*vec4(transformed,1.)).xyz;objectNormal=normalize(mat3(instanceMatrix)*objectNormal);':''}${FIN}}`,
 fs:`uniform vec3 color,emissive;uniform float roughness,metalness,cc,ccr,ei,op;${G?'uniform vec3 cz;varying float vZn;varying vec3 vR;':''}${M?'uniform sampler2D map;':''}${E?'uniform sampler2D emissiveMap;':''}${M||E?'varying vec2 vU;':''}${C?'varying vec3 vIc;':''}${VAR}${NOI}${PBR}${VEL}void main(){if(espejo>.5&&vW.y<clip)discard;${INI}
 vec3 al=color;${C?'al*=vIc;':''}${M?'al*=texture2D(map,vU).rgb;':''}float ro=roughness;${G?'al=mix(al,cz,step(.5,vZn));al*=.84+.32*n3(vR*900.);{float a=atan(vR.x,vR.z-.06);al*=1.-.35*step(vZn,.5)*exp(-sq((fract(a/1.0472+.5)-.5)*1.0472/.022));}':''}
 // desgaste, sal y agua que ruedan por boyas, rampas y barcos
 float s=texture2D(noi,vec2(vW.x+vW.z,vW.y)/3.7).a,wet=smoothstep(1.1,.05,vW.y+s*.35)*step(metalness,.5);al*=1.-.30*wet;ro=mix(ro,ro*.45,wet);
 Sup S_=Sup(al,metalness,clamp(ro,.03,1.),cc,ccr,emissive${E?'*texture2D(emissiveMap,vU).rgb':''},1.,ei,vec3(.04));vec3 c=pbr(S_,N,Ng,Ng,V,vW,rot);sale(applyFog(c,-V,D,vW.y),op,N,al*(1.-metalness),1.,vel());}`}};
const ND=8;
export const moto={u:{liv:'C'},vs:`attribute float ao;attribute vec2 uv;attribute vec3 tone;attribute vec4 mrc;varying float vAo,vDm;varying vec3 vTone,vR;varying vec4 vM;varying vec2 vLu;uniform vec4 dP[${ND}],dD[${ND}];${VAR}void main(){vec3 objectNormal=normal;
vec3 dfo=vec3(0.);vDm=0.;for(int i=0;i<${ND};i++){float w=dD[i].w;if(w>0.){vec3 r=(position-dP[i].xyz)/dP[i].w;float q=dot(r,r);if(q<4.){float f=exp(-q*2.2),cr=1.+.42*sin(position.z*29.+position.y*41.+float(i)*2.1)*sin(position.x*37.+position.z*17.+float(i));vec3 D=dD[i].xyz*w*cr;dfo+=D*f;objectNormal+=4.4*r/dP[i].w*f*dot(D,objectNormal);vDm=max(vDm,exp(-q*1.3)*min(1.,w*8.5));}}}
objectNormal=normalize(objectNormal);vec3 transformed=position+dfo;vAo=ao;vTone=tone;vM=mrc;vLu=uv;vR=position;${FIN}}`,
 fs:`uniform sampler2D liv;uniform vec3 acc;varying float vAo,vDm;varying vec3 vTone,vR;varying vec4 vM;varying vec2 vLu;${VAR}${NOI}${PBR}${VEL}void main(){${INI}
 vec3 al=vM.w>1.5?acc:vM.w>.5?texture2D(liv,vLu).rgb:vTone;float gr=n3(vR*420.),px=fwidth(vR.x)+fwidth(vR.y)+fwidth(vR.z),lej=smoothstep(.004,.011,px);al*=vM.w<.5&&vM.x>.5?.75+.5*gr:1.;
 float sc=0.;if(vDm>.015){float a=n3(vec3(vR.z*5.,vR.y*130.,vR.x*70.)),b=n3(vR*41.),c2=n3(vR*10.),k=vDm*1.12+(b-.5)*.42+(c2-.5)*.45,pt=smoothstep(.55,.63,k),ln=smoothstep(.60,.70,a+vDm*.26-.08)*smoothstep(.10,.34,k);vec3 fib=mix(vec3(.46,.45,.40),vec3(.17,.165,.155),smoothstep(.35,.7,b));fib=mix(fib,vec3(.018),smoothstep(.98,1.10,k));al=mix(al*(1.-.35*smoothstep(.2,.5,k)),fib,max(pt*.95,ln*.7));sc=max(pt,ln*.75);}
 // agua sobre el barniz: gotas que abultan y regueros; cerca de la línea de flotación, todo mojado
 float g1=n3(vR*vec3(95.,75.,95.)),drop=smoothstep(.62,.74,g1)*step(vM.x,.7)*(1.-lej),moj=smoothstep(.42,.10,vR.y+n3(vR*9.)*.18);
 vec3 Nc=N;if(drop>.01){vec3 g=vec3(dFdx(g1),dFdy(g1),0.);vec3 a=cross(dFdy(vW),N),b=cross(N,dFdx(vW));float m=inversesqrt(max(max(dot(a,a),dot(b,b)),1e-20));Nc=normalize(N-(a*g.x+b*g.y)*m*1.6*drop);}
 // piel de naranja del poliéster: el reflejo deja de ser perfecto, como en una moto de verdad
 {vec3 q=vR*58.;vec3 e=vec3(n3(q),n3(q+17.),n3(q+31.))-.5;Nc=normalize(Nc+e*.016*(1.-smoothstep(.01,.05,px)));}
 float ro=clamp(vM.x+(gr-.5)*.12*step(.4,vM.x)-drop*.2,.04,1.);ro=mix(mix(ro,ro*.62,moj*step(.3,vM.x)),.82,sc);
 Sup S_=Sup(al*mix(1.,.86,moj*step(.3,vM.x)),vM.y,ro,max(max(vM.z,drop*.8),moj*.35)*(1.-sc),mix(.085,.03,drop),vec3(0.),vAo,1.,vec3(.04));vec3 c=pbr(S_,drop>.01?normalize(mix(N,Nc,.6)):N,Nc,Ng,V,vW,rot);if(vM.x<.21&&vTone.r>1.2)c+=vTone*.55;sale(applyFog(c,-V,D,vW.y),1.,N,al*(1.-vM.y),vAo,vel());}`};
const SKV=`attribute uvec4 skinIndex;attribute vec4 skinWeight;`,SK=`mat4 bm=hu[skinIndex.x]*skinWeight.x+hu[skinIndex.y]*skinWeight.y+hu[skinIndex.z]*skinWeight.z+hu[skinIndex.w]*skinWeight.w,bp=hp[skinIndex.x]*skinWeight.x+hp[skinIndex.y]*skinWeight.y+hp[skinIndex.z]*skinWeight.z+hp[skinIndex.w]*skinWeight.w;vec4 q_=bm*vec4(transformed,1.);vW=q_.xyz/q_.w;vN=normalize(mat3(bm)*objectNormal);vec4 r_=bp*vec4(transformed,1.);vCl=VP0*vec4(vW,1.);vPc=pVP*vec4(r_.xyz/r_.w,1.);gl_Position=projectionMatrix*viewMatrix*vec4(vW,1.);`;
export const HUESOS=`layout(set=3,binding=0,std140) uniform H_{mat4 hu[16],hp[16];vec4 mi0,mi1;};layout(set=3,binding=1,std430) readonly buffer Mf{vec4 mf[];};
`;
export const foto={hu:1,u:{kC:'R',kM:'R',p1:'R',normalMap:'R'},vs:`${SKV}attribute float ao;attribute vec3 cv;attribute vec2 uv;varying float vAo;varying vec3 vR,vCv;varying vec2 vU;${VAR}void main(){vec3 transformed=position,objectNormal=normal;int o=gl_VertexIndex*6;transformed+=mf[o].xyz*mi0.x+mf[o+1].xyz*mi0.y+mf[o+2].xyz*mi0.z+mf[o+3].xyz*mi0.w+mf[o+4].xyz*mi1.x+mf[o+5].xyz*mi1.y;vAo=ao;vR=position;vCv=cv;vU=uv;${SK}}`,
 fs:`uniform sampler2D kC,kM,p1,normalMap;uniform vec3 tn,th,cS,cF,cvf;uniform float md,fp,wet;varying float vAo;varying vec3 vR,vCv;varying vec2 vU;${VAR}${NOI}${PBR}${VEL}void main(){if(dot(cvf,step(vec3(.5),vCv))>.5)discard;if(fp>.5&&(vR.y>1.30||abs(vR.x)<.20&&vR.y>.93))discard;${INI}
 vec3 T0=texture2D(kC,vU).rgb,M0=texture2D(kM,vU).rgb,zc=T0*tn;bool cab=vU.x<.5;float tela=cab?0.:smoothstep(.30,.70,M0.g),px=fwidth(vR.x)+fwidth(vR.y)+fwidth(vR.z),rgh=.60-M0.r*.42-.05*wet,ojo=cab?smoothstep(.098,.106,vU.x)*smoothstep(.178,.170,vU.x)*smoothstep(.165,.155,vU.y):0.,nk=0.,bmp=.12,nf=700.,pelo=0.;
 if(cab){float hp=M0.b*(1.-ojo);pelo=hp;zc=mix(zc,T0*th,hp);rgh=mix(rgh,.72,hp);zc=mix(zc,T0*.80,ojo);rgh=mix(rgh,.07,ojo);bmp*=1.-max(hp,ojo);}
 else{float dr=(1.-tela)*smoothstep(.835,.865,n3(vR*vec3(330.,250.,330.)))*(1.-smoothstep(.0010,.0036,px))*wet;rgh=mix(rgh,.14,min(1.,dr));nk=dr;
  if(tela>.01){vec3 q=T0*vec3(1.12,1.,.84);if(md>.5){float fl=M0.b;q=md>2.5?texture2D(p1,vU*vec2(5.6,2.8)).rgb:cS*(.86+M0.r*1.3);if(md>1.5&&md<2.5)q=mix(q,cF*(.75+M0.r),fl);}float e=M0.g*(1.-M0.g)*4.;q*=1.-.40*e*tela;zc=mix(zc*(1.-.30*e),q,tela);rgh=mix(rgh,.74-.12*wet,tela);bmp=mix(bmp,.24,tela);nf=mix(700.,1500.,tela);}}
 rgh=clamp(rgh,ojo>.5?.06:.36,1.);vec3 Nb=N;{vec3 t=texture2D(normalMap,vU).xyz*2.-1.;t.xy*=.9;N=normalize(mix(rel3(N,vW,vU,t),N,ojo));}
 {float k=(1.-smoothstep(.0009,.0030,px))*bmp;if(k>.01){vec3 q=vR*nf;N=normalize(N+(vec3(n3(q),n3(q+19.),n3(q+41.))-.5)*k);}}
 float cA=mix(clamp(vAo*1.5,0.,1.),1.,.12);vec3 c;if(ojo>.5){Sup S_=Sup(zc,0.,rgh,1.,.03,vec3(0.),cA*.9,.8,vec3(.04));c=pbr(S_,N,Nb,Ng,V,vW,rot);}else c=piel(zc,N,Nb,Ng,V,vW,rgh,cA,rot,max(tela,pelo*.7));sale(applyFog(c,-V,D,vW.y),1.,N,zc,cA,vel());}`};
// camisa al viento, bañador y bikini: mismo dibujo que en la versión anterior con tela de verdad (sin brillo de plástico)
export const playa=(V0,F0)=>({hu:1,u:{kC:'R',kG:'R',p1:'R',p2:'R',normalMap:'R'},vs:`${SKV}attribute float ao,part;attribute vec2 pu,uv;varying float vAo,vPt;varying vec3 vR;varying vec2 vKu,vPu;uniform float top,tl;uniform vec4 wv;${VAR}
${V0.cam}void main(){vec3 transformed=position,objectNormal=normal;${V0.nor}vAo=ao;vPt=part;vR=position;vKu=uv;vPu=pu;transformed+=cD;${SK}}`,
 fs:`uniform sampler2D kC,kG,p1,p2,normalMap;uniform vec3 skn,hrc,ct,neck;uniform float fp,wet,tl,top,sho;varying float vAo,vPt;varying vec3 vR;varying vec2 vKu,vPu;${VAR}${NOI}${PBR}${VEL}void main(){${INI}vec4 diffuseColor=vec4(1.);
${F0}
 vec3 Nb=N;N=rel3(N,vW,vKu,mN);{float k=(1.-smoothstep(.0009,.0030,px))*bmp;if(k>.01){vec3 q=vR*(pt==0?620.:nk);N=normalize(N+(vec3(n3(q),n3(q+19.),n3(q+41.))-.5)*k);}}
 float cA=clamp(vAo*1.6,0.,1.)*mix(1.,cav,.5);cA=pt==0?mix(cA,1.,.14):mix(cA,1.,.26);rgh=clamp(pt==3?rgh:max(rgh,pt==0?.38:.55),.04,1.);vec3 zz=diffuseColor.rgb,c;
 if(pt==0||pt==3||mtl>.5){if(mtl>.5||pt==3){Sup S_=Sup(zz,mtl,rgh,pt==3?1.:0.,.03,vec3(0.),cA,1.,vec3(.04));c=pbr(S_,N,Nb,Ng,V,vW,rot);}else c=piel(zz,N,Nb,Ng,V,vW,rgh,cA,rot,0.);}
 else{c=piel(zz,N,Nb,Ng,V,vW,rgh,cA,rot,1.);c+=bajo(zz*sunL*gV*.10*max(-dot(N,sun),0.),vW);}
 sale(applyFog(c,-V,D,vW.y),1.,N,zz,cA,vel());}`});
export const pelo=(tail,V0,F0)=>({u:{},vs:`attribute vec3 tg;attribute vec2 ra,uv;uniform vec3 tp[7],cap;uniform float wnd,ht,cap2;varying vec2 vHu,vRa;varying vec3 vR,vTg;${VAR}
${V0.fun}void main(){${V0.nor}vec3 transformed=position;${V0.pos}vTg=normalize(mat3(nm0_.xyz,nm1_.xyz,nm2_.xyz)*${tail?'gira(tg)':'tg'});${FIN}}`,
 fs:`uniform vec3 color,cap;varying vec2 vHu,vRa;varying vec3 vR,vTg;${VAR}${NOI}${PBR}${VEL}void main(){vec3 V=cameraPosition-vW;float D=length(V);V/=D;vec3 N=normalize(vN),Ng=N;float rot=ign(gl_FragCoord.xy)*6.28;vec4 diffuseColor=vec4(color,1.);
${F0}
 float al=diffuseColor.a;if(al<.05)discard;vec3 z=diffuseColor.rgb,T_=normalize(vTg),L=sun,H=normalize(L+V);float v=sunVis(vW,N,rot),tl=dot(T_,L),dl=sqrt(max(0.,1.-tl*tl)),wr=clamp((dot(N,L)+.42)/1.42,0.,1.),j=(vRa.x-.5)*.16;float a=dot(normalize(T_+N*(.05+j)),H),b=dot(normalize(T_-N*(.13-j)),H);float s1=pow(max(0.,1.-a*a),90.),s2=pow(max(0.,1.-b*b),14.),tr=pow(max(dot(-V,L),0.),6.),ds=mix(.35,1.,vRa.y),k=mix(.30,1.,vRa.y);
 vec3 c=z*.31831*(sunL*v*wr*(.35+.65*dl)*.85*ds*3.14159*.27*1.2+(irr(N)+focos(vW,N,.4))*k);c+=sunL*v*wr*ds*(s1*.022+s2*.17*z)+sunL*v*tr*z*.22*ds;vec3 R=reflect(-V,normalize(N-T_*dot(N,T_)*.8));c+=amb(R,.55)*z*.16*k;sale(applyFog(c,-V,D,vW.y),al,N,z,k,vel());}`});
// casas de Las calas
export const casas={u:{tA:'R',tB:'R',tC:'R'},vs:`attribute vec4 cr;varying vec4 vCr;varying vec3 vLp;${VAR}void main(){vec3 transformed=(instanceMatrix*vec4(position,1.)).xyz,objectNormal=normalize(mat3(instanceMatrix)*normal);vCr=cr;vLp=position;${FIN}}`,
 fs:`uniform sampler2D tA,tB,tC;varying vec4 vCr;varying vec3 vLp;${VAR}${NOI}${PBR}${VEL}vec2 uvP(vec3 p,vec3 n){n=normalize(n);vec2 t=normalize(vec2(n.z,-n.x)+1e-5);return abs(n.y)>.7?p.xz:vec2(dot(p.xz,t),p.y);}
 void main(){if(espejo>.5&&vW.y<clip)discard;${INI}float a=texture2D(noi,vW.xz/5.3+vW.y/7.1).a,b=texture2D(noi,vec2((vW.x+vW.z)/1.9,vW.y/11.)).a,c=texture2D(noi,vW.xy/.9+vW.z).r;float g=step(.5,vCr.a);vec3 k=vCr.rgb*(1.-.22*g*smoothstep(.45,.75,b)*smoothstep(4.,0.,vLp.y)-.13*g*smoothstep(.5,.8,a))*(.95+.1*c);k=mix(k,k*vec3(.72,.66,.56),g*smoothstep(1.1,-.1,vLp.y+a)*.6);
 if(g>.5){vec2 q=uvP(vW,vN);float cl=step(.36,max(vCr.r,max(vCr.g,vCr.b)));vec3 A=texture2D(tA,q/3.1).rgb*4.,Bb=clamp(texture2D(tB,q/5.3+a).rgb*4.,0.,1.35);float w=smoothstep(.42,.74,a*.7+b*.4)*.6;k*=mix(vec3(1.),mix(A,Bb,w),cl>.5?.75:.5);k*=1.-.30*smoothstep(.55,.85,b)*smoothstep(.4,.7,a);vec3 t=texture2D(tC,q/3.1).rgb*2.-1.,n=normalize(vN),T_=abs(n.y)>.7?vec3(1.,0.,0.):normalize(vec3(n.z,0.,-n.x)),Bt=abs(n.y)>.7?vec3(0.,0.,1.):vec3(0.,1.,0.);N=normalize(N+(T_*t.x+Bt*t.y)*.8);}
 Sup S_=Sup(k,0.,clamp(vCr.a,.05,1.),0.,.1,vec3(0.),1.,.9,vec3(.04));vec3 o=pbr(S_,N,Ng,Ng,V,vW,rot);sale(applyFog(o,-V,D,vW.y),1.,N,k,1.);}`};
