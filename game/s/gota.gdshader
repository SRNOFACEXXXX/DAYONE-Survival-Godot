shader_type spatial; render_mode unshaded,fog_disabled,cull_disabled,depth_draw_never,blend_mix;
// gotas em voo (sangue e baba): riscos lisos, iluminados como o resto
#include "res://s/dl.gdshaderinc"
varying vec3 wp; varying vec3 lz; varying vec4 cr;
void vertex(){ wp=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz; vec3 v=normalize(CAMERA_POSITION_WORLD-wp); lz=amb(v)+extra(wp,v)+g_sun*0.35; cr=COLOR; }
void fragment(){ vec2 p=UV*2.0-1.0; float d=dot(p,p); if(d>1.0) discard; float b=smoothstep(0.30,0.0,length(p-vec2(-0.25,-0.35))); ALBEDO=tone(cr.rgb*lz*(0.6+0.6*d)+lz*b*0.28); ALPHA=cr.a*smoothstep(1.0,0.72,d); }
