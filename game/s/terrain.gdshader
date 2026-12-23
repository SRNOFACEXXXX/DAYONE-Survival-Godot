shader_type spatial; render_mode unshaded,fog_disabled;
#include "res://s/dl.gdshaderinc"
uniform sampler2D hm:filter_nearest,repeat_disable; uniform sampler2D nm:filter_linear,repeat_disable; uniform sampler2D lt:filter_linear,repeat_disable; uniform sampler2D ct:filter_linear,repeat_disable; uniform sampler2D gm:filter_linear,repeat_disable; uniform sampler2D nz:filter_linear_mipmap;
uniform sampler2D a0:source_color,filter_linear_mipmap; uniform sampler2D a1:source_color,filter_linear_mipmap; uniform sampler2D a2:source_color,filter_linear_mipmap; uniform sampler2D a3:source_color,filter_linear_mipmap; uniform sampler2D a4:source_color,filter_linear_mipmap_anisotropic;
uniform sampler2D n1:filter_linear_mipmap; uniform sampler2D n4:filter_linear_mipmap; uniform sampler2D n3:filter_linear_mipmap;
varying vec3 wp; varying vec4 fg;
void vertex(){ vec3 p=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz; ivec2 i=clamp(ivec2(round((p.xz/WS+0.5)*1024.0)),ivec2(0),ivec2(1024)); p.y=texelFetch(hm,i,0).r-VERTEX.y*-1.0; if(VERTEX.y<-0.5) p.y=texelFetch(hm,i,0).r-6.0; wp=p; fg=fogv(p,CAMERA_POSITION_WORLD); POSITION=PROJECTION_MATRIX*(VIEW_MATRIX*vec4(p,1.0)); }
// pintura da pista (centro -370,-506; 380x26 m): numeração, cabeceira, eixo, toque e bordas. Só roda dentro do asfalto do aeródromo
float bx(vec2 p,vec2 a,vec2 b,vec2 w){ vec2 s=smoothstep(a-w,a+w,p)*(1.0-smoothstep(b-w,b+w,p)); return s.x*s.y; }
float dig(vec2 p,int n,vec2 w){ float a=bx(p,vec2(0.0,8.1),vec2(3.0,9.0),w),c=bx(p,vec2(2.1,0.0),vec2(3.0,4.6),w),b=bx(p,vec2(2.1,4.4),vec2(3.0,9.0),w),f=bx(p,vec2(0.0,4.0),vec2(0.9,9.0),w),e=bx(p,vec2(0.0),vec2(0.9,4.9),w),g=bx(p,vec2(0.0,4.05),vec2(3.0,4.95),w),d=bx(p,vec2(0.0),vec2(3.0,0.9),w);
	if(n==0) return max(max(max(a,b),max(c,d)),max(e,f)); if(n==9) return max(max(max(a,b),max(c,d)),max(f,g)); if(n==2) return max(max(max(a,b),max(d,e)),g); return max(max(a,b),c); }
vec3 pista(vec2 q,vec2 w){ // x tinta branca, y tinta amarela, z borracha/junta
	vec2 p=q-vec2(-370.0,-506.0); float ax=abs(p.x),ay=abs(p.y); vec3 r=vec3(0.0);
	if(ay<13.2&&ax<191.0){
		r.x=ax<148.0?bx(vec2(fract(ax/24.0)*24.0,ay),vec2(3.0,-1.0),vec2(17.0,0.24),w):0.0; r.x=max(r.x,bx(vec2(ax,ay),vec2(-1.0,10.9),vec2(187.0,11.35),w));
		if(ax>171.0) r.x=max(r.x,bx(vec2(ax,abs(fract((ay-1.0)/2.1)-0.5)*2.1),vec2(173.0,-1.0),vec2(186.0,0.62),w)*step(1.0,ay)*step(ay,9.4));
		else if(ax>157.0){ float s=sign(p.x); vec2 t=vec2(-s*p.y+3.6,170.0-ax); bool k=t.x>3.6; if(k) t.x-=4.2; r.x=max(r.x,dig(t,s<0.0?(k?9:0):(k?7:2),w)); }
		else if(ax>112.0) r.x=max(r.x,bx(vec2(ax,ay),vec2(116.0,4.0),vec2(134.0,6.0),w));
		r.z=smoothstep(170.0,140.0,ax)*smoothstep(70.0,112.0,ax)*smoothstep(6.5,1.5,ay)*0.8; }
	else if(p.y>13.0&&p.y<78.0){ float t=min(abs(q.x+300.0),abs(q.x+440.0)); r.y=1.0-smoothstep(0.09-w.x*0.5,0.09+w.x,t); }
	return r; }
void fragment(){
	vec2 u=wp.xz/WS+0.5; vec2 q=wp.xz; vec2 dx=dFdx(q); vec2 dy=dFdy(q); vec4 k=texture(ct,u); vec3 g=texture(gm,u).rgb; vec4 z=texture(nz,q*0.021); vec4 z2=texture(nz,q*0.17); vec2 e=texture(nm,u).rg*2.0-1.0; vec3 ng=vec3(e.x,sqrt(max(1.0-dot(e,e),0.02)),e.y);
	float d=length(CAMERA_POSITION_WORLD-wp); vec3 c=vec3(0.1); vec2 m=vec2(0.0); float ro=0.95; float h=0.5;
	float fr=smoothstep(0.22,0.52,g.b+(z2.r-0.5)*0.7+(z.g-0.5)*0.3)*0.97; float dw=smoothstep(0.35,0.65,k.r+(z2.g-0.5)*0.55); float sw=smoothstep(0.3,0.7,k.g+(z2.r-0.5)*0.4); float aw=k.a>0.02?smoothstep(0.35,0.62,k.a+(z2.g-0.5)*0.5):0.0; float cov=max(max(dw,sw),aw);
	if(cov<0.99){ c=textureGrad(a0,q*0.33,dx*0.33,dy*0.33).rgb*mix(vec3(0.20,0.27,0.145),vec3(0.38,0.335,0.22),clamp(g.g*1.1+z.r-0.55,0.0,1.0))*0.85; if(fr>0.02) { vec3 fo=textureGrad(a1,q*0.42,dx*0.42,dy*0.42).rgb; fo=mix(vec3(dot(fo,vec3(0.35,0.55,0.10))),fo,0.66); c=mix(c,fo*vec3(1.0,0.97,0.88),fr); } }
	if(dw>0.01){ vec4 t=textureGrad(a2,q*0.31,dx*0.31,dy*0.31); h=t.a; c=mix(c,t.rgb*vec3(0.92,0.84,0.76),dw); }
	if(sw>0.01) c=mix(c,textureGrad(a3,q*0.30,dx*0.3,dy*0.3).rgb*vec3(1.05,0.99,0.92),sw);
	if(k.b>0.05){ vec2 rq=ng.y<0.6?(abs(ng.z)<abs(ng.x)?wp.zy:wp.xy):q; float rw=smoothstep(0.35,0.65,k.b+(z2.r-0.5)*0.6); c=mix(c,texture(n3,rq*0.22).rgb*vec3(0.92,0.95,1.0),rw); }
	if(aw>0.01){ c=mix(c,textureGrad(a4,q*0.24,dx*0.24,dy*0.24).rgb*0.43*(0.8+0.5*z.g),aw); ro=mix(ro,0.82,aw);
		if(q.y<-428.0&&q.x<-178.0&&q.y>-520.0&&q.x>-562.0){ vec2 w=max((abs(dx)+abs(dy))*0.6,vec2(0.012)); vec3 t=pista(q,w); float gs=smoothstep(0.30,0.62,z2.r*0.55+z.g*0.45+0.10); float jy=abs(abs(q.y+506.0)-6.5),jx=abs(fract(q.x/7.5)-0.5)*7.5; float ju=step(abs(q.y+506.0),13.2)*(1.0-smoothstep(0.03,0.05+w.y+w.x,min(jy,3.75-jx)))*0.05/(0.05+max(w.x,w.y)*0.5);
			c=mix(c,vec3(0.17,0.165,0.155)*(0.75+0.5*z2.g),0.45*aw*step(abs(q.y+506.0),13.2)); c*=1.0-0.42*t.z*(0.5+z2.b)-0.6*ju; c=mix(c,vec3(0.47,0.46,0.43)*(0.8+0.3*z.r),clamp(t.x*gs,0.0,1.0)*0.82*aw); c=mix(c,vec3(0.42,0.29,0.06),t.y*gs*0.8*aw); } }
	if(d<45.0){ vec4 nn=aw>0.5?textureGrad(n4,q*0.24,dx*0.24,dy*0.24):textureGrad(n1,q*0.31,dx*0.31,dy*0.31); m=(vec2(nn.a,nn.g)*2.0-1.0)*clamp(1.35-d*0.03,0.0,1.0); }
	c*=0.74+0.56*z.r;
	float gv=smoothstep(16.0,40.0,d)*smoothstep(0.10,0.45,g.r*mix(1.0,0.5,g.b)+(z2.r-0.5)*0.25)*(1.0-cov); // longe: a cor do capim que não é mais desenhado
	if(gv>0.01){ float n2=texture(nz,q*0.012+0.3).g; float ty=g.g+(n2-0.5)*0.9; c=mix(c,mix(vec3(0.095,0.090,0.026),vec3(0.225,0.195,0.072),smoothstep(0.35,0.85,ty+(z2.g-0.5)*0.5))*mix(vec3(0.72,0.86,0.58),vec3(1.0,0.80,0.58),clamp(ty,0.0,1.0))*(0.62+0.55*z2.r),gv*0.92); m*=1.0-gv; }
	float pd=0.0; if(cov>0.1) pd=smoothstep(0.68,0.76,texture(nz,q*0.033+0.37).r+0.10*(1.0-h)+g_misc.y*0.12)*max(dw*(1.0-sw),k.a)*smoothstep(0.985,0.998,ng.y);
	m*=1.0-pd; vec3 n=normalize(ng+vec3(m.x,0.0,-m.y)); float sea=smoothstep(1.1,0.15,wp.y); c*=1.0-0.45*sea; c*=1.0-0.58*smoothstep(0.0,0.6,pd);
	vec3 L=lmdec(texture(lt,u).rgb); L.g=max(L.g,0.48); vec3 v=(CAMERA_POSITION_WORLD-wp)/d; float sd=L.r*clamp(max(dot(n,g_sun_dir),0.0)/max(dot(ng,g_sun_dir),0.22),0.0,1.7); vec3 o=c*(g_sun*(sd+L.b*vec3(0.85,0.72,0.56))+amb(n)*L.g); if(g_fl_pos.w+g_mz.w+g_misc.z>0.03) o+=c*extra(wp,n);
	float wet=max(max(pd,sea*0.6),max(aw*0.12,g_misc.y*0.35)); if(wet>0.01){ float f=0.02+0.60*pow(1.0-max(v.y,0.0),5.0)*max(pd,sea); vec3 r=reflect(-v,mix(n,vec3(0.0,1.0,0.0),pd)); o=mix(o,mix(g_sky,g_fog.rgb*1.15,clamp(1.0-r.y*1.5,0.0,1.0))*(0.35+0.65*L.g),f*wet)+g_sun*L.r*pow(max(dot(r,g_sun_dir),0.0),mix(40.0,220.0,pd))*4.0*f*wet; }
	ALBEDO=tone(mix(o,fg.rgb,fg.a)); }
