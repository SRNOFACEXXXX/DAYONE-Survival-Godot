shader_type spatial; render_mode unshaded,fog_disabled,cull_disabled;
#include "res://s/dl.gdshaderinc"
uniform sampler2D ta:source_color,filter_linear_mipmap; uniform sampler2D lt:filter_linear,repeat_disable; uniform float far=60.0; uniform float bark=0.0; uniform vec3 tone_c=vec3(1.0); uniform float bush=0.0; uniform float asize=1024.0; uniform float fino=0.0;
varying vec3 li; varying vec4 fg; varying vec4 au; varying float fd;
void vertex(){ vec3 o=MODEL_MATRIX[3].xyz; float d=distance(o,CAMERA_POSITION_WORLD); fd=(far+hash(o.xz)*5.0-d)/1.5; if(fd<0.0) POSITION=vec4(0.0,0.0,-2.0,1.0); else{
	vec3 p=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz; vec3 n=normalize(mat3(MODEL_MATRIX)*NORMAL); float tnt=INSTANCE_CUSTOM.r; float ao=COLOR.r;
	float w=COLOR.g*g_misc.w; float t=TIME*1.3+o.x*0.21+o.z*0.17; p.xz+=(vec2(sin(t),cos(t*0.83))*0.10+vec2(sin(TIME*3.7+COLOR.b*19.0+p.y),cos(TIME*3.1+COLOR.b*23.0))*0.045)*w; p.y+=sin(TIME*2.9+COLOR.b*31.0)*0.03*w;
	vec3 l=lmdec(textureLod(lt,o.xz/WS+0.5,0.0).rgb); vec3 vl=mix(vec3(0.85,1.0,0.1),vec3(clamp(l.r/0.45,0.0,1.0),max(l.g,0.45),0.12),bush); vec3 v=normalize(CAMERA_POSITION_WORLD-p);
	if(bark<0.5){ ao*=ao; float nl=clamp(dot(n,g_sun_dir)*0.72+0.28,0.0,1.0); float tr=pow(max(dot(-v,g_sun_dir),0.0),3.0)*0.65+0.13; li=g_sun*vl.r*(nl*ao+tr*ao*vec3(0.9,1.0,0.35))+amb(n)*vl.g*(0.46+0.70*ao)+extra(p,n); li*=0.82+0.36*COLOR.b; }
	else li=g_sun*vl.r*max(dot(n,g_sun_dir),0.0)*0.7+(amb(n)*vl.g*(0.35+0.65*ao)*1.05+g_gnd*0.12)+extra(p,n);
	au=vec4(mix(vec3(1.30,0.86,0.34),vec3(1.10,0.55,0.26),clamp(tnt*2.0-1.0,0.0,1.0)*0.6)*1.02,clamp(tnt*1.25,0.0,1.0)*(1.0-bark)); fg=fogv(p,CAMERA_POSITION_WORLD); li*=tone_c; POSITION=PROJECTION_MATRIX*(VIEW_MATRIX*vec4(p,1.0)); } }
void fragment(){
	if(fd<1.0&&ign(FRAGCOORD.xy)>=fd) discard; vec4 a=texture(ta,UV,-0.9*fino); if(bark<0.5){ vec2 dx=dFdx(UV)*asize; float mip=clamp(0.5*log2(max(dot(dx,dx),0.001)),0.0,4.0); if(a.a*(1.0+mip*mix(0.13,-0.05,fino))<0.45+0.06*ign(FRAGCOORD.xy)) discard; }
	vec3 c=mix(a.rgb,au.rgb*dot(a.rgb,vec3(0.3,0.6,0.1)),au.a); ALBEDO=tone(mix(c*li,fg.rgb,fg.a)); }
