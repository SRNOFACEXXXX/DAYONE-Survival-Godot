shader_type spatial; render_mode unshaded,fog_disabled,cull_disabled,depth_draw_never; // céu: foto real clareada pela bruma; céu fechado montado com as nuvens da mesma foto; estrelas e lua à noite
#include "res://s/dl.gdshaderinc"
global uniform vec3 g_ceu; uniform sampler2D ta:source_color,filter_linear,repeat_enable; uniform float rot=0.0; uniform float vmax=0.537; varying vec3 f; varying float h; varying vec2 u; varying vec3 dn;
void vertex(){ vec3 n=normalize(VERTEX); dn=n; u=vec2(UV.x+rot+TIME*0.00012,clamp(UV.y/vmax,0.0,0.99)); float sd=dot(n,g_sun_dir); f=tone(mix(g_fog.rgb,g_fog_sun,halo_sol(sd))); h=clamp(exp(-max(n.y,0.0)*mix(7.5,6.0,g_ar.y))*1.02,0.0,1.0); }
float nuv(float x,float v){ return sqrt(dot(textureLod(ta,vec2(x,v),0.0).rgb,vec3(0.3,0.6,0.1))); }
void fragment(){
	vec3 n=normalize(dn); float sd=max(dot(n,g_sun_dir),0.0); vec3 c=vec3(0.0); float noite=smoothstep(0.35,0.9,g_misc.z); float lu=0.0;
	if(g_ar.y<0.98){ c=textureLod(ta,u,0.0).rgb; lu=dot(c,vec3(0.3,0.6,0.1)); c=mix(c*c*0.9+c*0.42,c,0.45); c=mix(vec3(dot(c,vec3(0.3,0.6,0.1)))*vec3(0.95,1.0,1.05),c,0.62); c=mix(c,vec3(0.50,0.56,0.63),0.32);
		float mx=max(c.r,max(c.g,c.b)); if(mx>0.42) c*=(0.42+(mx-0.42)/(1.0+(mx-0.42)*1.5))/mx; // nuvem perto do sol guarda o desenho
		c*=mix(vec3(1.14),vec3(0.042,0.048,0.060),g_misc.z); float p2=sd*sd; p2*=p2; p2*=p2; p2*=p2; p2*=p2; float p3=p2*p2; p3*=p3; p3*=p3; c+=g_fog_sun*(p2*0.10+p3*0.22)*(1.0-noite);
		if(noite>0.01){ vec3 q=n*80.0; vec3 k=floor(q); float r=fract(sin(dot(k,vec3(12.99,78.23,37.72)))*43758.55); float limpo=smoothstep(0.34,0.13,lu)*noite; c+=vec3(0.80,0.88,1.0)*step(0.965,r)*(1.0-smoothstep(0.12,0.50,length(q-k-0.5)))*(0.40+2.6*pow(fract(r*1571.0),3.0))*(0.8+0.2*sin(TIME*2.3+r*9000.0))*limpo; // estrelas atrás das nuvens
			float ml=length(n-g_sun_dir); vec3 lua=vec3(0.78,0.82,0.86)*(1.0-0.30*smoothstep(-0.004,0.006,sin(n.x*410.0)*0.005+sin(n.y*530.0+n.z*300.0)*0.005)); c=mix(c,lua,smoothstep(0.0185,0.0172,ml)*0.95*smoothstep(0.55,0.9,g_misc.z)); c+=g_sun*(0.07*exp(-ml*7.0)+0.20*exp(-ml*34.0)); } }
	if(g_ar.y>0.02){ float v=u.y; float a=nuv(0.68+0.20*abs(fract(u.x*3.0)*2.0-1.0),v*0.80+0.06); float b=nuv(0.66+0.22*abs(fract(u.x*2.0+0.37)*2.0-1.0),v*0.55+0.24); float k=smoothstep(0.48,0.90,a*0.55+b*0.45);
		vec3 o=tone(g_fog.rgb*mix(0.52,1.10,k))*mix(vec3(0.93,0.98,1.05),vec3(1.0),k); o+=f*0.16*sd*sd*sd*k; c=mix(c,o,smoothstep(0.02,0.95,g_ar.y)); }
	ALBEDO=mix(c*g_ceu,f,h); }
