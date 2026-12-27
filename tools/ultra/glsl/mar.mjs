// El agua del motor Ultra
import {NW,T} from './comun.mjs';
export const LS=[61.7,17.3,4.63];
const L=LS.map(x=>x.toFixed(2));
export const agua=(RI)=>{const sc=RI?'sR_':'scat';return{u:{bed:'C',dsp:'R',der:'R',dspP:'R',fA:'R',foamT:'R',wk:'C',wf:'C',wl:'C',refl:'C',scC:'C',scD:'C'},
vs:`uniform sampler2DArray dsp,dspP;uniform sampler2D bed,wk,wl;uniform vec3 fan;uniform vec2 wkC,wlC,malla;uniform float wkW,chop;attribute vec2 nada;varying vec2 vP;varying vec3 vW;varying float vE;varying vec4 vCl,vPc;varying vec2 vL;
${RI}
void main(){int nx=int(malla.x+.5)+1,iv=gl_VertexIndex;vec2 g=vec2(float(iv%nx)/malla.x*2.-1.,float(iv/nx)/malla.y);float r=.3*pow(26000.,g.y);float a=fan.x+g.x*fan.y;vec2 p=cameraPosition.xz+vec2(sin(a),cos(a))*r-vec2(sin(fan.x),cos(fan.x))*1.4;if(espejo>.5)p=p;
 vec2 tu=p/${T}+.5;float d=26.;if(max(abs(tu.x-.5),abs(tu.y-.5))<.5)d=-textureLod(bed,tu,0.).r;float E=.22+.78*smoothstep(0.,11.,d);${RI?'E*=kRia(p);':''}
 vec3 o=vec3(p.x,0.,p.y),q=o;float sp=r*fan.z;for(int i=0;i<${NW};i++){float th=dot(wA[i].xy,p),f=1.-smoothstep(.5,1.6,sp*wB[i].z),t0=th+wA[i].z,t1=th+wP[i].z;o.xz-=wB[i].xy*sin(t0)*f*E;o.y+=wA[i].w*cos(t0)*f*E;q.xz-=wB[i].xy*sin(t1)*f*E;q.y+=wA[i].w*cos(t1)*f*E;}
 float l0=log2(max(sp*256./${L[0]},1.)),l1=log2(max(sp*256./${L[1]},1.)),k0=smoothstep(6.,3.5,l0)*chop*E,k1=smoothstep(5.,2.5,l1)*chop*(.4+.6*E);if(k0>0.){o+=textureLod(dsp,vec3(p/${L[0]},0.),l0).rgb*k0;q+=textureLod(dspP,vec3(p/${L[0]},0.),l0).rgb*k0;}if(k1>0.){o+=textureLod(dsp,vec3(p/${L[1]},1.),l1).rgb*k1;q+=textureLod(dspP,vec3(p/${L[1]},1.),l1).rgb*k1;}
 vec2 w=(o.xz-wkC)/wkW+.5;vec2 m=1.-smoothstep(vec2(.45),vec2(.5),abs(w-.5));if(m.x*m.y>0.){float h=textureLod(wk,w,0.).r*m.x*m.y;o.y+=h;q.y+=h;}
 {vec2 u=(o.xz-wlC)/560.+.5,q=1.-smoothstep(vec2(.45),vec2(.5),abs(u-.5));vL=vec2(0.);if(q.x*q.y>0.)vL=textureLod(wl,u,0.).rb*q.x*q.y*vec2(1.,.6);}
 float cu=r*r/12742000.;o.y-=cu;q.y-=cu;vP=p;vE=E;vW=o;vCl=VP0*vec4(o,1.);vPc=pVP*vec4(q,1.);gl_Position=projectionMatrix*viewMatrix*vec4(o,1.);}`,
fs:`uniform sampler2DArray der;uniform sampler2D bed,fA,foamT,wk,wf,refl,scC,scD;uniform vec2 wkC;uniform float wkW,rough,pix,caps,chop,rain,orl;uniform vec3 deep,scat;varying vec2 vP;varying vec3 vW;varying float vE;varying vec4 vCl,vPc;varying vec2 vL;
${RI}
float eye(vec2 u){return nf.x/max(texelFetch(scD,ivec2(u*res),0).r,1e-7);}
vec2 rings(vec2 p,float t){vec2 s=vec2(0.);for(int k=0;k<3;k++){vec2 q=p*(k==0?3.1:k==1?4.7:2.3)+float(k)*7.7,i=floor(q),f=q-i;vec3 h=fract(sin(vec3(dot(i,vec2(127.1,311.7)),dot(i,vec2(269.5,183.3)),dot(i,vec2(419.2,371.9))))*43758.5);float c=fract(t*1.35+h.z);vec2 d=f-.25-h.xy*.5;float r=length(d),w=(r-c*.42)*34.;s+=d/max(r,.01)*sin(w)*exp(-w*w*.10)*(1.-c)*.55;}return s;}
const mat2 R1=mat2(.8,.6,-.6,.8),R2=mat2(.28,.96,-.96,.28);
void main(){vec3 V=cameraPosition-vW;float D=length(V);V/=D;
 float fp=D*pix/max(abs(V.y),.03)*.6;vec2 g=vec2(0.);float jx=1.,jz=1.,jq=0.,var=0.;
 for(int i=0;i<${NW};i++){float th=dot(wA[i].xy,vP)+wA[i].z,k=wB[i].z,w=exp(-k*k*fp*fp*.35),a=wA[i].w*vE;float s=sin(th),c=cos(th)*k*wB[i].w*a;g-=wA[i].xy*a*s*w;vec2 dr=wA[i].xy/k;jx-=dr.x*dr.x*c*w;jz-=dr.y*dr.y*c*w;jq-=dr.x*dr.y*c*w;var+=(1.-w*w)*a*a*k*k*.5;}
 float J=jx*jz-jq*jq;vec2 sl=vec2(g.x*jz-g.y*jq,g.y*jx-g.x*jq)/max(J,.25);
 float gu=texture2D(noi,vP/330.+time*.0016).a,gv=texture2D(noi,vP/117.-time*.003).a,gust=.46+1.02*gu*.6+1.02*gv*.4;
 // tres mares de detalle a escalas que no casan entre sí; el mediano y el fino, además, girados para que no se vea la repetición
 float kA=chop*vE*(.74+.40*gust),kB=rough*(.40+.60*vE)*gust,kC=kB*mix(1.05,.55,smoothstep(20.,120.,D));
 vec2 uB=R1*vP/${L[1]},uC=R2*vP/${L[2]};vec4 a1=texture(der,vec3(vP/${L[0]},0.)),b1=texture(der,vec3(uB,1.)),c1=texture(der,vec3(uC,2.)),b2=texture(der,vec3(R2*vP/43.7+.37,1.));
 vec2 bs=b1.xy*R1,cs=c1.xy*R2,b3=b2.xy*R2;sl+=a1.xy*kA+bs*kB+cs*kC+b3*kB*.42;
 var+=max(0.,a1.z-dot(a1.xy,a1.xy))*kA*kA*.5+max(0.,b1.z-dot(b1.xy,b1.xy))*kB*kB*.5+max(0.,c1.z-dot(c1.xy,c1.xy))*kC*kC*.5+max(0.,b2.z-dot(b2.xy,b2.xy))*kB*kB*.09+(kB*kB-kC*kC)*.004;
 if(rain>.01&&D<70.){sl+=rings(vP,time)*rain*.55*(1.-smoothstep(25.,70.,D));var+=rain*.006;}
 // estela: relieve, espuma, remolino y burbujas bajo la superficie
 vec2 w=(vW.xz-wkC)/wkW+.5;vec2 m=1.-smoothstep(vec2(.45),vec2(.5),abs(w-.5));float mm=m.x*m.y;vec4 es=vec4(0.);
 if(mm>0.){float e=1.1/1024.;vec2 q=vec2(texture2D(wk,w+vec2(e,0.)).r-texture2D(wk,w-vec2(e,0.)).r,texture2D(wk,w+vec2(0.,e)).r-texture2D(wk,w-vec2(0.,e)).r)/(2.*e*wkW);sl+=clamp(q,-1.3,1.3)*mm;es=texture2D(wf,w)*mm;sl+=(cs*1.7+bs*1.9+a1.yx*.5)*es.g*.9;var+=es.g*.012;}
 es.rb=max(es.rb,vL*(1.-mm));
 float wf_=es.r,wt=es.g,wb=es.b;
 vec3 N=normalize(vec3(-sl.x,1.,-sl.y));float nv=dot(N,V);if(nv<.02){N=normalize(N+V*(.03-nv));nv=max(dot(N,V),.015);}
 float rot=ign(gl_FragCoord.xy)*6.28;float sh=sunVis(vW,vec3(0.,1.,0.),rot);
 vec2 tu=vW.xz/${T}+.5;bool inw=max(abs(tu.x-.5),abs(tu.y-.5))<.5;float bd=26.;if(inw)bd=vW.y-texture2D(bed,tu).r;
 ${RI?'float kR=clamp((kRia(vW.xz)-.45)/.55,0.,1.);vec3 sR_=mix(vec3(.050,.092,.058),scat,kR),dR=mix(vec3(.012,.026,.020),deep,kR);':''}
 // lo de debajo, doblado por la superficie
 vec2 suv=gl_FragCoord.xy/res;float ew=dot(-V,fwd)*D,e0=eye(suv),th0=max(e0-ew,0.);vec2 of=vec2(dot(N.xz,vec2(viewMatrix[0][0],viewMatrix[2][0])),dot(N.xz,V.xz)*.6)*min(th0,3.)*.55/max(ew,1.5);vec2 ru0=clamp(suv+of,.001,.999);float e1=eye(ru0);{float k=clamp((e1-ew)/max(min(th0,3.),.05),0.,1.);if(k<.9){ru0=clamp(suv+of*k,.001,.999);e1=eye(ru0);}if(e1<ew+.02){ru0=suv;e1=e0;}}
 float path=max(e1-ew,0.)/max(dot(-V,fwd),.2);path=clamp(path,0.,max(bd,0.)*2.6/max(V.y+.25,.3)+6.);vec3 bedc=textureLod(scC,ru0,0.).rgb;vec3 Tr=exp(-AB*path*${RI?'mix(1.9,1.05,kR)':'.72'});
 vec3 am=irr(vec3(0.,1.,0.))+focos(vW,vec3(0.,1.,0.),.5);vec3 Ed=sunL*max(sun.y,.05)*mix(sh,1.,.12)*.95+am;float shal=exp(-max(bd,0.)*.10);
 vec3 body=mix(${RI?'dR':'deep'},${sc},shal*.8)*Ed*.31831;
 // las burbujas hundidas devuelven la luz: la estela se ve turquesa y lechosa por debajo de la espuma
 float bub=1.-exp(-wb*1.7-wt*.6);vec3 lech=(${sc}*2.0+vec3(.028,.066,.068))*Ed*.31831*1.30;
 vec3 water=mix(body,bedc,Tr*(1.-bub*.75));water=mix(water,lech,bub*.62);
 // luz que atraviesa la cresta cuando el sol queda detrás
 float cre=clamp(vW.y*.45+.2+(1.-J)*.35,0.,1.7)*vE,back=pow(max(dot(-V,normalize(sun+N*.42)),0.),3.5);water+=${sc}*sunL*sh*(back*cre*.95+.06*cre*max(0.,1.-nv))*(1.-wf_*.4)*1.05;
 // reflejo: cielo difuminado según lo picada que esté el agua en ese punto, y la escena reflejada encima
 float sg=sqrt(var+.0002);float F=.02+.98*pow(1.-nv,5.*exp(-2.69*sg))/(1.+22.7*pow(sg,1.5));vec3 R=reflect(-V,N);R.y=abs(R.y)+sg*.28;R=normalize(R);vec3 rf=textureLod(env,R,clamp(sqrt(sg*1.7)*6.,0.,5.)).rgb*bruma;
 {vec2 ru=suv;vec4 q=reflM*vec4(vW.x,0.,vW.z,1.);ru=vec2(q.x/q.w*.5+.5,.5-q.y/q.w*.5);ru.x+=dot(N.xz,vec2(viewMatrix[0][0],viewMatrix[2][0]))*.115;ru.y+=abs(sl.x*V.x+sl.y*V.z)*.115+sg*.05;vec4 rr=textureLod(refl,clamp(ru,.002,.998),clamp(log2(1.+sg*34.),0.,4.));if(noche>.5){vec4 s=vec4(0.);float lo=clamp(log2(1.+sg*13.),0.,3.),ab=.012+sg*.42,ji=ign(gl_FragCoord.xy+31.)-.5;for(int i=0;i<7;i++){float k=(float(i)-3.+ji)/3.5;s+=textureLod(refl,clamp(ru+vec2(0.,k*ab),.002,.998),lo)*exp(-k*k*1.6);}s/=4.9;rr=vec4(mix(rr.rgb,s.rgb,.8),mix(rr.a,s.a,.8));rr.rgb*=1.25;}rf=mix(rf,rr.rgb/max(rr.a,.001),smoothstep(0.,1.,rr.a)*.97);}
 vec3 col=mix(water,rf,F);
 // brillo del sol: mancha ancha según el oleaje y, de cerca, destellos sueltos de cada rizo
 vec3 hv=normalize(V+sun);vec2 z=-hv.xz/hv.y-sl;float s2v=var*1.1+.0006;float pd=exp(-dot(z,z)/(2.*s2v))/(6.2832*s2v);float fh=.02+.98*pow(1.-max(dot(hv,V),0.),5.);col+=sunL*sh*min(fh*pd/(4.*pow(max(hv.y,.2),4.)*max(nv,.12)),46.);
 for(int i=0;i<int(nluz);i++){vec3 d=luP[i].xyz-vW;float dl=length(d);vec3 l=d/dl,h=normalize(V+l);vec2 y=-h.xz/max(h.y,.05)-sl;float s2=s2v+.004;col+=luC[i].rgb*(luP[i].w*luP[i].w/(dl*dl+luP[i].w*luP[i].w))*min(.055*exp(-dot(y,y)/(2.*s2))/(6.2832*s2),3.)*F*3.;}
 // ---- espuma ----
 float n1=texture2D(noi,vP/61.).a,surge=sin(time*.9+n1*9.)*.5+.5,capA=texture2D(fA,vP/${L[0]}).r;float cap=(smoothstep(.66,.16,J+.10+(1.-a1.w)*0.)*1.05+capA*smoothstep(.95,.55,J)*smoothstep(.40,.62,gu*.5+gv*.5+.10*caps)*.95)*caps*vE;
 float n2=texture2D(noi,vP/19.+vec2(time*.006,0.)).a,n4=texture2D(noi,vP/5.3-vec2(0.,time*.009)).a,be=bd*orl,fr=bd*1.55+time*.42+n1*7.+n2*2.,li=smoothstep(.52,.97,sin(fr)*.5+.5)*smoothstep(3.6,.5,be)*smoothstep(.34,.60,n2*.6+n4*.4)/mix(1.,orl,.6),shore=smoothstep(.62+surge*.75,.02,be)*(.46+.60*smoothstep(.30,.64,n4*.62+n2*.38))+li*.62+smoothstep(4.5,.3,be)*.20*smoothstep(.40,.62,n1*.5+n2*.5);shore=min(shore,.24+.40*n4+.20*surge);${RI?'shore*=mix(smoothstep(1.7,.2,bd)*.8,1.,kR);':''}
 float cov=clamp(wf_*(.40+.95*n4)+cap+shore,0.,1.35);
 if(cov>.004){vec2 fu=vP+sl*.16;float far=smoothstep(45.,220.,D),px=max(fwidth(vP.x),fwidth(vP.y));
  // dibujo de encaje igualado: con cobertura c, tapa justo c de la superficie. Tres escalas; con remolino manda la burbuja fina
  vec4 f1=texture2D(foamT,fu/7.3),f2=texture2D(foamT,(R1*fu)/2.35+.37),f3=texture2D(foamT,(R2*fu)/.83+.13);float h=mix(f1.r*.56+f2.r*.44,f2.r*.42+f3.r*.58,clamp(wt*.9,0.,.75));h=mix(h,f3.g,.16);
  float c0=min(cov,1.),so=mix(.17,.32,clamp(px*6.,0.,1.)),fo=smoothstep(1.-c0-so*.35,1.-c0+so,h*.86+.07+.10*c0);fo=mix(fo,c0*.80,far*.8);fo*=smoothstep(0.,.10,cov);
  // relieve propio y luz: la espuma gruesa es blanca, la fina deja ver el agua
  vec2 e=vec2(.0032,0.);float q0=f2.r;vec2 gr=vec2(texture2D(foamT,(R1*fu)/2.35+.37+e.xy).r-q0,texture2D(foamT,(R1*fu)/2.35+.37+e.yx).r-q0)*R1;vec2 e3=vec2(.006,0.);gr+=.6*vec2(texture2D(foamT,(R2*fu)/.83+.13+e3.xy).r-f3.r,texture2D(foamT,(R2*fu)/.83+.13+e3.yx).r-f3.r)*R2;vec3 fN=normalize(vec3(-sl.x,1.,-sl.y)*vec3(.8,1.,.8)-vec3(gr.x,0.,gr.y)*mix(1.7,1.0,smoothstep(.5,1.1,cov))*(1.-far));
  float gro=smoothstep(.10,.85,fo*(.55+.6*c0)),hue=mix(.76,1.,smoothstep(.10,.8,h));float nl=clamp(dot(fN,sun)*.80+.20,0.,1.);vec3 fc=mix(vec3(.62,.70,.72),vec3(.82,.845,.85),gro)*hue*.31831*(mix(vec3(dot(sunL,vec3(.33))),sunL,.72)*nl*sh*1.12+(mix(vec3(dot(irr(fN),vec3(.27,.46,.27))),irr(fN),.45)+focos(vW,fN,.4))*1.06);
  fc+=.35*(${sc}*2.+.03)*sunL*sh*pow(max(dot(-V,sun),0.),3.)*(1.-gro);
  float op=max(fo*mix(.50,.97,gro),c0*.34*(.35+.85*f3.r)*(1.-far));col=mix(col,fc,op);N=normalize(mix(N,fN,op));}
 col=applyFog(col,-V,D,0.);sale(col,1.,N,vec3(0.),1.,clamp((vCl.xy/vCl.w-vPc.xy/vPc.w)*vec2(.5,-.5),-1.,1.));}`}};
// fondo del cielo
export const cielo={u:{eq:'R'},vs:`attribute vec2 nada;varying vec2 v;void main(){v=vec2(float((gl_VertexIndex<<1)&2),float(gl_VertexIndex&2))*2.-1.;gl_Position=vec4(v,0.,1.);}`,
fs:`uniform sampler2D eq;uniform float rot,gain,disc;varying vec2 v;vec3 sk(vec3 d){float u=(atan(d.z,d.x)-rot)*.15915494;float w=asin(clamp(d.y,-1.,1.))*.63661977;float y=(1.-w)*512./528.;vec3 c=textureLod(eq,vec2(fract(u),1.-clamp(y,.0003,.9997)),0.).rgb;c=min(c,vec3(.985));c*=c;return gain*1.2*c/(1.-c);}
void main(){vec4 p=iVP*vec4(v,1e-4,1.);vec3 d=normalize(p.xyz/p.w-cameraPosition),w=d;if(w.y<.0015)w=normalize(vec3(w.x,.0015,w.z));vec3 c=sk(w);float m=dot(d,sun);c+=sunL*disc*(smoothstep(.99996,.99999,m)*220.+.5*pow(max(m,0.),2600.)+.035*pow(max(m,0.),180.));sale(c,1.,vec3(0.,1.,0.),vec3(0.),1.);}`};
// luz del agua pulverizada: brilla a contraluz
const LUZ=`uniform float shade;vec3 light(vec3 V,vec3 p,float sv){float mu=max(dot(-V,sun),0.);vec3 a=irr(vec3(0.,1.,0.))*.62+irr(normalize(vec3(-V.x,.2,-V.z)))*.55+focos(p,vec3(0.,1.,0.),1.)*.9;float ph=.32+pow(mu,5.)*.62+pow(mu,48.)*1.1;vec3 s=mix(vec3(dot(sunL,vec3(.33))),sunL,.8);return .32*a+s*sv*ph*.28;}
uniform sampler2D scD;float eyeD(){return nf.x/max(texelFetch(scD,ivec2(gl_FragCoord.xy),0).r,1e-7);}
`;
export const gotas={sto:1,u:{scD:'C'},vs:`attribute vec2 nada;varying float vA,vK;varying vec2 vU;varying vec3 vW;uniform float obt;uniform vec3 vcam;
void main(){int k=gl_VertexIndex/6,j=gl_VertexIndex%6;vec2 q=j==0||j==3?vec2(-1.,-1.):j==1?vec2(1.,-1.):j==2||j==4?vec2(1.,1.):vec2(-1.,1.);vec4 a=pg[k*3],b=pg[k*3+1],c=pg[k*3+2];vA=0.;vK=0.;vU=q;vW=a.xyz;if(c.x<=0.){gl_Position=vec4(2.,2.,2.,1.);return;}
 vec4 v0=viewMatrix*vec4(a.xyz,1.),v1=viewMatrix*vec4(a.xyz-(b.xyz-vcam)*obt,1.);vec2 e=v0.xy-v1.xy;float l=length(e);e=l>1e-5?e/l:vec2(0.,1.);vec2 n=vec2(-e.y,e.x);float px=-v0.z*1.15/res.y,r=max(a.w,px);vec4 v=mix(v1,v0,q.y*.5+.5);v.xy+=n*q.x*r+e*q.y*r;float s=min(1.,a.w/px);vK=l*.5/r;vA=c.y*s*s*mix(1.,.42,min(1.,l/(a.w*16.)))*smoothstep(1.1,3.4,-v.z)*min(1.,c.x/b.w*4.);gl_Position=projectionMatrix*v;}`,
 fs:`varying float vA,vK;varying vec2 vU;varying vec3 vW;${LUZ}void main(){float y=abs(vU.y)*(1.+vK)-vK,q=length(vec2(vU.x,max(y,0.))),al=vA*smoothstep(1.,.30,q);if(al<.004)discard;vec3 V=normalize(cameraPosition-vW),c=light(V,vW,sun1(vW)*shade)*(1.60+.5*vU.x*vU.x);gl_FragColor=vec4(c*al,al);}`};
const nop=o=>({...o,vs:o.vs.replace(/\bposition\b(\.xy)?/g,'qp')});
const VH=`attribute vec4 a,b,c;varying float vA,vS,vE,vK;varying vec2 vU;varying vec3 vW;`,QD=`int j_=gl_VertexIndex%6;vec2 qp=j_==0||j_==3?vec2(-1.,-1.):j_==1?vec2(1.,-1.):j_==2||j_==4?vec2(1.,1.):vec2(-1.,1.);`,FH=`varying float vA,vS,vE,vK;varying vec2 vU;varying vec3 vW;`;
export const laminas=nop({u:{scD:'C',sp:'C'},vs:`${VH}attribute vec4 d;void main(){${QD}vec4 v=viewMatrix*vec4(a.xyz,1.);vec3 e=mat3(viewMatrix)*normalize(d.xyz+vec3(0.,1e-3,0.));float f=length(e.xy);vec2 y=f>1e-3?e.xy/f:vec2(0.,1.),x=vec2(y.y,-y.x)*(c.z>.5?1.:-1.);float L=mix(.62,1.30,f),t=1.-c.x;vec2 of=(x*position.x*.86+y*(position.y+.62)*L)*a.w;v.xy+=of;float al_=a.y+dot(of,viewMatrix[1].xy)-c.w;vec2 q=vec2(mod(d.w,4.),3.-floor(d.w*.25));vU=(q+clamp(position.xy*.5+.5,.004,.996))*.25;vW=a.xyz+vec3(0.,position.y*a.w*.5,0.);vE=-v.z;vA=c.y*smoothstep(0.,.07,t)*smoothstep(1.,.62,t)*mix(.45,1.,smoothstep(4.,8.5,-v.z))*smoothstep(2.2,5.,-v.z)+b.w*0.;vS=t;vK=al_/(.10+.16*a.w);gl_Position=projectionMatrix*v;}`,
 fs:`${FH}${LUZ}uniform sampler2D sp;void main(){vec3 q=texture2D(sp,vU).rgb;float t=vS,f=smoothstep(t*.80,t*.80+.62,q.r)*(1.-.30*t),g=q.b*smoothstep(1.,.5,t),al=clamp(f+g*(1.-f)*.70,0.,1.)*vA*clamp((eyeD()-vE)*2.6,0.,1.)*smoothstep(-.15,1.,vK);if(al<.004)discard;vec3 V=cameraPosition-vW;float D=length(V);V/=D;vec3 c=light(V,vW,sun1(vW)*shade)*(.62+1.20*q.g);c=applyFog(c,-V,D,1.);gl_FragColor=vec4(c*al,al);}`});
export const neblina=nop({u:{scD:'C'},vs:`${VH}void main(){${QD}vec4 v=viewMatrix*vec4(a.xyz,1.);float cs=cos(c.z),sn=sin(c.z);v.xy+=mat2(cs,sn,-sn,cs)*position.xy*a.w;vU=position.xy;vW=a.xyz;vE=-v.z;vA=c.y*smoothstep(mix(2.,.8,c.w),mix(8.,3.,c.w),-v.z);vS=c.x+floor(c.z*37.);vK=c.w;gl_Position=projectionMatrix*v;}`,
 fs:`${FH}${LUZ}void main(){float r=length(vU);if(r>1.)discard;float l=fract(vS),id=floor(vS);float n=texture2D(noi,vU*.17+id*.173).a*.6+texture2D(noi,vU*.43+id*.31+time*.01).r*.4;float t=1.-l;float al=smoothstep(.40+t*.30,1.02,n*1.18+(1.-r)*.34)*smoothstep(1.,.35,r)*vA*mix(.42,1.,vK)*clamp((eyeD()-vE)*.7,0.,1.);if(al<.003)discard;vec3 V=cameraPosition-vW;float D=length(V);V/=D;vec3 c=applyFog(light(V,vW,shade*.85)*mix(vec3(1.),vec3(.020,.019,.018),vK),-V,D,1.);gl_FragColor=vec4(c*al,al);}`});
export const lluvia=nop({u:{},vs:`attribute vec4 h;varying float vA;varying vec2 vU;void main(){${QD}vec3 B=vec3(34.,16.,34.);vec3 vel=vec3(3.2,-11.5-h.w*2.,2.2);vec3 p=h.xyz*B+vel*time;p=mod(p-cameraPosition,B)-B*.5+cameraPosition;vec4 v0=viewMatrix*vec4(p,1.),v1=viewMatrix*vec4(p-vel*.022,1.);vec2 d=v0.xy-v1.xy;float l=length(d);d/=max(l,1e-5);float px=-v0.z*.9/res.y,w=max(.0015,px);vec4 v=mix(v1,v0,position.y*.5+.5);v.xy+=vec2(-d.y,d.x)*position.x*w;vA=min(1.,.0032/px)*smoothstep(.5,2.,-v.z)*smoothstep(17.,9.,-v.z);vU=position.xy;gl_Position=projectionMatrix*v;}`,
 fs:`varying float vA;varying vec2 vU;void main(){float a=vA*.75*(1.-abs(vU.x));gl_FragColor=vec4(irr(vec3(0.,1.,0.))*.42*a,a);}`});
