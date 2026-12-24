// DAYONE light: um passe, luz assada + lanterna/clarão analíticos + névoa + tonemap
global uniform vec3 g_sun_dir; global uniform vec3 g_sun; global uniform vec3 g_sky; global uniform vec3 g_gnd;
global uniform vec4 g_fog; global uniform vec3 g_fog_sun; global uniform vec4 g_misc; // x exposição, y molhado, z noite, w vento
global uniform vec4 g_fl_pos; global uniform vec3 g_fl_dir; global uniform vec4 g_mz; global uniform sampler2D g_lz:filter_linear,repeat_disable;
global uniform vec4 g_ar; // ar: x bruma baixa (1/m), y céu fechado, z altura da bruma, w nível da baixada em volta do jogador
global uniform vec4 g_hol; // facho do holofote mais perto: onde toca o chão e raio
const float WS=1536.0; const float GN=1024.0; // lado do mapa em metros e em quadras de 1,5 m
vec3 lmdec(vec3 c){ vec3 r=c*c*1.3; r.g=r.g*0.72+c.g*0.27; return r; } // sombra respira: a luz do céu não morre dentro da mata
vec3 amb(vec3 n){ return mix(g_gnd,g_sky,n.y*0.5+0.5); }
vec3 extra(vec3 p,vec3 n){ // lanterna e clarão do tiro
	vec3 o=vec3(0.0);
	if(g_fl_pos.w>0.0){ vec3 d=p-g_fl_pos.xyz; float l=length(d); d/=l; float c=dot(d,g_fl_dir); float s=smoothstep(0.80,0.96,c)*0.8+smoothstep(0.955,0.995,c)*1.6; o+=vec3(1.0,0.95,0.84)*g_fl_pos.w*s*max(dot(n,-d)*0.8+0.2,0.0)/(1.0+l*l*0.022); }
	if(g_mz.w>0.0){ vec3 d=g_mz.xyz-p; float l=dot(d,d); o+=vec3(1.0,0.72,0.4)*g_mz.w*max(dot(n,normalize(d))*0.7+0.3,0.0)/(1.0+l*0.35); }
	if(g_misc.z>0.03){ vec4 z=textureLod(g_lz,p.xz/WS+0.5,0.0); if(z.b>0.01){ vec3 d=vec3((z.r-0.5)*40.0,z.a*130.0-10.0-p.y,(z.g-0.5)*40.0); float l2=dot(d,d); o+=vec3(1.0,0.70,0.38)*(g_misc.z*z.b*2.4*max(dot(n,d)*inversesqrt(l2+0.01)*0.88+0.12,0.0)/(1.0+l2*0.075)); } } // postes e cômodos acesos (tools/luz_noite.py)
	if(g_hol.w>0.0){ vec3 d=p-g_hol.xyz; float r=dot(d.xz,d.xz)/(g_hol.w*g_hol.w); o+=vec3(1.0,0.94,0.82)*g_misc.z*0.85*smoothstep(1.15,0.55,r)*(0.35+0.65*max(n.y,0.0)); }
	return o; }
vec3 lit(vec3 alb,vec3 n,vec3 ng,vec3 v,float rough,float metal,vec3 lm,vec3 p){
	float a=max(dot(n,g_sun_dir),0.0); float b=max(dot(ng,g_sun_dir),0.22); float sd=lm.r*clamp(a/b,0.0,1.7);
	vec3 dif=g_sun*(sd+lm.b*vec3(0.95,0.8,0.62)*0.9)+amb(n)*lm.g+extra(p,n);
	float nv=1.0-max(dot(n,v),0.0); float fr=nv*nv; fr*=fr*nv; vec3 f0=mix(vec3(0.04),alb,metal); float gl=(1.0-rough)*(1.0-rough*0.4); float ry=2.0*dot(n,v)*n.y-v.y;
	vec3 env=mix(g_gnd,mix(g_sky,g_fog.rgb,clamp(1.0-ry*2.0,0.0,1.0)),smoothstep(-0.2,0.2,ry))*lm.g; vec3 o=alb*(1.0-metal)*dif+env*((f0+fr*0.5)*gl+f0*metal*0.8);
	if(rough<0.75&&lm.r>0.01){ vec3 h=normalize(g_sun_dir+v); float r2=rough*rough+0.02; float e=2.0/(r2*r2)-1.0; o+=f0*min((e+8.0)*0.04*pow(max(dot(n,h),0.0),min(e,900.0)),40.0)*g_sun*lm.r; }
	return o; }
float halo_sol(float sd){ float k=max(sd*0.5+0.5,0.0); k*=k; k*=k; k*=k; return k*(0.42+0.58*k)*(1.0-0.75*g_ar.y); } // claridade do sol na névoa: fecha perto dele e some com céu fechado
vec4 fogv(vec3 p,vec3 cam){ // distância + bruma que assenta na baixada, em manchas largas que andam devagar
	vec3 d=p-cam; float l=length(d); d/=max(l,0.001); float t=exp(-pow(max(l-4.0,0.0)*g_fog.w,1.5)*exp(-max(p.y+cam.y,0.0)*0.011));
	float m=g_ar.x*(exp(-max(cam.y-g_ar.w,0.0)/g_ar.z)+exp(-max(p.y-g_ar.w,0.0)/g_ar.z))*0.5*(0.58+0.42*sin(p.x*0.031+1.7*sin(p.z*0.017)+TIME*0.021)*sin(p.z*0.027-TIME*0.013)); t*=0.22+0.78*exp(-max(l-7.0,0.0)*m);
	return vec4(mix(g_fog.rgb,g_fog_sun,halo_sol(dot(d,g_sun_dir))),1.0-t); }
vec3 fogit(vec3 c,vec3 p,vec3 cam){ vec4 f=fogv(p,cam); return mix(c,f.rgb,f.a); }
vec3 tone(vec3 x){ x*=g_misc.x; vec3 c=clamp((x*(2.51*x+0.23))/(x*(2.43*x+0.70)+0.14),0.0,1.0); float l=dot(c,vec3(0.25,0.65,0.1)); c=mix(vec3(l),c,0.74-0.30*g_misc.z); return c*mix(vec3(0.965,1.0,1.03),vec3(1.02,1.0,0.96),l); }
float ign(vec2 p){ return fract(52.9829189*fract(dot(p,vec2(0.06711056,0.00583715)))); }
float hash(vec2 p){ vec3 q=fract(vec3(p.xyx)*0.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
