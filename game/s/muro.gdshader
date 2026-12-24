shader_type spatial; render_mode unshaded,fog_disabled;
#include "res://s/dl.gdshaderinc"
// muralha: cor única por placa (tools/muro.py pele), sombra e oclusão das saliências, concreto escaneado de perto na escala da mão
uniform sampler2D tc:source_color,filter_linear_mipmap_anisotropic; uniform sampler2D tm:filter_linear_mipmap; uniform sampler2D td:filter_linear_mipmap,repeat_enable; uniform sampler2D dn:filter_linear_mipmap,repeat_enable; uniform sampler2D nz:filter_linear_mipmap,repeat_enable; uniform sampler2D tnum:filter_linear_mipmap; uniform vec2 pg=vec2(64.0,70.0);
varying vec3 wp; varying vec3 wn; varying vec3 lp; varying vec3 ln; varying vec2 ka;
void vertex(){ wp=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz; wn=mat3(MODEL_MATRIX)*NORMAL; lp=VERTEX; ln=NORMAL; ka=UV2; }
void fragment(){
	vec3 n=normalize(wn); vec3 a=abs(n); vec2 P=a.y>0.72?wp.xz:(a.x>a.z?vec2(wp.z,wp.y):vec2(wp.x,wp.y)); vec3 V=CAMERA_POSITION_WORLD-wp; float l=length(V); vec3 v=V/l; float kind=floor(ka.x+0.5); float ao=ka.y; float frente=step(0.6,ln.z);
	vec3 c=texture(tc,UV).rgb; vec3 m=texture(tm,UV).rgb; float sp=0.0; if(a.y>0.72) c=mix(c,vec3(0.105,0.098,0.084),0.65); float pl=m.b; c*=vec3(0.80,0.79,0.76);
	float p1=smoothstep(230.0,60.0,l); float p2=smoothstep(34.0,9.0,l);
	if(p1>0.0){ // aproxima: o grão do concreto entra em duas escalas
		vec4 d1=texture(td,P*vec2(0.105,-0.105)); float g=mix(1.0,d1.a*2.32,0.75); c*=mix(1.0,g,p1*(1.0-0.6*pl)*0.85);
		if(p2>0.0){ vec4 d2=texture(td,P*vec2(0.31,-0.31)+vec2(0.37,0.11)); c*=mix(vec3(1.0),d2.rgb*2.32,p2*(1.0-0.7*pl)*0.9); }
		vec3 b=mix(texture(dn,P*vec2(0.105,-0.105)).rgb,texture(dn,P*vec2(0.31,-0.31)+vec2(0.37,0.11)).rgb,0.6*p2)*2.0-1.0; vec3 t=normalize(cross(vec3(0.0,1.0,0.0),n)+vec3(1e-4,0.0,0.0)); vec3 bt=cross(n,t); n=normalize(n+(t*b.x+bt*b.y)*1.1*p1);
	}
	if(kind==2.0){ vec4 r=texture(nz,P*vec2(0.23,0.07)); vec4 r2=texture(nz,P*0.9); c=mix(vec3(0.050,0.048,0.045),vec3(0.125,0.058,0.028),smoothstep(0.35,0.70,r.r*0.7+r2.g*0.4))*(0.55+0.9*r2.r); sp=0.35; }
	else if(kind==3.0) c*=0.22;
	else if(kind==6.0&&ln.z>0.7){ bool um=wp.z<-700.0; vec2 u=vec2(lp.x/25.0+0.5,1.0-(lp.y-(um?pg.x:pg.y)-24.0)/50.0); if(u.x>0.0&&u.x<1.0&&u.y>0.0&&u.y<1.0) c=mix(c,vec3(0.58,0.53,0.42)*(0.55+0.6*dot(c,vec3(2.0))),textureLod(tnum,vec2(u.x*0.5+(um?0.0:0.5),u.y),log2(max(l*0.035,1.0))).r*0.92); }
	c*=1.0-0.42*g_misc.z*(0.5+0.5*a.y);
	float so=mix(1.0,m.r,frente)*smoothstep(0.12,0.70,ao); float oc=ao*mix(1.0,m.g,frente); if(kind==2.0||kind==6.0) so=smoothstep(0.12,0.7,ao);
	vec3 o=c*(g_sun*max(dot(n,g_sun_dir),0.0)*so+amb(n)*1.15*(0.10+0.90*oc)+extra(wp,n)); if(sp>0.0){ vec3 h=normalize(g_sun_dir+v); o+=g_sun*so*sp*0.22*pow(max(dot(n,h),0.0),20.0); }
	if(kind==4.0){ float pul=0.6+0.4*sin(TIME*1.7+wp.x*0.1+wp.z*0.13); o=mix(vec3(0.10,0.025,0.018),vec3(3.2,0.42,0.16)*pul,smoothstep(0.2,0.8,g_misc.z)); }
	vec4 f=fogv(wp,CAMERA_POSITION_WORLD); if(kind==4.0) f.a*=0.35; ALBEDO=tone(mix(o,f.rgb,f.a*0.90)); }
