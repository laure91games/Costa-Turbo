// Cabecera común del motor Ultra: datos del cuadro, sombras, luz, niebla y salida a los búferes
export const S=1844,T=S.toFixed(1),NW=14,NL=8;
export const CAB=`#version 450
layout(set=0,binding=0,std140) uniform G_{mat4 projectionMatrix,viewMatrix,VP0,pVP,iVP,smMA,smMB,smMC,reflM;vec4 sh_[9];vec4 wA[${NW}],wB[${NW}],wP[${NW}];vec4 luP[${NL}],luC[${NL}];
 vec3 cameraPosition;float time;vec3 sun;float fogB;vec3 sunL;float clipG;vec2 res;vec2 nf;vec3 fwd;float cuadro;vec3 pcam;float ptime;vec4 jit;float nluz,espejo,uwOn,noche;vec3 bruma;float lente;};
layout(set=0,binding=1) uniform sampler sR;layout(set=0,binding=2) uniform sampler sC;layout(set=0,binding=3) uniform samplerShadow sS;
layout(set=0,binding=5) uniform texture2D ter_;layout(set=0,binding=6) uniform texture2D caus_;layout(set=0,binding=7) uniform texture2D noi_;
layout(set=0,binding=8) uniform texture2D smA_;layout(set=0,binding=9) uniform texture2D smB_;layout(set=0,binding=10) uniform texture2D smC_;layout(set=0,binding=11) uniform textureCube env_;
#define texture2D texture
#define dFdx(x) dFdxFine(x)
#define dFdy(x) (-dFdyFine(x))
#define env samplerCube(env_,sC)
#define ter sampler2D(ter_,sC)
#define caus sampler2D(caus_,sR)
#define noi sampler2D(noi_,sR)
#define clip clipG
`;
// sombras: C, nítida, sigue al jugador y lleva lo que se mueve; A, media, lo fijo de alrededor; B, toda la bahía
export const MUNDO=`float gSh=1.;
float ign(vec2 p){p+=5.588238*mod(cuadro,64.);return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715))));}
const vec2 PD[12]=vec2[12](vec2(-.326,-.406),vec2(-.840,-.074),vec2(-.696,.457),vec2(-.203,.621),vec2(.962,-.195),vec2(.473,-.480),vec2(.519,.767),vec2(.185,-.893),vec2(.507,.064),vec2(.896,.412),vec2(-.322,-.933),vec2(-.792,-.598));
#define SMP(N_,T_,K_) float N_(mat4 M,vec3 p,float r,float rot,out float in_){vec3 q=(M*vec4(p,1.)).xyz;vec2 e=abs(q.xy-.5);in_=step(max(e.x,e.y),.495)*step(q.z,1.);if(in_<.5)return 1.;float c=cos(rot),s=sin(rot),a=0.;for(int i=0;i<K_;i++){vec2 o=mat2(c,s,-s,c)*PD[i]*r;a+=textureLod(sampler2DShadow(T_,sS),vec3(q.xy+o,q.z),0.);}return a/float(K_);}
SMP(smpA,smA_,10)
SMP(smpB,smB_,8)
SMP(smpC,smC_,12)
float sunVis(vec3 p,vec3 n,float rot){if(noche>.5)return 1.;float i,k;vec3 b=n*.22+sun*.12;float a=smpA(smMA,p+b,.00055,rot,i);if(i<.5)a=smpB(smMB,p+n*.8+sun*.4,.0005,rot,i);if(a>.004){float c=smpC(smMC,p+n*.030+sun*.022,.0010,rot,k);if(k>.5)a=min(a,c);}return a;}
float sun1(vec3 p){if(noche>.5)return 1.;vec3 q=(smMA*vec4(p,1.)).xyz;vec2 e=abs(q.xy-.5);bool a=max(e.x,e.y)<.495&&q.z<1.;vec3 w=(smMB*vec4(p+sun*.4,1.)).xyz;float s=textureLod(sampler2DShadow(smA_,sS),q-vec3(0.,0.,.0002),0.),t=textureLod(sampler2DShadow(smB_,sS),w,0.);return a?s:t;}
vec3 irr(vec3 n){return max(vec3(0.),.886227*sh_[0].xyz+1.023328*(sh_[1].xyz*n.y+sh_[2].xyz*n.z+sh_[3].xyz*n.x)+.858086*(sh_[4].xyz*n.x*n.y+sh_[5].xyz*n.y*n.z+sh_[7].xyz*n.x*n.z)+sh_[6].xyz*(.743125*n.z*n.z-.247708)+.429043*sh_[8].xyz*(n.x*n.x-n.y*n.y));}
// niebla: baja y densa junto al agua, con el color del cielo que hay detrás y el resplandor del sol
float niebla(float d,float y){return 1.-exp(-d*fogB*exp(-max(y,0.)*.0035));}
vec3 applyFog(vec3 c,vec3 v,float d,float y){float f=niebla(d,y);vec3 k=textureLod(env,normalize(vec3(v.x,max(v.y,.0)*.6+.035,v.z)),3.6).rgb*bruma;float m=max(dot(v,sun),0.);k+=sunL*.05*pow(m,6.);return mix(c,k,f);}
const vec3 AB=vec3(.42,.075,.052);
vec3 under(vec3 E,vec3 Es,vec3 p,out vec3 Eo){float d=max(-p.y,0.);vec3 T_=exp(-AB*d*1.15);float c=1.;if(d>.02&&noche<.5){vec2 u=p.xz+sun.xz/max(sun.y,.2)*d*.4;float a=textureLod(caus,u/7.3+vec2(time*.013,time*.009),0.).r,b=textureLod(caus,u/9.1-vec2(time*.011,-time*.012)+.4,0.).r,e=textureLod(caus,u/3.7+vec2(-time*.021,time*.017),0.).r;c=mix(1.,min(a*a,b*b)*6.*2.9*(.7+.6*e)+.22,min(1.,d*.9)*exp(-d*.10));}Eo=Es*T_*c;return E*T_;}
// de noche: resplandor de la ciudad y farolas, con el mapa de luz que viaja en la textura de las cáusticas
vec3 farol(vec3 p,vec3 N){if(noche<.5)return vec3(0.);vec3 e=vec3(.150,.140,.150)*(.7+.3*N.y);vec2 u=p.xz/${T}+.5;if(max(abs(u.x-.5),abs(u.y-.5))>.499)return e*.5;vec4 t=textureLod(caus,u,0.);float h=max(p.y-max(textureLod(ter,u,0.).r,0.),0.),k=1./(1.+h*h*.012);vec2 d=t.ba*2.-1.;float f=.32+.68*clamp(N.y*.85+dot(N.xz,d)*1.25,0.,1.);t.rg*=t.rg;return e+(vec3(1.,.60,.27)*t.r+vec3(.74,.88,1.)*t.g)*8.*k*f;}
// suelo recién llovido: se oscurece y cada farola deja su reflejo alargado hacia quien mira
vec3 charco(vec3 c,vec3 al,vec3 V,vec3 p){vec3 o=cameraPosition-p;float q=textureLod(noi,p.xz/7.3,0.).a,q2=textureLod(noi,p.xz/1.7,0.).r,w=mix(.10,1.,smoothstep(.50,.70,q))*smoothstep(.52,.28,1.-min(al.r,min(al.g,al.b))/max(max(al.r,al.g),.004));if(w<.02||o.y<.1)return c;vec2 d=-o.xz/max(o.y,.8);vec3 r=vec3(0.);
 for(int i=0;i<4;i++){float s=3.2+float(i)*1.6;vec2 u=(p.xz+d*s+(q2-.5)*1.6)/${T}+.5;vec4 t=textureLod(caus,u,0.);t.rg*=t.rg*8.;r+=(vec3(1.,.60,.27)*t.r+vec3(.74,.88,1.)*t.g)*smoothstep(1.,2.4,t.r+t.g);}
 float F=.03+.97*pow(1.-max(V.y,0.),5.);vec3 k=textureLod(env,normalize(vec3(-V.x,max(V.y,.05),-V.z)),2.).rgb;return c*(1.-.45*w)+(r*.16+k)*F*w;}
// focos de color: escenarios, pantallas y farolas cercanas
vec3 focos(vec3 p,vec3 N,float env_l){vec3 s=farol(p,N);for(int i=0;i<int(nluz);i++){vec3 d=luP[i].xyz-p;float q=dot(d,d),r=luP[i].w;s+=luC[i].rgb*clamp((dot(N,d)*inversesqrt(q+.01)+env_l)/(1.+env_l),0.,1.)*r*r/(q+r*r);}return s;}
// el agua devuelve luz desde abajo
vec3 rebote(vec3 N){return sunL*max(sun.y,.1)*.055*(1.-.5*N.y)*vec3(1.,.90,.76);}
vec3 gE=vec3(0.);float gAo=1.;
vec3 lit(vec3 al,vec3 N,vec3 Ng,vec3 V,vec3 p,float rough,float ao,float spec,float rot){float nl=max(dot(N,sun),0.)*smoothstep(-.08,.10,dot(Ng,sun));float v=nl>.001?sunVis(p,Ng,rot)*gSh:0.;vec3 Es=sunL*nl*v,E=irr(N)*ao+rebote(N)*ao;if(p.y<0.){vec3 o;E=under(E,Es,p,o);Es=o;spec*=clamp(1.+p.y*4.,0.,1.);}gAo=ao;
 E+=focos(p,N,.25)*ao;vec3 c=al*.31831*(Es+E);vec3 h=normalize(V+sun);float a=rough*rough,a2=a*a,nh=max(dot(N,h),0.),nv=max(dot(N,V),.03),d=nh*nh*(a2-1.)+1.;float D=a2/(3.1416*d*d),k=a*.5;float G=.25/((nl*(1.-k)+k)*(nv*(1.-k)+k));float F=.04+.96*pow(1.-max(dot(h,V),0.),5.);c+=Es*min(D*G*F,12.)*spec;
 float Fe=(.04+max(1.-rough,.04)*pow(1.-nv,5.))*spec;vec3 R=reflect(-V,N);c+=textureLod(env,vec3(R.x,abs(R.y),R.z),rough*6.).rgb*Fe*ao*ao;if(noche>.5){c+=focos(p,N,.25)*(.02+.40*pow(1.-nv,4.))*(1.-rough)*spec;if(Ng.y>.88&&p.y>.25)c=charco(c,al,V,p);}return c;}
`;
export const OCT=`vec2 octo(vec3 n){n/=abs(n.x)+abs(n.y)+abs(n.z);return n.y>=0.?n.xz:(1.-abs(n.zx))*vec2(n.x>=0.?1.:-1.,n.z>=0.?1.:-1.);}
vec3 deocto(vec2 p){vec3 n=vec3(p.x,1.-abs(p.x)-abs(p.y),p.y);if(n.y<0.)n.xz=(1.-abs(n.zx))*vec2(n.x>=0.?1.:-1.,n.z>=0.?1.:-1.);return normalize(n);}
`;
// color; normal y velocidad (9 = quieto, se saca de la profundidad; 9 y 5 = además, sin desenfoque); color propio y oclusión del material
export const SALIDA=`layout(location=0) out vec4 o0_;layout(location=1) out vec4 o1_;layout(location=2) out vec4 o2_;
${OCT}void sale(vec3 c,float a,vec3 N,vec3 al,float ao,vec2 ve){if(a<.995&&a<=ign(gl_FragCoord.xy+17.))discard;o0_=vec4(clamp(c,vec3(0.),vec3(900.)),1.);o1_=vec4(octo(N),a>1.5?vec2(9.,5.):ve);o2_=vec4(sqrt(clamp(al,0.,1.)),clamp(ao,0.,1.));}
void sale(vec3 c,float a,vec3 N,vec3 al,float ao){sale(c,a,N,al,ao,vec2(9.));}
`;
export const OBJ=`layout(set=2,binding=0,std140) uniform O_{mat4 modelMatrix,pModel;vec4 nm0_,nm1_,nm2_;vec4 extra;};
`;
