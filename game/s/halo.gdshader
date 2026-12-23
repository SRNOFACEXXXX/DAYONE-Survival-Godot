shader_type spatial; render_mode unshaded,fog_disabled,cull_disabled,depth_draw_never,blend_add; // claridade em volta da lâmpada acesa
#include "res://s/dl.gdshaderinc"
varying float f;
void vertex(){ if(g_misc.z<0.04) POSITION=vec4(2.0,2.0,2.0,1.0); else{ vec3 o=MODEL_MATRIX[3].xyz; float k=INSTANCE_CUSTOM.r; vec3 v=CAMERA_POSITION_WORLD-o; float l=length(v); o+=v/l*0.35; f=k*g_misc.z*exp(-l*0.012)*(0.9+0.1*sin(TIME*11.0+o.x)*step(0.86,hash(o.xz))); vec4 q=VIEW_MATRIX*vec4(o,1.0); q.xy+=VERTEX.xy*mix(1.5,2.6,g_misc.y)*(0.6+0.4*k)*(1.0+l*0.008); POSITION=PROJECTION_MATRIX*q; } }
void fragment(){ float r=length(UV-0.5)*2.0; float a=max(1.0-r,0.0); ALBEDO=vec3(1.0,0.62,0.30)*f*(pow(a,3.0)*0.30+pow(a,22.0)*0.9); }
