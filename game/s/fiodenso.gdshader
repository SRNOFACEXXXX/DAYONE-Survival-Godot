shader_type spatial; render_mode unshaded,fog_disabled,cull_disabled,blend_mix,depth_draw_always;
stencil_mode write,compare_always,1;
// cabelo: cada fio tem um ponto de largura na tela, então a mesma luz da pele (lit) é contada na ponta de cada pedaço do fio e o ponto só recebe a cor pronta
#include "res://s/dl.gdshaderinc"
uniform sampler2D ta; uniform sampler2D tn; uniform sampler2D nz; uniform sampler2D lt; uniform sampler2D lm; uniform float vc=1.0; uniform float corta=0.0; uniform vec3 vlu=vec3(1.0,0.8,0.1);
varying vec3 cor;
void vertex(){ vec3 wp=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz; vec3 v=normalize(CAMERA_POSITION_WORLD-wp); vec3 n=normalize(mat3(MODEL_MATRIX)*NORMAL); if(dot(n,v)<0.0) n=-n; vec3 a=pow(COLOR.rgb,vec3(0.75)); float nl=dot(n,g_sun_dir);
	vec3 L=vec3(vlu.r*smoothstep(-0.05,0.9,nl),vlu.g*(0.72+0.28*n.y),vlu.b); vec3 c=lit(a,n,n,v,0.5,0.0,L,wp); float mx=max(max(c.r,c.g),c.b)*g_misc.x; if(mx>0.24) c*=(0.24+(mx-0.24)/(1.0+(mx-0.24)*2.6))/mx;
	vec4 fg=fogv(wp,CAMERA_POSITION_WORLD); cor=tone(mix(c,fg.rgb,fg.a)); }
void fragment(){ ALBEDO=cor; ALPHA=1.0; }
