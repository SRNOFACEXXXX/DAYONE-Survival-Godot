shader_type spatial; render_mode unshaded,fog_disabled,cull_disabled,depth_draw_never,blend_mix;
// bala traçante: miolo branco quente e borda da cor da carga; envelhece virando um fio que some
varying vec4 cr; varying float ds;
void vertex(){ cr=COLOR; ds=distance((MODEL_MATRIX*vec4(VERTEX,1.0)).xyz,CAMERA_POSITION_WORLD); }
void fragment(){ float x=abs(UV.x*2.0-1.0); float n=smoothstep(0.42,0.0,x)*cr.a; float h=pow(max(1.0-x,0.0),2.0); ALBEDO=mix(cr.rgb,vec3(1.0,0.96,0.86),n); ALPHA=smoothstep(0.7,5.0,ds)*clamp(max(h*0.9,n)*min(cr.a*1.25,1.0),0.0,1.0); }
