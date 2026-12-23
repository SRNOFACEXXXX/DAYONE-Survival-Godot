shader_type spatial; render_mode unshaded,fog_disabled,cull_disabled,depth_draw_never,blend_mix; // fio: fita virada para a câmera, nunca mais fina que um pixel (o que falta vira transparência)
#include "res://s/dl.gdshaderinc"
varying vec4 fg; varying float cob; varying float lado;
void vertex(){ vec3 e=CAMERA_POSITION_WORLD-VERTEX; float d=length(e); float px=2.0*d/(abs(PROJECTION_MATRIX[1][1])*VIEWPORT_SIZE.y); float r=max(0.013,px*0.65); cob=min(0.013/(px*0.5),1.0); cob=mix(cob,1.0,0.25); lado=UV.x; fg=fogv(VERTEX,CAMERA_POSITION_WORLD); VERTEX+=normalize(cross(e,NORMAL))*r*UV.x; }
void fragment(){ ALBEDO=tone(mix(vec3(0.012)+g_sky*0.02,fg.rgb,fg.a)); ALPHA=cob*(1.0-smoothstep(0.55,1.0,abs(lado))*step(cob,0.99)); }
