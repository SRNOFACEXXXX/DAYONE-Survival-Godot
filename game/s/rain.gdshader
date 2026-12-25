shader_type spatial; render_mode unshaded,fog_disabled,cull_disabled,depth_draw_never,blend_mix;
#include "res://s/dl.gdshaderinc"
uniform float k=1.0; varying float a;
void vertex(){ vec3 o=MODEL_MATRIX[3].xyz; vec3 b=vec3(18.0,13.0,18.0); vec3 c=CAMERA_POSITION_WORLD; vec3 p=mod(o*b*vec3(1.0,1.0,1.0)-vec3(TIME*1.8,TIME*(15.0+o.x*5.0),TIME*0.6)-c,b)-b*0.5+c; vec3 d=normalize(c-p); vec3 r=normalize(cross(vec3(0.0,1.0,0.0),d)); vec3 q=p+r*VERTEX.x+vec3(0.12,1.0,0.04)*VERTEX.y; a=(o.z<k?1.0:0.0)*smoothstep(0.6,1.8,distance(c,p)); POSITION=PROJECTION_MATRIX*(VIEW_MATRIX*vec4(q,1.0)); }
void fragment(){ ALBEDO=tone(g_fog.rgb*1.6+extra(CAMERA_POSITION_WORLD,vec3(0.0,1.0,0.0))*0.2); ALPHA=a*0.34*(1.0-abs(UV.y*2.0-1.0)); }
