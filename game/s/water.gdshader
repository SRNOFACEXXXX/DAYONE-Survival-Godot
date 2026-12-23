shader_type spatial; render_mode unshaded,fog_disabled;
#include "res://s/dl.gdshaderinc"
uniform sampler2D nz:filter_linear_mipmap; uniform sampler2D hm:filter_linear,repeat_disable; varying vec3 wp;
void vertex(){ wp=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz; }
void fragment(){ vec2 q=wp.xz; float t=TIME; vec2 a=texture(nz,q*0.045+vec2(t*0.012,t*0.017)).ba-0.5; vec2 b=texture(nz,q*0.13-vec2(t*0.021,-t*0.013)).ba-0.5; vec2 e=texture(nz,q*0.009+vec2(t*0.003,0.0)).ba-0.5; float l=length(CAMERA_POSITION_WORLD-wp); vec3 n=normalize(vec3((a+b*0.7+e*0.6)*mix(0.75,0.25,clamp(l/260.0,0.0,1.0)),1.0).xzy); vec3 v=normalize(CAMERA_POSITION_WORLD-wp);
	vec2 u=q/WS+0.5; float dp=(u.x>0.0&&u.x<1.0&&u.y<1.0)?-texture(hm,u).r:9.0; float sh=exp(-max(dp,0.0)*0.75); vec3 dc=mix(vec3(0.012,0.040,0.046),vec3(0.16,0.21,0.16),sh); float f=0.02+0.98*pow(1.0-max(dot(n,v),0.0),5.0); vec3 r=reflect(-v,n); r.y=abs(r.y); vec3 sk=mix(g_sky*1.05,g_fog.rgb*1.1,clamp(1.0-r.y*1.8,0.0,1.0)); vec3 c=mix(dc*(g_sky+g_sun*0.35),sk,f)+g_sun*pow(max(dot(r,g_sun_dir),0.0),160.0)*2.2+extra(wp,n)*0.06;
	float w=sin(dp*5.5+t*0.9+texture(nz,q*0.02).r*7.0)*0.5+0.5; float fo=smoothstep(0.75,0.98,w)*smoothstep(1.1,0.1,dp)+smoothstep(0.14,0.0,dp); fo*=smoothstep(0.35,0.62,texture(nz,q*0.22+t*0.02).g+0.18*fo); c=mix(c,vec3(0.72,0.75,0.74)*(g_sky*0.6+g_sun*0.32),clamp(fo,0.0,0.9)); ALBEDO=tone(fogit(c,wp,CAMERA_POSITION_WORLD)); }
