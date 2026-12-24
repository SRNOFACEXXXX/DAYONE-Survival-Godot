shader_type spatial; render_mode unshaded,fog_disabled,cull_disabled;
#include "res://s/dl.gdshaderinc"
uniform sampler2D tp:source_color,filter_linear_mipmap; uniform sampler2D nz:filter_linear_mipmap,repeat_enable;
varying vec3 wp; varying vec3 wn;
void vertex(){ wp=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz; wn=normalize(transpose(inverse(mat3(MODEL_MATRIX)))*NORMAL); }
void fragment(){ vec3 n=normalize(wn); vec4 a=texture(nz,wp.xz*0.05+wp.y*0.031); vec3 c=texture(tp,UV).rgb*(0.55+0.45*a.r); c=mix(c,vec3(0.075,0.088,0.035)*(0.5+a.g),smoothstep(0.35,0.8,n.y+a.b*0.7-0.35)*0.62); vec3 V=CAMERA_POSITION_WORLD-wp; float l=length(V);
	vec3 o=c*(g_sun*max(dot(n,g_sun_dir),0.0)*0.85+amb(n)*0.9+extra(wp,n)); float s=halo_sol(dot(-V/l,g_sun_dir)); vec3 fc=mix(mix(g_fog.rgb,g_sky,0.30)*0.94,g_fog_sun,s); float H=max(wp.y,0.0); float k=1.0-exp(-l*g_fog.w*(0.115+0.10*exp(-H*0.005))); k=max(k,(1.0-exp(-pow(max(l-4.0,0.0)*g_fog.w,1.5)))*exp(-H*0.0085)*0.95); ALBEDO=tone(mix(o,fc,k)); }
