shader_type spatial; render_mode unshaded,fog_disabled,cull_disabled,depth_draw_never,blend_mix;
// fio de baba: quase transparente no meio, claro na borda e com brilho
#include "res://s/dl.gdshaderinc"
varying vec3 wp; varying vec4 c0;
void vertex(){ wp=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz; c0=COLOR; }
void fragment(){ float x=UV.x*2.0-1.0; vec3 v=normalize(CAMERA_POSITION_WORLD-wp); vec3 r=normalize(cross(v,vec3(0.0,1.0,0.0))+vec3(1e-4)); vec3 n=normalize(r*x+v*sqrt(max(1.0-x*x,0.02))); vec3 L=amb(n)*0.8+extra(wp,n)*0.9+g_sun*0.08; float b=pow(abs(x),2.2); float br=smoothstep(0.35,0.0,abs(x+0.35)); ALBEDO=tone(c0.rgb*L*(0.45+0.8*b)+L*br*0.9); ALPHA=c0.a*clamp(0.30+0.45*b+0.5*br,0.0,1.0)*smoothstep(1.0,0.75,abs(x)); }
