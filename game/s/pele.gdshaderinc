// personagem e armas: luz assada lida no ponto do corpo, textura no mesmo padrão dos cenários
#include "res://s/dl.gdshaderinc"
uniform sampler2D ta:source_color,filter_linear_mipmap_anisotropic; uniform sampler2D tn:filter_linear_mipmap; uniform sampler2D lt:filter_linear,repeat_disable; uniform sampler2D nz:filter_linear_mipmap; uniform float glass=0.0; uniform float solid=0.0; uniform vec3 col:source_color=vec3(1.0); uniform float gloss=0.6; uniform float paint=0.0; uniform float sss=0.0; uniform float corta=0.0; uniform float vc=0.0; uniform float pelo=0.0; uniform sampler2D td:filter_linear_mipmap_anisotropic,repeat_enable; uniform float det=0.0; uniform float det_n=0.8;
varying vec3 wp; varying vec3 wn; varying vec3 wt; varying vec3 wb;
varying vec4 fg;
#ifdef DENSO
uniform vec3 vlu=vec3(1.0,0.8,0.1);
#else
varying vec3 vl;
#endif
#ifdef FERIDA
uniform vec4 fer[24]; uniform int nfer=0; uniform sampler2D tc:source_color,filter_linear_mipmap_anisotropic,repeat_enable; uniform float baba=0.0; uniform float fet[24]; uniform float tempo=0.0; varying float fe; varying vec3 rp; varying vec3 fm; // x carne aberta, y sangue em volta e escorrido, z fundura
#endif
void vertex(){
#ifdef FERIDA
	rp=CUSTOM0.xyz; fm=vec3(0.0); fe=0.0; for(int i=0;i<nfer;i++){ vec3 e=rp-fer[i].xyz; float r=fer[i].w; float d=length(e)/r; if(d<9.0){ float k=1.0-smoothstep(0.0,1.0,d); fm.z=max(fm.z,k); fm.x=max(fm.x,1.0-smoothstep(0.55,1.12,d)); fm.y=max(fm.y,1.0-smoothstep(0.8,2.3,d)); VERTEX-=NORMAL*r*0.62*k*k; } if(e.y<0.02&&e.y>-1.95){ float ra=max(r,0.075); float co=min(ra*3.0+max(tempo-fet[i],0.0)*0.28,1.9); fe=max(fe,(1.0-smoothstep(0.6,2.0,length(e.xz)/(ra*1.25+max(-e.y,0.0)*0.42)))*(1.0-smoothstep(co*0.65,co,-e.y))*(1.0-0.42*smoothstep(0.15,1.3,-e.y))); } } // o sangue desce pelo corpo com o tempo
#endif
#ifdef DENSO
	wp=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz; mat3 m=mat3(MODEL_MATRIX); wn=m*NORMAL; wt=m*TANGENT; wb=m*BINORMAL; fg=fogv(wp,CAMERA_POSITION_WORLD); } // a luz do lugar é uma só para o corpo inteiro: vem pronta do jogo (vlu, em corpo.gd) em vez de cinco leituras por ponto
#else
	wp=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz; mat3 m=mat3(MODEL_MATRIX); wn=normalize(m*NORMAL); wt=normalize(m*TANGENT); wb=normalize(m*BINORMAL); vec2 lu=MODEL_MATRIX[3].xz/WS+0.5; vec2 ld=vec2(0.0006,0.00022); vec3 l=lmdec((textureLod(lt,lu,0.0).rgb*2.0+textureLod(lt,lu+ld,0.0).rgb+textureLod(lt,lu-ld,0.0).rgb+textureLod(lt,lu+vec2(-ld.y,ld.x),0.0).rgb+textureLod(lt,lu+vec2(ld.y,-ld.x),0.0).rgb)/6.0); vl=vec3(clamp(l.r/0.46,0.0,1.0),max(l.g*1.75,0.34),l.b*1.4+0.05); fg=fogv(wp,CAMERA_POSITION_WORLD); }
#endif
void fragment(){
#ifdef DENSO
	vec3 vl=vlu;
#endif
	if(corta>0.5){ float dc=distance(wp,CAMERA_POSITION_WORLD); float bx=smoothstep(0.55,0.88,INV_VIEW_MATRIX[2].y); /* olhando para baixo o corpo já recuou: corta só o que encosta na câmera e o peito continua inteiro */ if(UV2.x>0.4?dc<0.10:(dc<mix(0.26,0.12,bx)||(bx<0.5&&dc<0.50&&wp.y>CAMERA_POSITION_WORLD.y-(corta>1.5?0.42:0.25)&&distance(wp.xz,CAMERA_POSITION_WORLD.xz)<0.25))) discard; } vec3 v=normalize(CAMERA_POSITION_WORLD-wp); vec3 ng=normalize(wn); vec4 a=texture(ta,UV); vec4 t=texture(tn,UV); if(vc>0.5) a.rgb*=pow(COLOR.rgb,vec3(0.75)); // fio e cordão: a cor vem no ponto
#ifdef CUT
	if(a.a<0.42) discard;
	if(!FRONT_FACING) ng=-ng;
#endif
	vec2 dn=vec2(0.0); if(det>0.0){ vec4 d=texture(td,UV*det); a.rgb*=clamp(d.r*2.0,0.4,1.6)*(0.45+0.55*clamp(d.b*2.0,0.3,1.3)); dn=(d.ag*2.0-1.0)*det_n; } // trama do tecido escaneado
#ifdef FERIDA
	{ vec3 q=rp*3.1; vec3 w=abs(normalize(cross(dFdx(rp),dFdy(rp))+vec3(1e-6))); w/=w.x+w.y+w.z; vec3 cn=texture(tc,q.zy).rgb*w.x+texture(tc,q.xz).rgb*w.y+texture(tc,q.xy).rgb*w.z; float ru=texture(nz,rp.xy*2.3+rp.z*1.7).r*0.6+texture(nz,rp.zy*7.1).r*0.4-0.5;
	a.rgb*=mix(1.0,0.44,smoothstep(0.12,0.62,dot(a.rgb,vec3(0.3,0.6,0.1)))); // osso claro não estoura na lanterna
	float ab=smoothstep(0.35,0.62,fm.x+ru*0.55); float sg=smoothstep(0.34,0.62,fm.y*0.9+ru*0.75)*(1.0-ab); vec3 sang=vec3(0.135,0.005,0.004);
	float la=rp.x*3.1+rp.z*2.7; float fi=texture(nz,vec2(la,rp.y*0.16)).r*0.65+texture(nz,vec2(la*2.7+0.3,rp.y*0.31)).g*0.35-0.5; float on=texture(nz,vec2(la*1.3,rp.y*0.8+tempo*0.22)).b-0.5; float esc=smoothstep(0.30,0.42,fe*0.80+fi*1.25+on*0.10)*smoothstep(0.02,0.16,fe)*(1.0-ab)*step(0.02,fe); sg=max(sg,esc); // filetes: o relevo do ruído esticado na vertical, com ondas descendo
	a.rgb=mix(a.rgb,sang*(0.6+0.8*a.g)*(0.45+1.1*smoothstep(-0.25,0.3,fi+on*0.5)),sg*(0.80+0.15*smoothstep(0.0,0.25,fi))); a.rgb=mix(a.rgb,cn*mix(1.35,0.55,fm.z),ab); t.r=mix(t.r,0.13+0.10*max(on,0.0),max(sg,ab)); t.b*=1.0-max(sg,ab); vec3 gf=normalize(cross(dFdx(wp),dFdy(wp))); if(dot(gf,v)<0.0) gf=-gf; ng=normalize(mix(ng,gf,ab*0.65));
	float mo=baba*smoothstep(0.55,0.95,rp.z)*smoothstep(2.35,1.9,rp.y); t.r=mix(t.r,0.13+0.12*max(ru,0.0),mo*(1.0-ab)*(1.0-t.b)); a.rgb*=1.0-0.18*mo; } // boca sempre molhada
#endif
	vec3 m; m.xy=(vec2(t.a,t.g)*2.0-1.0)*(det>0.0?1.28:1.0)+dn; m.z=sqrt(max(1.0-dot(m.xy,m.xy),0.05)); vec3 n=normalize(wt*m.x+wb*m.y+ng*m.z); if(vc>0.5) n=ng; /* fio, cordão e metal liso não têm desenho de relevo */ float nl=dot(ng,g_sun_dir);
	vec3 L=vec3(vl.r*smoothstep(-0.05-sss*0.25,0.9,nl)*(det>0.0?0.68:1.0),vl.g*(0.72+0.28*ng.y),vl.b); vec3 c=lit(a.rgb,n,ng,v,t.r,t.b,L,wp);
	if(pelo>0.0){ float rb=1.0-max(dot(n,v),0.0); c+=(a.rgb*1.6+vec3(0.05,0.04,0.025))*g_sun*vl.r*pelo*rb*rb*rb*(0.25+0.9*max(dot(-v,g_sun_dir),0.0))+a.rgb*amb(n)*0.35*pelo; } // pelo aceso no contraluz
	c+=a.rgb*vec3(1.0,0.32,0.16)*g_sun*vl.r*sss*smoothstep(-0.45,0.05,nl)*smoothstep(0.5,0.0,nl)*0.28; if(glass<0.5&&t.b<0.5){ float mx=max(max(c.r,c.g),c.b)*g_misc.x; if(mx>0.24){ float k=det>0.0?1.1:2.6; c*=(0.24+(mx-0.24)/(1.0+(mx-0.24)*k))/mx; } } // pano no sol guarda a cor
	if(corta>0.5&&UV2.x<=0.4) { float bx=smoothstep(0.55,0.88,INV_VIEW_MATRIX[2].y); c*=smoothstep(mix(0.24,0.16,bx),mix(0.46,0.33,bx),distance(wp,CAMERA_POSITION_WORLD)); } // a gola cortada some no escuro
	ALBEDO=tone(mix(c,fg.rgb,fg.a));
#if defined(DENSO) && !defined(COMPROF)
	ALPHA=1.0; // entra na passagem que desenha uma vez só (sem a passada de profundidade)
#endif
	}
