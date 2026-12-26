shader_type spatial; render_mode unshaded,fog_disabled,cull_disabled;
stencil_mode write,compare_always,1; // a sombra no chão nunca pinta o próprio corpo
#define CUT
#include "res://s/pele.gdshaderinc"
