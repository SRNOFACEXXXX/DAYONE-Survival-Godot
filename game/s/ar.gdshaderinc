// Ar do mundo (src/ar.gd): chão, teto e sol em qualquer ponto, para partícula calculada no vértice
#include "res://s/dl.gdshaderinc"
uniform sampler2D hm:filter_nearest,repeat_disable; uniform sampler2D lt:filter_linear,repeat_disable; uniform sampler2D topo:filter_linear,repeat_enable; uniform sampler2D de:filter_linear,repeat_disable;
uniform vec4 vd=vec4(0.0); uniform float k=1.0; uniform float alt=900.0; uniform float prova=0.0; /* linhas da imagem */ // vd: vento somado (x,z), passeio das folhas, rajada de agora
const vec2 VDIR=vec2(-0.95,-0.31); const float TC=48.0; // topo: mapa de 48 m em volta do jogador, r = altura do que está por cima, g = sol que entra por porta ou vão
float chao(vec2 q){ vec2 u=clamp((q/WS+0.5)*GN,vec2(0.0),vec2(GN-0.1)); ivec2 i=ivec2(floor(u)); vec2 f=u-floor(u); float a=texelFetch(hm,i,0).r; float b=texelFetch(hm,i+ivec2(1,0),0).r; float c=texelFetch(hm,i+ivec2(0,1),0).r; float d=texelFetch(hm,i+ivec2(1,1),0).r; return f.x+f.y<1.0 ? a+(b-a)*f.x+(c-a)*f.y : d+(c-d)*(1.0-f.x)+(b-d)*(1.0-f.y); }
vec2 teto(vec2 q){ return textureLod(topo,q/TC,0.0).rg; }
vec3 luzch(vec2 q){ return lmdec(textureLod(lt,q/WS+0.5,0.0).rgb); }
float solar(vec3 p,float g){ return clamp(luzch(p.xz-g_sun_dir.xz/g_sun_dir.y*max(p.y-g,0.0)).r/0.45,0.0,1.0); } // a sombra do chão projetada de volta pelo raio de sol: facho entre as copas
vec3 h3(float a){ return fract(sin(vec3(a,a+1.7,a+3.1)*vec3(12.9898,78.233,37.719))*43758.5453); }
float fase(vec3 d){ return pow(max(dot(d,g_sun_dir),0.0),6.0); }
