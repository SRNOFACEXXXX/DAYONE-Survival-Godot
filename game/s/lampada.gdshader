shader_type spatial; render_mode unshaded,fog_disabled,blend_add,depth_draw_never;
#include "res://s/dl.gdshaderinc"
varying float ph;
void vertex(){ vec3 o=MODEL_MATRIX[3].xyz; ph=o.x*0.13; float l=length(o-CAMERA_POSITION_WORLD); float e=1.0+l*0.004; MODELVIEW_MATRIX=VIEW_MATRIX*mat4(vec4(e,0,0,0),vec4(0,e,0,0),vec4(0,0,1,0),MODEL_MATRIX[3]); VERTEX.z+=1.5; }
void fragment(){ float d=length(UV-0.5)*2.0; float a=max(1.0-d,0.0); ALBEDO=vec3(1.0,0.26,0.08)*(a*a*a*0.55+smoothstep(0.16,0.05,d)*1.2)*(0.55+0.45*sin(TIME*1.7+ph))*smoothstep(0.15,0.7,g_misc.z); }
