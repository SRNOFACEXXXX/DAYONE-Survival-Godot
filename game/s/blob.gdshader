shader_type spatial; render_mode unshaded,fog_disabled,blend_mix,depth_draw_never,shadows_disabled;
void fragment(){ float d=length(UV-0.5)*2.0; ALBEDO=vec3(0.0); ALPHA=0.55*pow(max(1.0-d,0.0),1.4); }
