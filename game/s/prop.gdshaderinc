uniform sampler2D ta:source_color,filter_linear_mipmap_anisotropic; uniform sampler2D tn:filter_linear_mipmap; uniform sampler2D lt:filter_linear,repeat_disable; uniform sampler2D nz:filter_linear_mipmap;
uniform float paint=0.0; uniform float glass=0.0; uniform float solid=0.0; uniform vec3 col:source_color=vec3(1.0); uniform float gloss=0.6; uniform float boost=1.0; uniform float casa=0.0; uniform float interno=0.0; uniform float lume=0.0; uniform float tinta=0.0; uniform float velho=0.0; uniform float piso=0.4;
varying vec3 wp; varying vec4 fg; varying vec3 wn; varying vec3 wt; varying vec3 wb; varying vec3 vl; varying vec3 tint; varying flat vec3 ori; varying flat float ac;
void vertex(){ wp=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz; mat3 m=mat3(MODEL_MATRIX); wn=normalize(m*NORMAL); wt=normalize(m*TANGENT); wb=normalize(m*BINORMAL);
	vec3 o=MODEL_MATRIX[3].xyz; vec2 q=casa>0.5?wp.xz+wn.xz*2.2:mix(o.xz,wp.xz,0.75)+wn.xz*0.25; vec3 l=lmdec(textureLod(lt,q/WS+0.5,0.0).rgb); vec3 l2=lmdec(textureLod(lt,o.xz/WS+0.5,0.0).rgb); l=mix(l,l2,casa>0.5?0.0:0.35); if(casa<0.5&&interno<0.5){ vec3 l3=lmdec(textureLod(lt,(o.xz+normalize(g_sun_dir.xz)*1.3)/WS+0.5,0.0).rgb); l=max(l,l3*vec3(0.9,0.85,0.9)); } // a peça não fica preta dentro da própria sombra
	 float s=clamp(l.r/0.48,0.0,1.0); float up=clamp((wp.y-o.y-3.0)*0.4,0.0,1.0); if(casa>0.5) { up=max(up,smoothstep(0.25,0.6,wn.y)*step(1.6,wp.y-o.y)); l.g=max(l.g,0.5); l.b=max(l.b,0.3); s=max(s,smoothstep(0.5,2.2,wp.y-o.y)*0.5); } l.g=max(l.g,0.34); vl=mix(vec3(s,l.g,l.b),vec3(1.0,1.0,0.15),up); tint=INSTANCE_CUSTOM.rgb; ac=INSTANCE_CUSTOM.a; ori=o; fg=fogv(wp,CAMERA_POSITION_WORLD); }
void fragment(){
	vec3 v=normalize(CAMERA_POSITION_WORLD-wp); vec3 ng=normalize(wn);
#ifdef CUT
	if(!FRONT_FACING) ng=-ng;
#endif
	vec3 c; float ao=casa>0.5?0.3+0.7*COLOR.r:0.42+0.58*sqrt(COLOR.r); vec3 L=vec3(vl.r*max(dot(ng,g_sun_dir),0.0)*mix(ao,1.0,0.5),vl.g*ao*mix(1.0,0.75+0.35*ng.y,0.6),vl.b*ao+0.02);
	if(interno>0.5) L=vec3(0.0,COLOR.r*1.25+0.03,COLOR.r*0.22+0.02)*mix(1.0,0.5,g_misc.z);
	if(interno>1.5) c=(g_sky*1.1+g_sun*0.12)*(0.55+0.45*texture(nz,UV*0.35).g)*0.8*mix(1.0,0.3,g_misc.z);
	else if(glass>0.5){ vec3 r=reflect(-v,ng); float fr=0.12+0.88*pow(1.0-max(dot(ng,v),0.0),4.0); vec3 e=mix(g_gnd*0.4,mix(g_sky,g_fog.rgb*1.1,clamp(1.0-r.y*1.6,0.0,1.0)),smoothstep(-0.12,0.1,r.y)); float d=texture(nz,UV*0.8).g; c=mix(vec3(0.01,0.013,0.014),e*vl.g,fr)+vec3(0.13,0.12,0.095)*smoothstep(0.35,0.75,d+0.25*(1.0-ao))*(vl.g*g_sky+L.r*g_sun)+g_sun*vl.r*pow(max(dot(r,g_sun_dir),0.0),400.0)*4.0+extra(wp,ng)*0.04; }
	else{
		vec3 alb; vec3 n=ng; float ro=gloss; float me=0.0;
		if(solid>0.5) alb=col*(0.75+0.5*texture(nz,UV*1.3).g);
		else{ vec4 a=texture(ta,UV); vec4 t=texture(tn,UV); 
#ifdef CUT
#ifndef MIX
			if(a.a<0.45) discard;
#endif
#endif
			vec3 m; m.xy=vec2(t.a,t.g)*2.0-1.0; m.z=sqrt(max(1.0-dot(m.xy,m.xy),0.05)); n=normalize(wt*m.x+wb*m.y+ng*m.z); ro=t.r; me=t.b; alb=a.rgb*boost;
			if(paint>3.5) alb*=mix(vec3(1.0),0.62+tint*0.75,0.45*step(0.5,a.a)); else if(paint>2.5) alb*=mix(vec3(1.0),0.62+tint*0.75,0.45); else if(paint>1.5) alb=mix(a.rgb,a.r*mix(vec3(dot(tint,vec3(0.3,0.5,0.2))+0.08),tint,0.40)*1.25,a.a); else if(paint>0.5){ float z=texture(nz,UV*0.23+tint.rg).r; float k=a.a*smoothstep(0.36,0.52,z+0.15*ao); alb=mix(mix(a.rgb,vec3(0.16,0.075,0.035),0.55),a.rgb*tint*1.15,k); alb=mix(alb,vec3(0.17,0.145,0.11),clamp((0.62-ao)*1.2+(texture(nz,UV*0.6).g-0.5)*0.9,0.0,0.7)); ro=mix(0.85,0.34,k); me=0.0; } }
		if(velho>0.0){ // anos parado: poeira e folha em cima, barro embaixo, ferrugem em placas, limo; tudo em metros reais
			vec2 vu=abs(ng.y)>0.6?wp.xz:vec2(wp.x+wp.z,wp.y); vec4 v1=texture(nz,vu*0.23+ori.xz*0.13); vec4 v2=texture(nz,vu*vec2(1.1,0.55)+0.4); float hy=wp.y-ori.y; float cima=smoothstep(0.35,0.9,ng.y); float gr=v1.r*0.6+v2.g*0.4;
			alb=mix(vec3(dot(alb,vec3(0.3,0.6,0.1))),alb,1.0-0.38*velho); float po=velho*(0.24+0.62*cima*smoothstep(0.32,0.62,gr)+0.75*smoothstep(0.95,0.15,hy)*smoothstep(0.30,0.60,v2.r*0.5+v1.g*0.5)); alb=mix(alb,vec3(0.150,0.128,0.092)*(0.7+0.6*v2.b),clamp(po,0.0,0.92));
			float fe=velho*smoothstep(0.565,0.62,v1.b*0.62+v2.r*0.38); alb=mix(alb,mix(vec3(0.115,0.045,0.018),vec3(0.05,0.028,0.02),v2.a),fe*0.9); alb=mix(alb,vec3(0.055,0.075,0.022)*(0.6+v2.g),velho*cima*0.75*smoothstep(0.56,0.66,v1.a*0.6+v2.b*0.4)); ro=mix(ro,0.88,clamp(po+fe,0.0,1.0)); me*=1.0-clamp(po+fe,0.0,1.0); }
		if(interno>0.5){ // cada cômodo tem sua tinta: barrado pintado, papel de parede ou cal; sujeira em escala real, sem riscos esticados
			vec3 og=vec3(ori.x,ori.y,ori.z); float hk=hash(floor(og.xz*3.0)); float hy=wp.y-og.y; float par=step(abs(wn.y),0.5); vec2 iu=par>0.5?vec2(wp.x*abs(wn.z)+wp.z*abs(wn.x),wp.y):wp.xz;
			vec4 iz=texture(nz,iu*0.21); vec4 iy=texture(nz,iu*0.83+0.37); float suj=iz.r*0.55+iz.g*0.25+iy.b*0.2;
			if(par>0.5&&tinta>0.5){ float lum=dot(alb,vec3(0.3,0.6,0.1)); float k5=floor(hk*5.0); vec3 cor=k5<1.0?vec3(0.50,0.58,0.50):k5<2.0?vec3(0.44,0.54,0.60):k5<3.0?vec3(0.66,0.55,0.36):k5<4.0?vec3(0.62,0.44,0.38):vec3(0.60,0.60,0.56); float des=smoothstep(0.50,0.60,suj); float bar=smoothstep(1.32,1.30,hy-piso);
				vec3 tin=mix(vec3(0.80,0.77,0.70),cor,bar); if(hk*5.0-k5>0.55&&bar<0.5){ float pp=0.5+0.5*cos(iu.x*20.94); tin=mix(cor*1.25,cor*0.95,smoothstep(0.45,0.55,pp)); } tin*=1.0-0.35*smoothstep(0.02,0.0,abs(hy-piso-1.31)); alb=mix(alb*0.95,tin*(0.55+lum*0.65),0.88-0.75*des); }
			if(par<0.5) alb=mix(vec3(dot(alb,vec3(0.3,0.6,0.1))),alb,0.62)*0.88;
			alb*=mix(vec3(0.60,0.57,0.52),vec3(1.06,1.04,1.0),smoothstep(0.30,0.58,suj)); if(par>0.5) alb*=mix(vec3(0.62,0.58,0.50),vec3(1.0),smoothstep(0.0,0.45,hy-piso+iy.r*0.25-0.1)); }
		if(casa>0.5&&casa<1.5&&interno<0.5) { float gr=texture(nz,vec2((wp.x+wp.z)*0.11,wp.y*0.022)).r*0.6+texture(nz,vec2((wp.x-wp.z)*0.031,wp.y*0.05)).g*0.4; float k=fract(tint.r*7.3); alb*=mix(vec3(0.50),vec3(0.94),k)*mix(vec3(1.06,1.0,0.88),vec3(0.92,0.99,1.05),fract(tint.g*5.1)); alb*=mix(vec3(1.0),vec3(0.50,0.49,0.44),smoothstep(0.42,0.66,gr)*mix(0.85,0.55,k)); } // cada casa desbotou de um jeito
		if(interno>0.5&&ng.y<-0.5) n=normalize(vec3(n.x,0.35,n.z)); // forro recebe a luz do cômodo, não o amarelo do chão de fora
		c=lit(alb,n,ng,v,mix(ro,ro*0.6,g_misc.y),me*0.4,L,wp); }
	if(lume>0.0) c+=vec3(1.0,0.66,0.32)*lume*ac*g_misc.z;
	float mx=max(max(c.r,c.g),c.b)*g_misc.x; if(mx>0.42) c*=(0.42+(mx-0.42)/(1.0+(mx-0.42)*1.7))/mx; // parede clara no sol guarda a cor em vez de estourar
	ALBEDO=tone(mix(c,fg.rgb,fg.a));
#ifdef MIX
	ALPHA=texture(ta,UV).a*0.94;
#endif
}
