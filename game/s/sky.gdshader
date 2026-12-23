shader_type spatial; render_mode unshaded,fog_disabled,cull_disabled,depth_draw_never;
#include "res://s/dl.gdshaderinc"
global uniform vec3 g_ceu; uniform sampler2D ta:source_color,filter_linear,repeat_enable; uniform float rot=0.0; uniform float vmax=0.537; varying vec3 f; varying float h; varying vec2 u; varying vec3 sg;
void vertex(){ vec3 n=normalize(VERTEX); u=vec2(UV.x+rot+TIME*0.00012,clamp(UV.y/vmax,0.0,0.99)); float sd=dot(n,g_sun_dir); f=tone(mix(g_fog.rgb,g_fog_sun,pow(max(sd*0.5+0.5,0.0),7.0))); h=clamp(exp(-max(n.y,0.0)*mix(8.0,3.0,g_misc.y))*1.02,0.0,1.0); sg=g_fog_sun*pow(max(sd,0.0),60.0)*0.14*(1.0-g_misc.z); }
void fragment(){ vec3 c=textureLod(ta,u,0.0).rgb; float lu=dot(c,vec3(0.3,0.6,0.1)); c=mix(c*c*1.55+c*0.28,c,0.35); c=mix(c,vec3(lu*0.75+0.27)*vec3(0.95,1.0,1.06),0.45*(1.0-g_misc.y)*(1.0-g_misc.z)); c*=mix(1.0,0.05,g_misc.z); c=mix(c,vec3(lu)*g_fog.rgb*1.5,g_misc.y*0.8)+sg; ALBEDO=mix(c*g_ceu,f,h); }
