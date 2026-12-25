// personagem e armas: luz assada lida no ponto do corpo, textura no mesmo padrão dos cenários
#include "res://s/dl.gdshaderinc"
uniform sampler2D ta:source_color,filter_linear_mipmap_anisotropic; uniform sampler2D tn:filter_linear_mipmap; uniform sampler2D lt:filter_linear,repeat_disable; uniform sampler2D nz:filter_linear_mipmap; uniform float glass=0.0; uniform float solid=0.0; uniform vec3 col:source_color=vec3(1.0); uniform float gloss=0.6; uniform float paint=0.0; uniform float sss=0.0; uniform float corta=0.0; uniform float pelo=0.0;
varying vec3 wp; varying vec3 wn; varying vec3 wt; varying vec3 wb; varying vec3 vl; varying vec4 fg;
void vertex(){ wp=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz; mat3 m=mat3(MODEL_MATRIX); wn=normalize(m*NORMAL); wt=normalize(m*TANGENT); wb=normalize(m*BINORMAL); vec3 l=lmdec(textureLod(lt,MODEL_MATRIX[3].xz/WS+0.5,1.0).rgb); vl=vec3(clamp(l.r/0.46,0.0,1.0),max(l.g*1.75,0.34),l.b*1.4+0.05); fg=fogv(wp,CAMERA_POSITION_WORLD); }
void fragment(){ if(corta>0.5){ float dc=distance(wp,CAMERA_POSITION_WORLD); if(UV2.x>0.4?dc<0.10:(dc<0.26||(dc<0.50&&wp.y>CAMERA_POSITION_WORLD.y-(corta>1.5?0.42:0.25)&&distance(wp.xz,CAMERA_POSITION_WORLD.xz)<0.25))) discard; } vec3 v=normalize(CAMERA_POSITION_WORLD-wp); vec3 ng=normalize(wn); vec4 a=texture(ta,UV); vec4 t=texture(tn,UV);
#ifdef CUT
	if(a.a<0.42) discard;
	if(!FRONT_FACING) ng=-ng;
#endif
	vec3 m; m.xy=vec2(t.a,t.g)*2.0-1.0; m.z=sqrt(max(1.0-dot(m.xy,m.xy),0.05)); vec3 n=normalize(wt*m.x+wb*m.y+ng*m.z); float nl=dot(ng,g_sun_dir);
	vec3 L=vec3(vl.r*smoothstep(-0.05-sss*0.25,0.9,nl),vl.g*(0.72+0.28*ng.y),vl.b); vec3 c=lit(a.rgb,n,ng,v,t.r,t.b,L,wp);
	if(pelo>0.0){ float rb=1.0-max(dot(n,v),0.0); c+=(a.rgb*1.6+vec3(0.05,0.04,0.025))*g_sun*vl.r*pelo*rb*rb*rb*(0.25+0.9*max(dot(-v,g_sun_dir),0.0))+a.rgb*amb(n)*0.35*pelo; } // pelo aceso no contraluz
	c+=a.rgb*vec3(1.0,0.32,0.16)*g_sun*vl.r*sss*smoothstep(-0.45,0.05,nl)*smoothstep(0.5,0.0,nl)*0.28; if(glass<0.5&&t.b<0.5){ float mx=max(max(c.r,c.g),c.b)*g_misc.x; if(mx>0.24) c*=(0.24+(mx-0.24)/(1.0+(mx-0.24)*2.6))/mx; } // pano no sol guarda a cor
	ALBEDO=tone(mix(c,fg.rgb,fg.a)); }
