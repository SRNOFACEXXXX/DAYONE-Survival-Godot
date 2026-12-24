shader_type spatial; render_mode unshaded,fog_disabled,blend_add,depth_draw_never,cull_disabled;
#include "res://s/dl.gdshaderinc"
varying vec3 wp; uniform float forca=1.0; uniform sampler2D nz:filter_linear_mipmap,repeat_enable;
void vertex(){ wp=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz; }
void fragment(){ vec3 v=normalize(CAMERA_POSITION_WORLD-wp); float b=pow(abs(dot(normalize((INV_VIEW_MATRIX*vec4(NORMAL,0.0)).xyz),v)),2.2); float a=pow(1.0-UV.y,1.6)*b; a*=0.6+0.8*texture(nz,wp.xz*0.004+wp.y*0.003+TIME*0.004).r; a*=smoothstep(4.0,60.0,length(CAMERA_POSITION_WORLD-wp)); ALBEDO=vec3(1.0,0.94,0.82)*a*forca*0.34*smoothstep(0.1,0.7,g_misc.z); }
