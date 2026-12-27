/**
 * A clean anatomical model of an adenoma for a cover (owner, 2026-12-28): the bladder, the prostate's shell open in front, the two overgrown lobes that press
 * the way between them. Ray-marched in one shader, on a transparent ground, calm: no blood. One still, set beside the surgeon's picture:
 * npx remotion still src/three/index.ts AdenomaModel <out.png> --image-format=png --gl=angle
 */
import React, { useEffect, useRef, useState } from "react";
import { AbsoluteFill, continueRender, delayRender } from "remotion";
const FS = `#version 300 es
precision highp float; out vec4 o; uniform vec2 R;
float smin(float a,float b,float k){float h=max(k-abs(a-b),0.)/k;return min(a,b)-h*h*k*.25;}
float smax(float a,float b,float k){return -smin(-a,-b,k);}
float ell(vec3 p,vec3 r){float k0=length(p/r),k1=length(p/(r*r));return k0*(k0-1.)/k1;}
float cap(vec3 p,vec3 a,vec3 b,float ra,float rb){vec3 q=p-a,d=b-a;float h=clamp(dot(q,d)/dot(d,d),0.,1.);return length(q-d*h)-mix(ra,rb,h);}
float hash(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float noise(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(hash(i),hash(i+vec3(1,0,0)),f.x),mix(hash(i+vec3(0,1,0)),hash(i+vec3(1,1,0)),f.x),f.y),mix(mix(hash(i+vec3(0,0,1)),hash(i+vec3(1,0,1)),f.x),mix(hash(i+vec3(0,1,1)),hash(i+vec3(1,1,1)),f.x),f.y),f.z);}
float fbm(vec3 p){return .5*noise(p)+.25*noise(p*2.1)+.125*noise(p*4.3);}
const vec3 C=vec3(0.,-.38,0.);
float lobes(vec3 p){                    // one lobe, mirrored: knots grown into one another
  float s=p.x<0.?-1.:1.; vec3 q=vec3(abs(p.x),p.y,p.z)-vec3(0.,C.y,0.); float w=s*.05;
  float d=ell(q-vec3(.47,.0,.11),vec3(.52,.90,.60));
  d=smin(d,length(q-vec3(.31,.60+w*.4,.40))-0.288,.115);
  d=smin(d,length(q-vec3(.67,.42,.38))-0.268,.115);
  d=smin(d,length(q-vec3(.30,.17-w,.58))-0.308,.115);
  d=smin(d,length(q-vec3(.72,.0+w,.44))-0.288,.115);
  d=smin(d,length(q-vec3(.31,-.27+w,.55))-0.278,.115);
  d=smin(d,length(q-vec3(.64,-.42-w*.5,.40))-0.268,.115);
  d=smin(d,length(q-vec3(.27,-.64,.36))-0.238,.115);
  d+=.010*(noise(p*7.)-.5);
  return smax(d,.012-abs(p.x+.012*sin(p.y*5.)),.10);     // the way between the lobes, pressed to a slit
}
float shell(vec3 p){ vec3 q=p-C; float d=abs(ell(q,vec3(1.10,1.0,.86)))-.062; float open=ell(q-vec3(0.,.02,.80),vec3(1.0,.93,.78)); return smax(d,-open,.07); }
float bladder(vec3 p){ float n=.018*fbm(p*vec3(3.,5.,3.)); float d=ell(p-vec3(0.,1.36,-.06),vec3(.98,.70,.76)); d=smin(d,cap(p,vec3(0.,.98,-.05),vec3(0.,.46,-.02),.50,.30),.30); return d-n; }
float ways(vec3 p){ float a=cap(p,vec3(0.,-1.28,.02),vec3(0.,-2.2,.02),.17,.155); float s=p.x<0.?-1.:1.; vec3 q=vec3(abs(p.x),p.y,p.z);
  float u=cap(q,vec3(.74,1.20,-.58),vec3(.98,2.0,-.80),.07,.065); return a; }
vec2 map(vec3 p){ vec2 r=vec2(lobes(p),1.); float s=shell(p); if(s<r.x)r=vec2(s,2.); float b=bladder(p); if(b<r.x)r=vec2(b,3.); float w=ways(p); if(w<r.x)r=vec2(w,4.);
  float back=max(ell(p-C,vec3(1.04,.94,.80)),p.z+.0); if(back<r.x)r=vec2(back,5.); return r; }
vec3 nor(vec3 p){vec2 e=vec2(.0012,0.);return normalize(vec3(map(p+e.xyy).x-map(p-e.xyy).x,map(p+e.yxy).x-map(p-e.yxy).x,map(p+e.yyx).x-map(p-e.yyx).x));}
float soft(vec3 p,vec3 l){float r=1.,t=.03;for(int i=0;i<40;i++){float h=map(p+l*t).x;r=min(r,7.*h/t);t+=clamp(h,.02,.14);if(r<.01||t>3.)break;}r=clamp(r,0.,1.);return r*r*(3.-2.*r);}
float ao(vec3 p,vec3 n){float a=0.,s=1.;for(int i=1;i<=6;i++){float h=.05*float(i);a+=(h-map(p+n*h).x)*s;s*=.72;}return clamp(1.-2.1*a,0.,1.);}
float box(vec3 r,vec3 d,float a,float b){return smoothstep(a,b,dot(r,normalize(d)));}
vec3 env(vec3 r){ return vec3(.62,.68,.76)*(.35+.4*r.y)+vec3(1.,.98,.95)*box(r,vec3(-.55,.62,.62),.86,.93)*2.6+vec3(.9,.95,1.)*box(r,vec3(.95,.25,.25),.88,.96)*1.3; }
void main(){
  vec2 u=(gl_FragCoord.xy-.5*R)/R.y; vec3 ro=vec3(.18,.55,9.),ta=vec3(0.,.22,0.),f=normalize(ta-ro),x=normalize(cross(f,vec3(0,1,0))),y=cross(x,f); vec3 rd=normalize(f*2.05*1.0+x*u.x+y*u.y);
  float t=6.,m=0.; bool hit=false; for(int i=0;i<200;i++){vec2 h=map(ro+rd*t);if(h.x<.0007){hit=true;m=h.y;break;}t+=h.x*.7;if(t>12.)break;}
  if(!hit){o=vec4(0.);return;}
  vec3 p=ro+rd*t,n=nor(p); float g=fbm(p*vec3(5.,7.,5.)),fine=noise(p*38.);
  n=normalize(n+.035*(vec3(noise(p*21.),noise(p*21.+7.),noise(p*21.+13.))-.5));
  vec3 c; float gloss=.5;
  if(m<1.5){c=mix(vec3(.88,.56,.39),vec3(.94,.70,.50),smoothstep(.25,.6,g));c=mix(c,vec3(.86,.46,.36),.38*smoothstep(.5,.75,noise(p*6.+3.)));gloss=.55;}
  else if(m<2.5){vec3 q=(p-C)/vec3(1.10,1.,.86);float outer=smoothstep(.985,1.03,length(q));c=mix(vec3(.90,.52,.42),vec3(.69,.25,.19),outer);c*=.92+.2*g;}
  else if(m<3.5){float fib=noise(vec3(p.x*4.,p.y*22.+3.*noise(p*3.),p.z*4.));c=mix(vec3(.80,.40,.34),vec3(.90,.55,.47),.55*g+.45*fib);gloss=.6;}
  else if(m<4.5){c=vec3(.86,.55,.47);} else {c=vec3(.62,.24,.19);}
  c=pow(c,vec3(1.75));
  vec3 l=normalize(vec3(-.55,.70,.75)),l2=normalize(vec3(.9,.15,.35)); float a=ao(p,n),s=soft(p+n*.01,l);
  float d=dot(n,l),wrap=clamp((d+.35)/1.35,0.,1.); vec3 sss=mix(vec3(1.,.55,.42),vec3(1.),smoothstep(0.,.7,wrap));
  vec3 col=c*(1.28*wrap*mix(.42,1.,s)*sss+.34*clamp(dot(n,l2)*.5+.5,0.,1.)*vec3(.85,.93,1.)*a+.34*a*mix(vec3(.80,.62,.58),vec3(.95,.98,1.),n.y*.5+.5));
  vec3 r=reflect(rd,n); float fr=.03+.45*pow(1.-clamp(dot(n,-rd),0.,1.),5.); col+=env(r)*fr*mix(.25,1.,a)*(.9+gloss)+pow(clamp(dot(r,l),0.,1.),46.)*.30*s*gloss;
  col=col*(2.51*col+.03)/(col*(2.43*col+.59)+.14); col=pow(clamp(col,0.,1.),vec3(1./2.2));
  float al=smoothstep(-2.02,-1.50,p.y); if(p.y>1.55&&m>3.5)al*=1.-smoothstep(1.62,2.05,p.y); o=vec4(col*al,al);
}`;
export const AdenomaModel: React.FC = () => {
  const ref = useRef<HTMLCanvasElement>(null); const [h] = useState(() => delayRender("model"));
  useEffect(() => {
    const cv = ref.current!, g = cv.getContext("webgl2", { alpha: true, premultipliedAlpha: true, preserveDrawingBuffer: true })!; const pr = g.createProgram()!;
    for (const [k, s] of [[g.VERTEX_SHADER, "#version 300 es\nin vec2 a;void main(){gl_Position=vec4(a,0.,1.);}"], [g.FRAGMENT_SHADER, FS]] as const) { const q = g.createShader(k)!; g.shaderSource(q, s); g.compileShader(q); if (!g.getShaderParameter(q, g.COMPILE_STATUS)) throw new Error(g.getShaderInfoLog(q) ?? "shader"); g.attachShader(pr, q); }
    g.linkProgram(pr); g.useProgram(pr); g.bindBuffer(g.ARRAY_BUFFER, g.createBuffer()); g.bufferData(g.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), g.STATIC_DRAW);
    const a = g.getAttribLocation(pr, "a"); g.enableVertexAttribArray(a); g.vertexAttribPointer(a, 2, g.FLOAT, false, 0, 0); g.viewport(0, 0, cv.width, cv.height); g.uniform2f(g.getUniformLocation(pr, "R"), cv.width, cv.height);
    g.enable(g.SCISSOR_TEST); for (let y = 0; y < cv.height; y += 200) { g.scissor(0, y, cv.width, 200); g.drawArrays(g.TRIANGLES, 0, 3); g.finish(); } continueRender(h);
  }, [h]);
  return <AbsoluteFill><canvas ref={ref} width={1800} height={2400} style={{ width: 1800, height: 2400 }} /></AbsoluteFill>;
};
