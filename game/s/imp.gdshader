shader_type spatial; render_mode unshaded,fog_disabled,cull_disabled;
#include "res://s/dl.gdshaderinc"
// árvore de longe: 8 vistas do mesmo modelo, com normal e oclusão por ponto (tools/bl_imp2.py). A luz é calculada aqui igual à da árvore de perto e os galhos balançam.
uniform sampler2D ta:source_color,filter_linear_mipmap; uniform sampler2D tn:filter_linear_mipmap; uniform float near=60.0; uniform float w=9.0; uniform vec3 tone_c=vec3(1.0);
varying vec2 q; varying vec4 au; varying vec4 fg; varying float fd; varying flat vec3 vk; varying flat vec4 gi; varying vec3 vd;
void vertex(){ vec3 o=MODEL_MATRIX[3].xyz; vec3 d=CAMERA_POSITION_WORLD-o; float l=length(d); fd=(near+hash(o.xz)*5.0-l)/1.5; if(fd>=1.0) POSITION=vec4(0.0,0.0,-2.0,1.0); else{ float s=length(MODEL_MATRIX[0].xyz); d.y=0.0; d=normalize(d); vec3 rt=vec3(d.z,0.0,-d.x); float ya=atan(-MODEL_MATRIX[0].z,MODEL_MATRIX[0].x);
	float an=mod((atan(d.x,d.z)-ya)/0.785398,8.0); float k=floor(an); vk=vec3(k,mod(k+1.0,8.0),smoothstep(0.36,0.64,an-k)); q=vec2(VERTEX.x+0.5,VERTEX.y);
	float hy=VERTEX.y*VERTEX.y; float t=TIME*1.3+o.x*0.21+o.z*0.17; vec3 p=o+(rt*VERTEX.x+vec3(0.0,VERTEX.y,0.0))*w*s; p.xz+=vec2(sin(t),cos(t*0.83))*0.10*hy*g_misc.w;
	gi=vec4(cos(ya),sin(ya),hash(o.zx),o.x*0.37+o.z*0.23); vd=p-CAMERA_POSITION_WORLD; float tnt=INSTANCE_CUSTOM.r;
	au=vec4(mix(vec3(1.30,0.86,0.34),vec3(1.10,0.55,0.26),clamp(tnt*2.0-1.0,0.0,1.0)*0.6)*1.02,clamp(tnt*1.25,0.0,1.0)); fg=fogv(p,CAMERA_POSITION_WORLD); POSITION=PROJECTION_MATRIX*(VIEW_MATRIX*vec4(p,1.0)); } }
void fragment(){ float g=ign(FRAGCOORD.xy); if(fd>0.0&&g<fd) discard; float k=fract(g*7.31+0.5)<vk.z?vk.y:vk.x;
	float x=q.x-0.5; float br=abs(x)*g_misc.w; vec2 u=q; float f=TIME*2.3+gi.w+floor(q.y*26.0)*1.9+sign(x)*1.3; // cada andar de galhos no seu tempo
	u.y+=(sin(f)*0.6+sin(f*1.9)*0.4)*br*0.030; u.x+=sin(f*0.7)*br*0.018; u=clamp(u,0.004,0.996);
	vec2 cel=vec2(mod(k,4.0),floor(k*0.25)); vec2 uv=(vec2(u.x,1.0-u.y)+cel)/vec2(4.0,2.0); vec2 gx=dFdx(q)*vec2(0.25,-0.5); vec2 gy=dFdy(q)*vec2(0.25,-0.5);
	vec4 a=textureGrad(ta,uv,gx,gy); float mip=clamp(log2(max(length(gx)*2048.0,0.01)),0.0,5.0); if(a.a*(1.0+mip*0.26)<0.40+0.08*g) discard;
	vec4 m=textureGrad(tn,uv,gx,gy); vec3 n0=normalize(m.xyz*2.0-1.0+vec3(0.0,0.001,0.0)); vec3 n=vec3(gi.x*n0.x+gi.y*n0.z,n0.y,-gi.y*n0.x+gi.x*n0.z); float ao=m.a*m.a;
	vec3 v=normalize(vd); float nl=clamp(dot(n,g_sun_dir)*0.72+0.28,0.0,1.0); float tr=pow(max(dot(v,g_sun_dir),0.0),3.0)*0.65+0.13;
	vec3 li=g_sun*0.85*(nl*ao+tr*ao*vec3(0.9,1.0,0.35))+amb(n)*(0.46+0.70*ao); li*=tone_c*(0.88+0.24*gi.z);
	vec3 c=mix(a.rgb,au.rgb*dot(a.rgb,vec3(0.3,0.6,0.1)),au.a*smoothstep(0.18,0.3,q.y)); ALBEDO=tone(mix(c*li,fg.rgb,fg.a)); }
