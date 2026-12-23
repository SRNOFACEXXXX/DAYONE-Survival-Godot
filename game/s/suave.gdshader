shader_type canvas_item; // amplia o mundo 3D para a tela e alisa o serrilhado no mesmo passe: acha a borda pelo brilho dos vizinhos e mistura ao longo dela
render_mode unshaded,blend_disabled;
uniform float liga=1.0; uniform vec4 gr=vec4(1.0,1.0,0.0,0.0); uniform float bri=1.0; uniform float nit=0.0; uniform float grao=0.0; uniform float seco=1.0; uniform float som=1.0; uniform sampler2D b1:filter_linear,repeat_disable; uniform sampler2D b2:filter_linear,repeat_disable; uniform vec2 br=vec2(0.0); // gr: contraste, saturação, temperatura, borda escura (menu de luz)
float lu(vec3 c){ return dot(c,vec3(0.299,0.587,0.114)); }
void fragment(){
	vec2 p=TEXTURE_PIXEL_SIZE; vec2 u=UV; vec3 m=textureLod(TEXTURE,u,0.0).rgb;
	float nl=0.0; if(liga>0.5){
		float a=lu(textureLod(TEXTURE,u+vec2(-.5,-.5)*p,0.0).rgb); float b=lu(textureLod(TEXTURE,u+vec2(.5,-.5)*p,0.0).rgb); float c=lu(textureLod(TEXTURE,u+vec2(-.5,.5)*p,0.0).rgb); float d=lu(textureLod(TEXTURE,u+vec2(.5,.5)*p,0.0).rgb); float l=lu(m);
		float lo=min(l,min(min(a,b),min(c,d))); float hi=max(l,max(max(a,b),max(c,d))); nl=clamp((l-(a+b+c+d)*0.25)*0.45,-0.025,0.025)*(1.0-smoothstep(0.06,0.25,hi-lo));
		if(hi-lo>max(0.035,hi*0.11)){
			vec2 g=vec2(-((a+b)-(c+d)),(a+c)-(b+d)); g=clamp(g/(min(abs(g.x),abs(g.y))+max((a+b+c+d)*0.03,0.008)),vec2(-6.0),vec2(6.0))*p;
			vec3 r=0.5*(textureLod(TEXTURE,u-g/6.0,0.0).rgb+textureLod(TEXTURE,u+g/6.0,0.0).rgb); vec3 s=r*0.5+0.25*(textureLod(TEXTURE,u-g*0.5,0.0).rgb+textureLod(TEXTURE,u+g*0.5,0.0).rgb); float k=lu(s); m=(k<lo||k>hi)?r:s; }
	}
	if(nit>0.01){ vec3 n0=textureLod(TEXTURE,u+vec2(-1.0,0.0)*p,0.0).rgb; vec3 n1=textureLod(TEXTURE,u+vec2(1.0,0.0)*p,0.0).rgb; vec3 n2=textureLod(TEXTURE,u+vec2(0.0,-1.0)*p,0.0).rgb; vec3 n3=textureLod(TEXTURE,u+vec2(0.0,1.0)*p,0.0).rgb;
		vec3 mi=min(m,min(min(n0,n1),min(n2,n3))); vec3 ma=max(m,max(max(n0,n1),max(n2,n3))); m=clamp(m+(m-0.25*(n0+n1+n2+n3))*(0.15+nit)*(1.0-smoothstep(0.12,0.45,lu(ma-mi))*0.75),max(mi-0.015,vec3(0.0)),ma+0.015); } // nitidez: some onde já há borda forte e nunca passa do vizinho mais claro/escuro
	else m=max(m+nl,vec3(0.0));
	if(br.x>0.001){ vec2 q=vec2(0.35)/vec2(200.0,112.0); vec3 h=(textureLod(b1,u+q,0.0).rgb+textureLod(b1,u-q,0.0).rgb)*0.5*br.x+textureLod(b2,u,0.0).rgb*br.y; m+=h*(1.0-min(m,vec3(1.0))); } // brilho em volta de fonte forte e fachos de sol
	m*=bri; float l=lu(m); float am=max(min(m.r,m.g)-m.b,0.0); float ve=max(m.g-max(m.b,m.r*0.84),0.0); m=mix(m,vec3(l)*vec3(1.05,1.0,0.90),clamp((am-0.10)*1.1,0.0,0.32)*seco); m.rg+=vec2(0.16,-0.10)*ve*seco; // mato seco: tira o verde-limão e o amarelo de tinta, sem mexer em pele, pano e sangue
	float cr=max(m.r,max(m.g,m.b))-min(m.r,min(m.g,m.b)); m=max(mix(vec3(lu(m)),m,gr.y>1.0?1.0+(gr.y-1.0)*(1.0-min(cr*1.3,0.8)):gr.y),vec3(0.0))*vec3(1.0+0.16*gr.z,1.0+0.02*gr.z,1.0-0.20*gr.z); // o que já tem cor forte não satura mais
	m=min(m,vec3(1.4)); m=mix(m,0.84+(m-0.84)/(1.0+(m-0.84)*4.6),step(0.84,m)); // ombro: o claro dobra antes de estourar
	m=gr.x>1.0?mix(m,m*m*(3.0-2.0*m),min((gr.x-1.0)*2.2,1.0)):mix(vec3(0.40),m,gr.x); float so=1.0-min(lu(m),1.0); so*=so; so*=so; m+=vec3(0.004,0.011,0.019)*so*som; // sombra fria, não preto de tinta
	vec2 q=u-0.5; m*=1.0-gr.w*dot(q,q)*1.7;
	vec2 fp=floor(FRAGCOORD.xy)+fract(TIME*7.13)*vec2(173.0,97.0); float gz=fract(sin(dot(fp,vec2(12.9898,78.233)))*43758.5453)-0.5; m+=gz*(0.011+grao*0.09*(1.15-lu(m))); // o mínimo de grão também desmancha as faixas do céu e da noite
	COLOR=vec4(clamp(m,0.0,1.0),1.0); }
