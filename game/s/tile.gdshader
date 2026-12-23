shader_type spatial; render_mode unshaded,fog_disabled;
#include "res://s/dl.gdshaderinc"
uniform sampler2D ta:source_color,filter_linear_mipmap_anisotropic; uniform sampler2D tn:filter_linear_mipmap; uniform sampler2D lm:filter_linear,repeat_disable; uniform sampler2D nz:filter_linear_mipmap;
uniform float paint=0.0; uniform float reboco=0.0; uniform float glass=0.0; varying vec3 wp; varying vec4 fg; varying vec3 wn; varying vec3 wt; varying vec3 wb;
void vertex(){ wp=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz; wn=NORMAL; wt=TANGENT; wb=BINORMAL; fg=fogv(wp,CAMERA_POSITION_WORLD); }
void fragment(){
	vec3 L=lmdec(texture(lm,UV2).rgb); L.g=max(pow(L.g,0.6),0.42); vec3 v=normalize(CAMERA_POSITION_WORLD-wp); vec3 ng=normalize(wn); vec3 c;
	if(glass>0.5){ vec3 n=normalize(ng+0.03*(texture(nz,UV*0.35).rgb-0.5)); vec3 r=reflect(-v,n); float fr=0.10+0.9*pow(1.0-max(dot(n,v),0.0),4.0); vec3 e=mix(g_gnd*0.5,mix(g_sky,g_fog.rgb*1.2,clamp(1.0-r.y*1.6,0.0,1.0)),smoothstep(-0.12,0.1,r.y)); float d=texture(nz,UV*0.6).g; c=mix(vec3(0.012,0.016,0.018)*COLOR.r,e*max(L.g,0.25),fr)+vec3(0.10,0.095,0.08)*smoothstep(0.45,0.8,d)*(L.g*g_sky+L.r*g_sun*0.4)+g_sun*L.r*pow(max(dot(r,g_sun_dir),0.0),300.0)*3.0+extra(wp,n)*0.03; }
	else{
		vec4 a=texture(ta,UV); vec4 t=texture(tn,UV); vec3 m; m.xy=vec2(t.a,t.g)*2.0-1.0; m.z=sqrt(max(1.0-dot(m.xy,m.xy),0.05)); vec3 n=normalize(wt*m.x+wb*m.y+ng*m.z);
		vec4 z=texture(nz,wp.xy*vec2(0.11)+wp.z*0.083); vec3 tc=COLOR.rgb; tc=mix(tc,vec3(dot(tc,vec3(0.3,0.55,0.15)))*vec3(1.03,1.0,0.94),0.55*reboco)*(1.0-0.12*reboco); vec3 alb=a.rgb*mix(vec3(1.0),tc,mix(1.0,a.a,paint)); 
		float g=clamp(COLOR.a*(0.55+z.r*1.1)+smoothstep(0.52,0.8,z.g)*0.28,0.0,1.0); if(reboco>0.5){ float e=texture(nz,vec2((wp.x+wp.z)*0.31,wp.y*0.022)).r; g=clamp(g+smoothstep(0.46,0.72,e)*0.42+smoothstep(0.5,0.62,texture(nz,vec2(wp.x+wp.z,wp.y)*0.045+0.3).g)*0.25,0.0,0.85); } alb=mix(alb,alb*vec3(0.30,0.265,0.20)+vec3(0.012,0.011,0.006),g*0.9); alb*=0.82+0.36*z.r;
		float ro=mix(t.r,t.r*0.55,g_misc.y); c=lit(alb,n,ng,v,ro,t.b*(1.0-paint)*0.7,L,wp); }
	ALBEDO=tone(mix(c,fg.rgb,fg.a)); }
