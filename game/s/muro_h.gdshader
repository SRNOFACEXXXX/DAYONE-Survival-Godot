shader_type spatial; render_mode unshaded,fog_disabled,cull_disabled;
#include "res://s/dl.gdshaderinc"
// hera da muralha: folhas recortadas, balanço leve
uniform sampler2D ta:source_color,filter_linear_mipmap; uniform sampler2D nz:filter_linear_mipmap,repeat_enable;
varying vec3 wp; varying vec3 wn; varying float lu;
void vertex(){ vec3 p=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz; p+=MODEL_MATRIX[2].xyz*sin(TIME*1.3+p.x*0.4+p.z*0.4+p.y*0.3)*0.06*g_misc.w; wp=p; wn=mat3(MODEL_MATRIX)*NORMAL; lu=UV2.x; POSITION=PROJECTION_MATRIX*(VIEW_MATRIX*vec4(p,1.0)); }
void fragment(){ vec4 t=texture(ta,UV); vec3 V=CAMERA_POSITION_WORLD-wp; float l=length(V); float lod=clamp(log2(max(l*0.012,1.0)),0.0,4.0); if(t.a*(1.0+lod*0.55)<0.42) discard; vec4 r=texture(nz,wp.xz*0.03+wp.y*0.021); vec3 c=t.rgb*vec3(0.62,0.56,0.56)*lu*(0.55+0.9*r.r); c=mix(c,vec3(0.085,0.062,0.030)*lu,smoothstep(0.55,0.78,r.g)*0.6);
	vec3 n=normalize(wn); float s=max(dot(n,g_sun_dir),0.0); vec3 o=c*(g_sun*s*(0.6+0.6*r.b)+amb(n)*0.95+extra(wp,n)); vec4 f=fogv(wp,CAMERA_POSITION_WORLD); ALBEDO=tone(mix(o,f.rgb,f.a*0.90)); }
