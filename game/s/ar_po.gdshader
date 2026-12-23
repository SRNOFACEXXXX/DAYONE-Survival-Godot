shader_type spatial; render_mode unshaded,fog_disabled,cull_disabled,depth_draw_never,blend_mix; // poeira e pólen (dentro e fora de casa) e cinza da base
#include "res://s/ar.gdshaderinc"
uniform vec3 cx=vec3(14.0,6.0,14.0); uniform float cinza=0.0; varying flat vec4 c; varying flat vec2 fm;
void vertex(){
	vec3 o=MODEL_MATRIX[3].xyz; vec4 s=INSTANCE_CUSTOM; vec3 cam=CAMERA_POSITION_WORLD; float de_=s.z*(1.0-cinza); vec3 B=mix(cx,vec3(9.0,4.4,9.0),de_); vec3 p=o*B;
	p.xz+=mix(vd.xy*(0.30+0.45*s.x),vec2(TIME*0.018,TIME*-0.011),de_); p.y-=TIME*mix(mix(0.02+0.05*s.y,-0.006+0.02*s.y,de_),0.30+0.30*s.y,cinza);
	p=mod(p-cam,B)-B*0.5+cam; vec3 fl=vec3(sin(TIME*0.61+s.x*40.0)+0.5*sin(TIME*1.37+s.y*50.0),0.6*sin(TIME*0.47+s.y*60.0),cos(TIME*0.53+s.w*70.0)+0.5*sin(TIME*1.13+s.x*30.0)); p+=fl*mix(mix(0.16,0.07,de_),0.22,cinza);
	vec3 r=p-cam; float d=length(r); vec3 q=abs(r)/(B*0.5); float bo=1.0-smoothstep(0.72,0.97,max(q.x,max(q.y,q.z))); // some antes da borda da caixa: nunca pipoca
	float g=chao(p.xz); vec2 t=teto(p.xz); float cob=smoothstep(0.15,0.5,t.x-p.y); float ok=t.x>900.0?0.0:mix(1.0-cob,cob*step(1.6,t.x-g),de_); ok*=smoothstep(0.02,0.25,p.y-g)*bo*smoothstep(0.35,0.9,d); vec3 v=r/max(d,0.001);
	float f=fase(v); vec3 L; float a;
	if(cinza>0.5){ ok*=smoothstep(s.w,s.w+0.12,1.0-smoothstep(70.0,150.0,distance(p.xz,vec2(-300.0,-440.0)))); vec3 l=luzch(p.xz); L=mix(vec3(0.10),vec3(0.34,0.33,0.32),s.x)*(g_sun*solar(p,g)*(0.45+0.5*f)+amb(vec3(0.0,1.0,0.0))*max(l.g,0.6)+extra(p,-v)); a=0.85; }
	else{ float so=mix(solar(p,g),t.y,de_); vec3 X=extra(p,-v); L=vec3(1.15,1.06,0.92)*(g_sun*so*(0.30+1.5*f)+amb(vec3(0.0,1.0,0.0))*mix(0.70,1.25,de_)+X); a=mix(0.20+0.32*so+0.70*so*f,0.46+0.80*so*(0.4+f),de_)+0.30*clamp(max(X.r,0.0),0.0,1.0); a*=1.0-0.85*g_misc.y; }
	float raio=cinza>0.5?mix(0.0035,0.0085,s.y*s.y):mix(0.0028,0.0085,s.y*s.y*s.y); float px=d*2.0/(abs(PROJECTION_MATRIX[1][1])*alt); float R=max(raio,px*1.35); a*=pow(raio/R,0.75)*ok; // nunca menor que um ponto da tela: afina a cor em vez de piscar
	float gi=TIME*(1.0+2.0*s.x)+s.y*30.0; fm=vec2(cinza>0.5?0.35+0.65*abs(sin(gi)):1.0,gi*0.4); c=vec4(tone(L),a);
	if(prova>0.5) c=vec4(1.0,0.0,0.0,a>0.004?1.0:0.3); if(a<0.004&&prova<0.5) POSITION=vec4(2.0,2.0,2.0,1.0); else{ vec4 w=VIEW_MATRIX*vec4(p,1.0); w.xy+=VERTEX.xy*2.0*R; POSITION=PROJECTION_MATRIX*w; } }
void fragment(){ vec2 u=UV*2.0-1.0; float e=cos(fm.y),n=sin(fm.y); u=vec2(u.x*e-u.y*n,(u.x*n+u.y*e)/fm.x); ALBEDO=c.rgb; ALPHA=c.a*(1.0-smoothstep(mix(0.35,0.55,cinza),1.0,length(u))); }
