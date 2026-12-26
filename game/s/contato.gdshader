shader_type spatial; render_mode unshaded,fog_disabled,blend_mix,depth_draw_never,shadows_disabled;
uniform float k=1.0;
void fragment(){ vec2 q=(UV-0.5)*2.0; float d=length(vec2(q.x*1.05,q.y)); ALBEDO=vec3(0.006,0.008,0.010); ALPHA=0.80*k*(1.0-smoothstep(0.28,1.0,d)); }
