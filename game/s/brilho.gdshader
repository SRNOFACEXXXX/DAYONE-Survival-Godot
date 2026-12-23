shader_type canvas_item; // passo 0: guarda só o que brilha, em 1/8 da tela. passo 1: fachos a partir do sol e borrão largo
render_mode unshaded,blend_disabled;
uniform int passo=0; uniform sampler2D src:filter_linear,repeat_disable; uniform float corte=0.80; uniform vec3 sol=vec3(0.5,0.5,0.0); uniform float asp=1.78; // sol: posição na tela e força
vec3 s0(vec2 u){ vec3 c=textureLod(src,u,0.0).rgb; float l=max(c.r,max(c.g,c.b)); return c*c*smoothstep(corte,1.0,l); }
void fragment(){ vec2 u=UV; vec3 o=vec3(0.0);
	if(passo==0){ vec2 p=TEXTURE_PIXEL_SIZE*0.0+1.0/vec2(200.0,112.0); for(int j=0;j<4;j++) for(int i=0;i<4;i++) o+=s0(u+(vec2(float(i),float(j))-1.5)*0.30*p); o*=0.0625; }
	else{ vec2 p=1.0/vec2(200.0,112.0); for(int i=0;i<12;i++){ float a=float(i)*2.39996; float r=sqrt(float(i)+0.5)*2.6; o+=textureLod(src,u+vec2(cos(a),sin(a))*r*p,0.0).rgb; } o*=0.0833;
		if(sol.z>0.01){ vec2 d=(sol.xy-u)*0.82; float jt=fract(52.98*fract(dot(floor(FRAGCOORD.xy),vec2(0.0671,0.00584)))); vec3 f=vec3(0.0); float w=1.0; float t=0.0; for(int i=0;i<18;i++){ vec2 q=u+d*(float(i)+jt)/18.0; vec2 e=(q-sol.xy)*vec2(asp,1.0); f+=textureLod(src,q,0.0).rgb*w*exp(-dot(e,e)*5.0); t+=w; w*=0.95; } o+=f/t*sol.z; } }
	COLOR=vec4(o,1.0); }
