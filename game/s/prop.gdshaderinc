uniform sampler2D ta:source_color,filter_linear_mipmap_anisotropic; uniform sampler2D tn:filter_linear_mipmap; uniform sampler2D lt:filter_linear,repeat_disable; uniform sampler2D nz:filter_linear_mipmap;
uniform float paint=0.0; uniform float glass=0.0; uniform float solid=0.0; uniform vec3 col:source_color=vec3(1.0); uniform float gloss=0.6; uniform float boost=1.0; uniform float casa=0.0; uniform float interno=0.0;
varying vec3 wp; varying vec4 fg; varying vec3 wn; varying vec3 wt; varying vec3 wb; varying vec3 vl; varying vec3 tint;
void vertex(){ wp=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz; mat3 m=mat3(MODEL_MATRIX); wn=normalize(m*NORMAL); wt=normalize(m*TANGENT); wb=normalize(m*BINORMAL);
	vec3 o=MODEL_MATRIX[3].xyz; vec2 q=casa>0.5?wp.xz+wn.xz*2.2:mix(o.xz,wp.xz,0.75)+wn.xz*0.25; vec3 l=lmdec(textureLod(lt,q/WS+0.5,0.0).rgb); vec3 l2=lmdec(textureLod(lt,o.xz/WS+0.5,0.0).rgb); l=mix(l,l2,casa>0.5?0.0:0.35); if(casa<0.5&&interno<0.5){ vec3 l3=lmdec(textureLod(lt,(o.xz+normalize(g_sun_dir.xz)*1.3)/WS+0.5,0.0).rgb); l=max(l,l3*vec3(0.9,0.85,0.9)); } // a peça não fica preta dentro da própria sombra
	 float s=clamp(l.r/0.48,0.0,1.0); float up=clamp((wp.y-o.y-3.0)*0.4,0.0,1.0); if(casa>0.5) { up=max(up,smoothstep(0.25,0.6,wn.y)*step(1.6,wp.y-o.y)); l.g=max(l.g,0.5); l.b=max(l.b,0.3); s=max(s,smoothstep(0.5,2.2,wp.y-o.y)*0.5); } l.g=max(l.g,0.34); vl=mix(vec3(s,l.g,l.b),vec3(1.0,1.0,0.15),up); tint=INSTANCE_CUSTOM.rgb; fg=fogv(wp,CAMERA_POSITION_WORLD); }
void fragment(){
	vec3 v=normalize(CAMERA_POSITION_WORLD-wp); vec3 ng=normalize(wn);
#ifdef CUT
	if(!FRONT_FACING) ng=-ng;
#endif
	vec3 c; float ao=casa>0.5?0.3+0.7*COLOR.r:0.42+0.58*sqrt(COLOR.r); vec3 L=vec3(vl.r*max(dot(ng,g_sun_dir),0.0)*mix(ao,1.0,0.5),vl.g*ao*mix(1.0,0.75+0.35*ng.y,0.6),vl.b*ao+0.02);
	if(interno>0.5) L=vec3(0.0,COLOR.r*1.25+0.03,COLOR.r*0.22+0.02);
	if(interno>1.5) c=(g_sky*1.1+g_sun*0.12)*(0.55+0.45*texture(nz,UV*0.35).g)*0.8;
	else if(glass>0.5){ vec3 r=reflect(-v,ng); float fr=0.12+0.88*pow(1.0-max(dot(ng,v),0.0),4.0); vec3 e=mix(g_gnd*0.4,mix(g_sky,g_fog.rgb*1.1,clamp(1.0-r.y*1.6,0.0,1.0)),smoothstep(-0.12,0.1,r.y)); float d=texture(nz,UV*0.8).g; c=mix(vec3(0.01,0.013,0.014),e*vl.g,fr)+vec3(0.13,0.12,0.095)*smoothstep(0.35,0.75,d+0.25*(1.0-ao))*(vl.g*g_sky+L.r*g_sun)+g_sun*vl.r*pow(max(dot(r,g_sun_dir),0.0),400.0)*4.0+extra(wp,ng)*0.04; }
	else{
		vec3 alb; vec3 n=ng; float ro=gloss; float me=0.0;
		if(solid>0.5) alb=col*(0.75+0.5*texture(nz,UV*1.3).g);
		else{ vec4 a=texture(ta,UV); vec4 t=texture(tn,UV); 
#ifdef CUT
			if(a.a<0.45) discard;
#endif
			vec3 m; m.xy=vec2(t.a,t.g)*2.0-1.0; m.z=sqrt(max(1.0-dot(m.xy,m.xy),0.05)); n=normalize(wt*m.x+wb*m.y+ng*m.z); ro=t.r; me=t.b; alb=a.rgb*boost;
			if(paint>3.5) alb*=mix(vec3(1.0),0.62+tint*0.75,0.45*step(0.5,a.a)); else if(paint>2.5) alb*=mix(vec3(1.0),0.62+tint*0.75,0.45); else if(paint>1.5) alb=mix(a.rgb,a.r*mix(vec3(1.0),tint,0.9)*1.5,a.a); else if(paint>0.5){ float z=texture(nz,UV*0.23+tint.rg).r; float k=a.a*smoothstep(0.36,0.52,z+0.15*ao); alb=mix(mix(a.rgb,vec3(0.16,0.075,0.035),0.55),a.rgb*tint*1.15,k); alb=mix(alb,vec3(0.17,0.145,0.11),clamp((0.62-ao)*1.2+(texture(nz,UV*0.6).g-0.5)*0.9,0.0,0.7)); ro=mix(0.85,0.34,k); me=0.0; } }
		if(interno>0.5){ vec4 iz; vec2 iu=abs(wn.y)>0.5?wp.xz:vec2(wp.x+wp.z,wp.y*0.35); iz=texture(nz,iu*0.11); alb*=mix(vec3(0.56,0.54,0.50),vec3(1.10,1.05,0.97),smoothstep(0.30,0.66,iz.r*0.6+iz.g*0.4)); } // piso e parede de dentro com sujeira e desgaste
		if(casa>0.5&&interno<0.5) { float gr=texture(nz,vec2((wp.x+wp.z)*0.11,wp.y*0.022)).r*0.6+texture(nz,vec2((wp.x-wp.z)*0.031,wp.y*0.05)).g*0.4; float k=fract(tint.r*7.3); alb*=mix(vec3(0.50),vec3(0.94),k)*mix(vec3(1.06,1.0,0.88),vec3(0.92,0.99,1.05),fract(tint.g*5.1)); alb*=mix(vec3(1.0),vec3(0.50,0.49,0.44),smoothstep(0.42,0.66,gr)*mix(0.85,0.55,k)); } // cada casa desbotou de um jeito
		c=lit(alb,n,ng,v,mix(ro,ro*0.6,g_misc.y),me*0.4,L,wp); }
	float mx=max(max(c.r,c.g),c.b)*g_misc.x; if(mx>0.42) c*=(0.42+(mx-0.42)/(1.0+(mx-0.42)*1.7))/mx; // parede clara no sol guarda a cor em vez de estourar
	ALBEDO=tone(mix(c,fg.rgb,fg.a)); }
