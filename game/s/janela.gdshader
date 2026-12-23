shader_type spatial; render_mode unshaded,fog_disabled; // janela acesa vista de fora: vidro sujo, cortina e caixilho com luz quente atrás; de dia o vidro some
#include "res://s/dl.gdshaderinc"
uniform sampler2D nz:filter_linear_mipmap; varying vec3 wp; varying vec4 fg; varying flat float k;
void vertex(){ if(g_misc.z<0.04) POSITION=vec4(2.0,2.0,2.0,1.0); else{ wp=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz; k=hash(MODEL_MATRIX[3].xz); fg=fogv(wp,CAMERA_POSITION_WORLD); POSITION=PROJECTION_MATRIX*(VIEW_MATRIX*vec4(wp,1.0)); } }
void fragment(){ vec2 u=UV; float cx=min(smoothstep(0.018,0.03,abs(u.x-0.5)),smoothstep(0.012,0.024,abs(u.y-0.42))); cx*=smoothstep(0.02,0.05,min(min(u.x,1.0-u.x),min(u.y,1.0-u.y))); if(cx<0.5) discard;
	float d=texture(nz,u*vec2(0.35,0.5)+k*7.0).g; float co=step(abs(u.x-0.5)*2.0,1.0-0.55*fract(k*5.3)); float pr=0.72+0.28*sin(u.x*60.0+d*6.0); float l=mix(0.34*pr,1.0-0.55*abs(u.y-0.3),co)*mix(0.45,1.0,smoothstep(0.3,0.65,d));
	vec3 c=mix(vec3(1.0,0.60,0.26),vec3(1.0,0.76,0.48),fract(k*3.7))*l*g_misc.z*mix(0.5,0.95,fract(k*9.1)); ALBEDO=tone(mix(c,fg.rgb,fg.a)); }
