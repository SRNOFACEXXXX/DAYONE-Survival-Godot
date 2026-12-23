shader_type canvas_item; // amplia o mundo 3D para a tela e alisa o serrilhado no mesmo passe: acha a borda pelo brilho dos vizinhos e mistura ao longo dela
render_mode unshaded,blend_disabled;
uniform float liga=1.0; uniform vec4 gr=vec4(1.0,1.0,0.0,0.0); uniform float bri=1.0; uniform float nit=0.0; uniform float grao=0.0; // gr: contraste, saturação, temperatura, borda escura (menu de luz)
float lu(vec3 c){ return dot(c,vec3(0.299,0.587,0.114)); }
void fragment(){
	vec2 p=TEXTURE_PIXEL_SIZE; vec2 u=UV; vec3 m=textureLod(TEXTURE,u,0.0).rgb;
	if(liga>0.5){
		float a=lu(textureLod(TEXTURE,u+vec2(-.5,-.5)*p,0.0).rgb); float b=lu(textureLod(TEXTURE,u+vec2(.5,-.5)*p,0.0).rgb); float c=lu(textureLod(TEXTURE,u+vec2(-.5,.5)*p,0.0).rgb); float d=lu(textureLod(TEXTURE,u+vec2(.5,.5)*p,0.0).rgb); float l=lu(m);
		float lo=min(l,min(min(a,b),min(c,d))); float hi=max(l,max(max(a,b),max(c,d)));
		if(hi-lo>max(0.035,hi*0.11)){
			vec2 g=vec2(-((a+b)-(c+d)),(a+c)-(b+d)); g=clamp(g/(min(abs(g.x),abs(g.y))+max((a+b+c+d)*0.03,0.008)),vec2(-6.0),vec2(6.0))*p;
			vec3 r=0.5*(textureLod(TEXTURE,u-g/6.0,0.0).rgb+textureLod(TEXTURE,u+g/6.0,0.0).rgb); vec3 s=r*0.5+0.25*(textureLod(TEXTURE,u-g*0.5,0.0).rgb+textureLod(TEXTURE,u+g*0.5,0.0).rgb); float k=lu(s); m=(k<lo||k>hi)?r:s; }
	}
	if(nit>0.01){ vec3 z=0.25*(textureLod(TEXTURE,u+vec2(-1.0,0.0)*p,0.0).rgb+textureLod(TEXTURE,u+vec2(1.0,0.0)*p,0.0).rgb+textureLod(TEXTURE,u+vec2(0.0,-1.0)*p,0.0).rgb+textureLod(TEXTURE,u+vec2(0.0,1.0)*p,0.0).rgb); m=max(m+clamp((m-z)*nit,vec3(-0.10),vec3(0.10)),vec3(0.0)); }
	m*=bri; m=max(mix(vec3(lu(m)),m,gr.y),vec3(0.0))*vec3(1.0+0.16*gr.z,1.0+0.02*gr.z,1.0-0.20*gr.z); m=min(m,vec3(1.0)); m=gr.x>1.0?mix(m,m*m*(3.0-2.0*m),min((gr.x-1.0)*2.2,1.0)):mix(vec3(0.40),m,gr.x); vec2 q=u-0.5; m*=1.0-gr.w*dot(q,q)*1.7;
	if(grao>0.01) m+=(fract(52.9829189*fract(dot(FRAGCOORD.xy+fract(TIME*7.0)*61.0,vec2(0.06711056,0.00583715))))-0.5)*grao*0.09;
	COLOR=vec4(clamp(m,0.0,1.0),1.0); }
