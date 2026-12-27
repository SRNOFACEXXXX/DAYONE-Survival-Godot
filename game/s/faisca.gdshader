shader_type spatial; render_mode unshaded,fog_disabled,cull_disabled,depth_draw_never,blend_add;
// pólvora ainda acesa saindo do cano
varying vec4 cr;
void vertex(){ cr=COLOR; }
void fragment(){ vec2 p=UV*2.0-1.0; float a=clamp(1.0-abs(p.x),0.0,1.0)*smoothstep(1.0,0.2,abs(p.y)); ALBEDO=(cr.rgb*a+vec3(1.0,0.9,0.7)*a*a*a)*cr.a; }
