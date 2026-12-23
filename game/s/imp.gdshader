shader_type spatial; render_mode unshaded,fog_disabled,cull_disabled;
#include "res://s/dl.gdshaderinc"
uniform sampler2D ta:source_color,filter_linear_mipmap; uniform float near=60.0; uniform float w=9.0; uniform vec3 tone_c=vec3(1.0);
varying vec2 uv1; varying vec4 au; varying vec3 li; varying vec4 fg; varying float ly; varying float fd;
void vertex(){ vec3 o=MODEL_MATRIX[3].xyz; vec3 d=CAMERA_POSITION_WORLD-o; float l=length(d); fd=(near+hash(o.xz)*5.0-l)/1.5; if(fd>=1.0) POSITION=vec4(0.0,0.0,-2.0,1.0); else{ float s=length(MODEL_MATRIX[0].xyz); d.y=0.0; d=normalize(d); vec3 rt=vec3(d.z,0.0,-d.x); float ya=atan(-MODEL_MATRIX[0].z,MODEL_MATRIX[0].x);
	float an=atan(d.x,d.z)-ya; float k=mod(round(an/0.785398),8.0); uv1=(vec2(mod(k,4.0),floor(k/4.0))+vec2(clamp(VERTEX.x+0.5,0.005,0.995),1.0-clamp(VERTEX.y,0.004,0.995)))/vec2(4.0,2.0); float tnt=INSTANCE_CUSTOM.r; vec3 p=o+(rt*VERTEX.x+vec3(0.0,VERTEX.y,0.0))*w*s; ly=VERTEX.y;
	vec3 n=normalize(rt*VERTEX.x*2.2+d*0.55+vec3(0.0,VERTEX.y-0.05,0.0)); float nl=clamp(dot(n,g_sun_dir)*0.72+0.28,0.0,1.0); float tr=pow(max(dot(-normalize(CAMERA_POSITION_WORLD-p),g_sun_dir),0.0),3.0)*0.9+0.14; li=tone_c*(g_sun*0.85*(nl+tr*vec3(0.9,1.0,0.35))+amb(n)*0.95); li*=0.85+0.3*hash(o.zx);
	au=vec4(mix(vec3(1.30,0.86,0.34),vec3(1.10,0.55,0.26),clamp(tnt*2.0-1.0,0.0,1.0)*0.6)*1.02,clamp(tnt*1.25,0.0,1.0)); fg=fogv(p,CAMERA_POSITION_WORLD); POSITION=PROJECTION_MATRIX*(VIEW_MATRIX*vec4(p,1.0)); } }
void fragment(){ if(fd>0.0&&ign(FRAGCOORD.xy)<fd) discard; vec4 a=texture(ta,uv1); vec2 dx=dFdx(uv1)*1024.0; float mip=clamp(log2(max(length(dx),0.01)),0.0,4.0); if(a.a*(1.0+mip*0.30)<0.41+0.08*ign(FRAGCOORD.xy)) discard; vec3 c=mix(a.rgb,au.rgb*dot(a.rgb,vec3(0.3,0.6,0.1)),au.a*smoothstep(0.18,0.3,ly)); ALBEDO=tone(mix(c*li,fg.rgb,fg.a)); }
