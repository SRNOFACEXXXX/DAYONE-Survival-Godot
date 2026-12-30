shader_type spatial; render_mode unshaded,fog_disabled,blend_mix,depth_draw_always,cull_disabled;
stencil_mode write,compare_always,1;
#define DENSO
#define CUT
#include "res://s/pele.gdshaderinc"
