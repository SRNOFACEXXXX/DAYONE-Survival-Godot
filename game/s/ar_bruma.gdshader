shader_type spatial; render_mode unshaded,fog_disabled,cull_disabled,depth_draw_never,blend_mix; // bruma rasteira: cartão largo cuja base acompanha o terreno; só nas baixadas, na mata e na beira d'água
#include "res://s/ar.gdshaderinc"
uniform sampler2D nz:filter_linear_mipmap,repeat_enable; uniform float forca=0.0; const float CX=110.0; varying vec4 c; varying vec3 u2;
void vertex(){
	vec3 o=MODEL_MATRIX[3].xyz; vec4 s=INSTANCE_CUSTOM; vec2 cam=CAMERA_POSITION_WORLD.xz; vec2 b=mod(o.xz*CX+vd.xy*0.12-cam,vec2(CX))-CX*0.5+cam; vec2 r=b-cam; float d=length(r); float m=textureLod(de,b/WS+0.5,0.0).a; float a=forca*smoothstep(s.w*0.8,s.w*0.8+0.22,m)*smoothstep(8.0,20.0,d)*(1.0-smoothstep(40.0,55.0,d))*smoothstep(0.0,0.3,chao(b)+0.5);
	if(a<0.01) POSITION=vec4(2.0,2.0,2.0,1.0); else{ vec2 la=vec2(-r.y,r.x)/d; float W=mix(16.0,30.0,s.x); float H=mix(1.8,4.6,s.y*s.y); vec2 q=b+la*VERTEX.x*W; float g=chao(q); vec3 p=vec3(q.x,g-0.05+UV.y*H,q.y); vec3 v=normalize(p-CAMERA_POSITION_WORLD); vec4 f=fogv(p,CAMERA_POSITION_WORLD);
		vec3 L=g_fog.rgb*mix(1.0,1.5,g_misc.z)+g_fog_sun*(0.10+0.55*fase(v))*clamp(luzch(q).r/0.45,0.0,1.0)+extra(vec3(p.x,p.y+0.4,p.z),vec3(0.0,1.0,0.0))*0.10; c=vec4(tone(mix(L,f.rgb,f.a)),a*(1.0-pow(abs(VERTEX.x*2.0),2.0))); u2=vec3(UV.x*W*0.035+s.x*7.0,UV.y,s.y); POSITION=PROJECTION_MATRIX*(VIEW_MATRIX*vec4(p,1.0)); } }
void fragment(){ float n=texture(nz,vec2(u2.x+TIME*0.0035,u2.y*0.10+u2.z*5.0+TIME*0.0011)).g; float h=smoothstep(0.0,0.42,u2.y)*(1.0-smoothstep(0.35,0.98,u2.y+(0.5-n)*0.9)); ALBEDO=c.rgb; ALPHA=c.a*h*(0.35+0.9*n); }
