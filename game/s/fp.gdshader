shader_type spatial; render_mode unshaded,fog_disabled;
#include "res://s/dl.gdshaderinc"
uniform sampler2D ta:source_color,filter_linear_mipmap_anisotropic; uniform sampler2D tn:filter_linear_mipmap; uniform sampler2D lt:filter_linear,repeat_disable; uniform sampler2D nz:filter_linear_mipmap;
varying vec3 wp; varying vec3 wn; varying vec3 wt; varying vec3 wb; varying vec3 vl;
void vertex(){ wp=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz; mat3 m=mat3(MODEL_MATRIX); wn=normalize(m*NORMAL); wt=normalize(m*TANGENT); wb=normalize(m*BINORMAL); vec3 l=lmdec(textureLod(lt,CAMERA_POSITION_WORLD.xz/WS+0.5,0.0).rgb); vl=vec3(clamp(l.r/0.46,0.0,1.0),max(l.g,0.06),l.b+0.03); }
void fragment(){ vec3 v=normalize(CAMERA_POSITION_WORLD-wp); vec3 ng=normalize(wn); vec4 a=texture(ta,UV); vec4 t=texture(tn,UV); vec3 m; m.xy=vec2(t.a,t.g)*2.0-1.0; m.z=sqrt(max(1.0-dot(m.xy,m.xy),0.05)); vec3 n=normalize(wt*m.x+wb*m.y+ng*m.z);
	vec3 L=vec3(vl.r*max(dot(ng,g_sun_dir),0.0),vl.g*(0.75+0.25*ng.y),vl.b); vec3 c=lit(a.rgb,n,ng,v,t.r,t.b,L,wp); float rim=1.0-max(dot(n,v),0.0); c+=a.rgb*g_sun*vl.r*rim*rim*0.25+vec3(1.0,0.7,0.4)*g_mz.w*0.10*max(n.y*0.3+0.7,0.0)*a.rgb*4.0; ALBEDO=tone(c); }
