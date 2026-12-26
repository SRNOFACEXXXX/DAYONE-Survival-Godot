shader_type spatial; render_mode unshaded,fog_disabled,blend_mix,depth_draw_never,shadows_disabled,cull_disabled;
stencil_mode read,write,compare_not_equal,1;
// sombra do corpo deitada no chão na direção do sol; onde o chão já está na sombra ela some
#include "res://s/dl.gdshaderinc"
uniform sampler2D lt:filter_linear,repeat_disable; uniform vec3 p0; uniform vec3 pn=vec3(0.0,1.0,0.0); uniform float k=1.0;
varying float al;
void vertex(){ vec3 w=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz; float c=max(dot(g_sun_dir,pn),0.12); float h=max(dot(w-p0,pn),0.0); vec3 q=w-g_sun_dir*(h/c); q+=pn*(0.016-dot(q-p0,pn)); vec3 l=lmdec(textureLod(lt,q.xz/WS+0.5,0.0).rgb); al=k*clamp(l.r/0.46,0.0,1.0)*smoothstep(0.14,0.30,g_sun_dir.y)*smoothstep(0.05,0.5,max(g_sun.r,g_sun.g))*(1.0-0.45*smoothstep(0.2,1.9,h)); vec4 v=VIEW_MATRIX*vec4(q,1.0); vec4 c1=PROJECTION_MATRIX*v; vec4 c2=PROJECTION_MATRIX*vec4(v.xyz*(1.0-min(0.05/max(-v.z,0.3),0.06)),1.0); POSITION=vec4(c1.xy,c2.z/c2.w*c1.w,c1.w); /* 5 cm de folga na profundidade: a rua tem caimento e cortava a sombra em linha reta */ }
void fragment(){ ALBEDO=vec3(0.010,0.014,0.022); ALPHA=0.66*al; }
