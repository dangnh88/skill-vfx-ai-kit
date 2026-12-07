// Orthographic instrument. X points right, Y down and positive Z toward the viewer.
// All motion is a function of absolute time, including the disassembly and dust.
const TAU=Math.PI*2, {sin,cos,abs,pow}=Math, X=560, Y=150, G=377, flat=.369;
const clamp=v=>Math.max(0,Math.min(1,v)), lerp=(a,b,p)=>a+(b-a)*p;
const ramp=(a,b,t)=>clamp((t-a)/(b-a));
function smooth(a,b,t){const u=ramp(a,b,t);return u*u*(3-2*u)}
const pulse=(t,m,w)=>Math.exp(-(((t-m)/w)**2));
const hash=i=>{const v=sin(i*732.41+42.3)*43758.5453;return v-Math.floor(v)};
const point=(x,y,r,a,k=1)=>[x+r*cos(a),y+r*sin(a)*k];
function path(c,p,fill,stroke,width=1,close=true){
 c.beginPath();c.moveTo(...p[0]);for(let i=1;i<p.length;i++)c.lineTo(...p[i]);
 if(close)c.closePath();
 if(fill){c.fillStyle=fill;c.fill()}
 if(stroke){c.lineWidth=width;c.strokeStyle=stroke;c.stroke()}
}
const line=(c,a,b,col,w)=>path(c,[a,b],null,col,w,false);
function arc(c,x,y,rx,ry,a,b,col,w){
 c.beginPath();c.ellipse(x,y,rx,ry,0,a,b);c.strokeStyle=col;c.lineWidth=w;c.stroke();
}
function glow(c,x,y,w,h,rgb,a){
 if(a<=0||w<=0||h<=0)return;
 c.save();c.translate(x,y);c.scale(w,h);c.globalCompositeOperation='lighter';
 const g=c.createRadialGradient(0,0,0,0,0,1);
 for(const [r,k] of [[0,1],[.13,.75],[.36,.31],[.68,.07],[1,0]])g.addColorStop(r,'rgba('+rgb+','+clamp(a*k)+')');
 c.fillStyle=g;c.fillRect(-1,-1,2,2);c.restore();
}
function star(c,x,y,r,angle=0,aspect=1,bright=1){
 if(r<=0)return;
 glow(c,x,y,r*2.1,r*2.1,'49,84,255',.53*bright);
 glow(c,x,y,r*.65,r*.65,'150,180,255',.88*bright);
 const p=[];for(let i=0;i<16;i++)p.push(point(x,y,r*(i%2?.105:i%4?.54:1),angle+i*TAU/16,aspect));
 path(c,p,'#e1edff','#acc9ff',Math.min(.8,r*.03));
 for(let i=0;i<8&&r>11;i++){
  const a=angle+i*TAU/8;
  path(c,[[x,y],p[2*i],point(x,y,r*.1,a+.42,aspect)],'#739aff');
 }
 glow(c,x,y,r*.34,r*.34,'255,247,255',bright);
}
function sprite(c,img,x,y,w,h,angle=0){
 c.save();c.translate(x,y);c.rotate(angle);c.drawImage(img,-w/2,-h/2,w,h);c.restore();
}
function alpha(c,a,fn){if(a<=0)return;c.save();c.globalAlpha*=clamp(a);fn();c.restore()}

// Hand-placed constellations leave space for the eight long points of the rose.
const sky=[
 [[-186,-3],[-171,-29],[-141,-10],[-118,-47],[-136,-75],[-100,-58]],
 [[102,21],[145,11],[137,42],[163,48],[179,11],[166,-14],[193,-29]],
 [[-58,-81],[-37,-63],[-14,-83],[9,-59]],
];
const ground=[
 [[-237,-8],[-224,-24],[-190,-20],[-154,-15],[-166,-32],[-177,-48],[-143,-69],[-104,-78]],
 [[-211,23],[-189,35],[-167,57],[-128,65],[-105,41],[-86,34]],
 [[76,-62],[103,-82],[135,-73],[156,-53],[192,-43],[190,-13],[151,-23]],
 [[92,20],[118,44],[148,35],[184,29],[201,44]],
 [[-61,-84],[-33,-94],[2,-82],[28,-89],[48,-75]]
];
function constellation(c,pts,x,y,t,start,span,end,delay,intensity,flash=0){
 const a=(1-smooth(end-.24,end,t))*intensity;
 alpha(c,a,()=>{
  for(let j=0;j<pts.length;j++){
   const on=start+span*j/pts.length, v=smooth(on,on+.075,t);
   if(!v)continue;
   const [u,w]=pts[j],xx=x+u,yy=y+w;
   const spread=y===G?pulse(t,1.76+Math.hypot(u,w/flat)*.00056,.065):0;
   if(j){
    const [px,py]=pts[j-1],q=smooth(on+.012,on+.115,t);
    line(c,[x+px,y+py],[x+lerp(px,u,q),y+lerp(py,w,q)],'#7098ff',.85+flash*.55);
    line(c,[x+px,y+py],[x+lerp(px,u,q),y+lerp(py,w,q)],'#ecf2ff',.29);
    if(spread>.01)alpha(c,spread,()=>line(c,[x+px,y+py],[xx,yy],'#dcefff',1.23));
   }
   star(c,xx,yy,v*(3.7+2.3*hash(j+delay)+1.2*sin(7*t+j)+4*flash+3*spread+4*pulse(t,on+.06,.04)),.16*sin(j),1.1);
  }
 });
}
function compass(c,r,light){
 // The halves of each point catch different light, like a folded silver inlay.
 for(let i=0;i<8;i++){
  const a=i*TAU/8,len=r*(i%2?.90:1),P=(l,b=0)=>point(0,0,l,a+b);
  const tip=P(len),L=P(r*.235,-TAU/16),R=P(r*.235,TAU/16);
  path(c,[L,tip,R,[0,0]],'#354c9980','#ffe0a6',2.15);
  path(c,[[0,0],tip,R],light?'#7694df87':'#757f9e6b');
  path(c,[P(r*.09),P(len*.91),P(r*.255,.245)],null,'#ffe0a5',1.5);
  line(c,[0,0],tip,'#eef2ff',1);
  for(let j=0;j<7;j++){
   const u=.24+j*.06;
   line(c,P(len*u,.013),P(len*u+4,.036),'#ffdc97',.9);
  }
 }
}
function chart(c,t,k){
 const rise=smooth(.02,.50,t),hit=smooth(k.contact,k.contact+.18,t),fall=1-smooth(2.49,2.99,t);
 const lit=hit*(1-smooth(2.16,2.51,t)),flash=pulse(t,k.contact+.04,.068);
 if(t<=0||t>=k.end)return;
 glow(c,X,G,420,189,'35,55,157',rise*fall*(.23+.38*lit));
 glow(c,X,G,268,110,'58,85,255',.62*lit+.21*flash);
 alpha(c,rise*fall*(.68+.32*lit),()=>{
  c.save();c.translate(X,G);c.scale(1,flat);
  const sweep=TAU*smooth(.08,.59,t);
  for(const [r,w] of [[295,1.85],[269,1.6],[267,.6]]){
   const rim=Array.from({length:257},(_,n)=>point(0,0,r,-Math.PI/2+sweep*n/256));
   path(c,rim,null,'#ffd495',w,false);
  }
  for(let i=0;i<160;i++){
   const a=i*TAU/160-Math.PI/2;if(i*TAU/160>sweep)break;
   if(i%20===0){
    const p=point(0,0,282,a);
    const shape=Array.from({length:8},(_,j)=>point(...p,j%2?7:j%4?23:36,a+j*TAU/8));
    path(c,shape,'#282c49','#ffe0a6',2.25);
    for(let j=0;j<4;j++)line(c,p,shape[j*2],'#ffda99',1.55);
   }else if(i%20===10){
    const p=point(0,0,282,a);
    arc(c,...p,5,5,0,TAU,'#ffdb96',1.1);
    line(c,point(0,0,273,a),point(0,0,291,a),'#ffdb96',1);
    line(c,point(0,0,278,a-.017),point(0,0,278,a+.017),'#ffdb96',1);
   }else{
    line(c,point(0,0,294,a),point(0,0,i%5?290:283,a),'#ffcf89',1.3);
    const [x,y]=point(0,0,269,a);c.fillStyle='#fff0c3';c.fillRect(x-1.2,y-1.8,2.4,3.6);
   }
  }
  alpha(c,.32*(1-lit),()=>compass(c,178,false));
  c.restore();
 });
 ground.forEach((pts,i)=>constellation(c,pts,X,G,t,.012+i*.041,.29,2.98-i*.071,i*9,.96-.53*smooth(.54,.95,t)+.54*lit,lit*pulse(t,1.84+i*.019,.085)));
 alpha(c,hit*(1-smooth(2.19,2.69,t)),()=>{
  c.save();c.translate(X,G);c.scale(1,.46);compass(c,186*(.1+.9*(1-(1-hit)**3)),true);c.restore();
 });
 // Tangential streaks travel in a thin expanding oblique wave around the impact.
 const wave=smooth(k.contact,2.13,t);
 alpha(c,smooth(k.contact,1.82,t)*(1-smooth(2.02,2.4,t)),()=>{
  const radius=151+222*(1-(1-wave)**3.2);
  c.save();c.globalCompositeOperation='lighter';
  for(let j=0;j<30;j++){
   const a=TAU*hash(j+51)+t*.8,r=radius+38*(hash(j+141)-.5);
   const ribbon=[];
   for(let n=0;n<=25;n++){
    const f=n/25,b=a+f*(.2+.74*hash(j+83)),v=r+3*sin(8*b+j);
    const xy=point(X,G-29,v,b,.34);
    ribbon.push([xy[0],xy[1]-f*(8+8*sin(j))]);
   }
   path(c,ribbon.concat(ribbon.map(([x,y],n)=>[x,y+sin(Math.PI*n/25)*(2+7*hash(j+22))]).reverse()),'#4866f524');
   path(c,ribbon,null,'#779aff27',.68,false);
  }
  c.restore();
  for(let j=0;j<46;j++){
   const a=TAU*hash(j+11)+t*(.6+hash(j)),r=radius+20*(hash(j+41)-.5);
   const span=.07+.46*hash(j+362);
   arc(c,X,G-9,r,r*.35,a,a+span,'#537cff26',1+hash(j+44)*4);
   const p=point(X,G-9,r,a+span,.35);glow(c,...p,24,10,'33,73,254',.21);
   star(c,...p,1+hash(j)*2.5);
  }
 });
 if(t>k.contact){
  const f=smooth(k.contact,k.contact+.055,t)*(1-smooth(2.12,2.44,t));
  alpha(c,f,()=>{
   glow(c,X,G,135,67,'56,91,255',.55);
   glow(c,X,G,64,33,'125,162,255',.51);
   star(c,X,G,32+34*flash,0,.85,.78);
   glow(c,X,G,19,13,'255,238,255',1);
  });
 }
}

// A ring has a rectangular section. Its radial face and axial wall are projected
// separately. Sorting short sections by camera depth lets all three hoops interleave.
const bands=[
 {radius:254,width:36,thick:13,roll:-.035,tilt:.415,turn:3.12,tiles:9,parts:8},
 {radius:161,width:8,thick:27,roll:-.29,tilt:.285,turn:-4.9,tiles:6,parts:6},
 {radius:109,width:13,thick:10,roll:-1.42,tilt:.56,turn:5.57,tiles:8,parts:4}
];
const add=(a,b,f=1)=>a.map((v,i)=>v+f*b[i]);
const mul=(a,f)=>a.map(v=>v*f);
const sub=(a,b)=>add(a,b,-1);
const mid=(a,b)=>mul(add(a,b),.5);
const rgb=(l)=>'rgb('+[249,178,85].map((n,i)=>Math.min(255,Math.round(n*l+([5,6,14][i])))).join(',')+')';
function axes(roll,tilt){
 const u=[cos(roll),sin(roll),0],s=Math.sqrt(1-tilt*tilt);
 return [u,[-u[1]*tilt,u[0]*tilt,s],[u[1]*s,-u[0]*s,tilt]];
}
function bandPose(i,t,k){
 const b=bands[i],on=smooth(.13+i*.13,.98+i*.09,t),align=smooth(1.23,k.lock,t);
 const finish=smooth(k.fade,2.90,t),u=1-align;
 // A constant spin transitions into a short final snap, followed by a true hold.
 const run=ramp(.16,k.lock,t),angle=b.turn*(1-run)+u*[.49,-.70,.79][i];
 const roll=b.roll+u*[.10*sin(5*t),.76*sin(5.4*t),1.26*sin(4.8*t)][i]+finish*[.1,-.32,.35][i];
 const tilt=b.tilt+u*[.078*sin(t*5.2),.29*sin(6*t),.39*cos(5*t)][i];
 const scale=(.67+.33*on)*(i===0?(.87+.13*align):1);
 return {basis:axes(roll,tilt),angle,scale,finish,align,on};
}
function metal(c,tex,a,b,d,e,u,du,light,pattern){
 const A=mid(a,d),B=mid(b,e),v=sub(B,A),w=sub(mid(d,e),mid(a,b));
 const area=abs(v[0]*w[1]-v[1]*w[0]);
 if(area<.005)return;
 const poly=[a,b,e,d].map(p=>p.slice(0,2));
 const base=rgb((pattern?.46:.36)*light);
 path(c,poly,base,base,.8);
 if(pattern){
  c.save();
  // Map one narrow slice of the engraved stock to the local tangent and width.
  const h=tex.height,W=tex.width;
  c.transform(v[0],v[1],w[0],w[1],A[0]-.5*w[0],A[1]-.5*w[1]);
  c.drawImage(tex,Math.min(W-du*W,Math.max(0,u*W)),0,du*W,h,-.045,0,1.09,1);
  c.restore();
 }
 if(pattern&&light>1)path(c,poly,'rgba(255,199,111,'+Math.min(.55,(light-1)*.48)+')');
 else if(pattern)path(c,poly,'rgba(15,12,33,'+Math.min(.8,(1-light)*.86)+')');
 const edge=rgb(.54+light*.63);
 line(c,poly[0],poly[1],edge,pattern?1.03:.62);
 line(c,poly[2],poly[3],rgb(.42+light*.52),pattern?.86:.5);
 if(pattern){
  line(c,mid2(a,d,.105),mid2(b,e,.105),rgb(.42+light*.64),.45);
  line(c,mid2(a,d,.90),mid2(b,e,.90),rgb(.52+light*.51),.42);
 }else{
  line(c,mid2(a,d,.17),mid2(b,e,.17),rgb(.22*light),1.35);
  line(c,mid2(a,d,.80),mid2(b,e,.80),rgb(.65*light),.65);
 }
}
function mid2(a,b,f){return [lerp(a[0],b[0],f),lerp(a[1],b[1],f)]}
function pieces(queue,tex,t,k,i){
 const b=bands[i],{basis:[U,V,N],angle,scale,finish,align}=bandPose(i,t,k);
 const radial=a=>add(mul(U,cos(a)),V,sin(a));
 const r=b.radius*scale,half=b.width*scale/2,h=b.thick*scale/2;
 const gap=i===0?.27+.19*align:i===1?.012:.015;
 for(let j=0;j<b.parts;j++){
  const seed=31*i+j,sector=TAU/b.parts;
  const start=.08+i*.135+hash(seed+2)*.26;
  const build=smooth(start,start+.62,t),loss=smooth(k.fade+.025*hash(seed),2.57+.32*hash(seed+1),t);
  const opacity=smooth(start,start+.20,t)*(1-loss);
  if(!opacity&&t<k.fade)continue;
  const cut=j=>i===0?(j===2||j===6?gap:0):(j===b.parts/2||j===0?gap:0);
  const base=angle+(i===0?.012:i===1?.55:0);
  const joint=n=>base+n*sector+(i===0&&n===6?.23:0);
  const lo=joint(j)+cut(j),hi=joint(j+1)-cut((j+1)%b.parts);
  const center=(lo+hi)/2,span=(hi-lo)*(.18+.82*build)*(1-.59*loss);
  const rot=(1-build)*(.33*hash(seed)-.16)+finish*(hash(seed+4)-.5)*.63;
  const a0=center-span/2+rot,a1=center+span/2+rot;
  const offset=add([X,Y+(1-build)*(22+16*i)-finish*(18+25*hash(seed)),0],
    radial(center),(.7+hash(seed))*(finish*35+(1-build)*34));
  const pos=(a,dr=0,dn=0)=>add(add(offset,radial(a),r+dr),N,dn);
  // Let the upper arcs drift sideways once they approach the top of the stage.
  // Move each entire arc, including its jewel, to preserve the metal's shape.
  if(finish>0){
   let top=Infinity;
   for(let n=0;n<=16;n++){
    const a=lerp(a0,a1,n/16);
    top=Math.min(top,pos(a)[1]-half*abs(radial(a)[1])-h*abs(N[1]));
   }
   const lift=Math.max(0,16-top);
   offset[1]+=lift;
   offset[0]+=lift*.26*Math.sign(offset[0]-X);
  }
  const count=Math.max(3,Math.ceil(span*r/5.2));
  const du=span*b.tiles/(TAU*count);
  for(let m=0;opacity&&m<count;m++){
   const a=lerp(a0,a1,m/count),z=lerp(a0,a1,(m+1)/count),v=(a+z)/2;
   const R=radial(v),side=R[2]>=0?1:-1;
   const light=.68+.17*cos(3*v+i)+.76*pow(abs(cos(v*2.5-.7+i+.2*sin(4*t))),16)+.23*pow(abs(cos(6*v)),20)+.25*pulse(t,k.lock,.037);
   const u=((a-angle)*b.tiles/TAU+32)%1;
   const A=pos(a,-half,h),B=pos(z,-half,h),D=pos(a,half,h),E=pos(z,half,h);
   const L=side>0?D:A,H=side>0?E:B;
   const P=pos(a,side*half,-h),Q=pos(z,side*half,-h);
   queue.push([pos(v)[2],c=>alpha(c,opacity,()=>{
    metal(c,tex['astral-brass'],L,H,P,Q,u,du,light*(i===1?1:.67),i===1);
    metal(c,tex['astral-brass'],A,B,D,E,u,du,light*(i===1?.86:1.19),i!==1);
   })]);
  }
  for(const [a,sign] of [[a0,-1],[a1,1]]){
   if(build===1&&loss===0&&!cut(sign<0?j:(j+1)%b.parts))continue;
   if(sign*cos(a)<0)continue;
   const corners=[pos(a,-half,h),pos(a,half,h),pos(a,half,-h),pos(a,-half,-h)];
   queue.push([pos(a)[2]+.05,c=>alpha(c,opacity,()=>path(c,corners.map(p=>p.slice(0,2)),'#745029','#ffce79',.85))]);
  }
  // Settings are attached to the same moving arc and light in sequence.
  const stones=i===0?({0:[.18],1:[.96],2:[.04],3:[.76]}[j]||[]):i===2?(j===0?[.03]:j===2?[.95]:[]):[];
  for(const f of stones){
   const a=lerp(a0,a1,f),[x,y,d]=pos(a,0,h),w=(i===0?45:31)*scale;
   const light=smooth(.56+.068*j+i*.16,.69+.068*j+i*.16,t);
   if(t>k.fade){
    // Shed glints from the last solid setting, following the separating arc.
    for(let n=0;n<15;n++){
     const age=(t-k.fade-.16*hash(seed*41+n))/.56;
     if(age<0||age>=1)continue;
     const dir=TAU*hash(n+91*seed),dist=age*(10+46*hash(n+36));
     const yy=y+dist*sin(dir)-23*age;
     queue.push([d+21,c=>alpha(c,sin(Math.PI*age)*smooth(6,23,yy),()=>
      star(c,x+dist*cos(dir),yy,1.3+2.8*hash(n+seed)))]);
    }
   }
   queue.push([d+19,c=>alpha(c,opacity*(1-loss),()=>{
    sprite(c,tex['astral-gem'],x,y,w,w*(i===0?.91:1.12),.12*sin(a));
    if(!light)path(c,[[x-w*.17,y],[x,y-w*.18],[x+w*.17,y],[x,y+w*.18]],'#191a36');
    glow(c,x,y,w*.73,w*.57,'19,58,255',light*.70);
    star(c,x-w*.095,y-w*.105,(2.4+9*pulse(t,k.lock,.052)+2*sin(t*8+j))*light);
   })]);
  }
 }
}

function lance(c,t,k){
 const q=ramp(k.release,k.contact,t),fade=smooth(k.fade,k.fade+.18,t);
 if(q<=0||fade>=1)return;
 const len=(G-Y)*q**1.65,wide=(.42+.58*q)*(1-fade),y=Y+len;
 alpha(c,1-fade,()=>{
  glow(c,X,Y+len*.5,38*wide,len*.72,'38,72,255',.89);
  glow(c,X,Y+len*.5,14*wide,len*.65,'104,160,255',.78);
  const v=(dx,f)=>[X+dx*wide,Y+f*len];
  const tip=v(0,1),root=v(0,0),left=v(-12,.38),right=v(12,.38),core=v(0,.33);
  path(c,[root,left,tip,right],'#416dff','#e0f6ff',1.35);
  for(const sign of [-1,1]){
   const blade=v(sign*8,.38);
   path(c,[root,blade,tip,v(sign*2,.36)],sign<0?'#b8d6ff':'#6895ff','#f5fcff',.73);
   path(c,[core,v(sign*25,.39),v(0,.43),v(sign*5,.39)],'#4169dd','#e7faff',1);
   path(c,[v(sign*24,.39),v(0,.39),v(0,.43)],'#acddff');
   line(c,v(sign*14,.43),v(sign*1,.98),'#aecfff',.55);
  }
  path(c,[root,v(-2,.38),tip,v(2,.38)],'#ffffff');
  star(c,X,Y+.39*len,9*wide);
  if(q<1)glow(c,X,y,13,19,'150,194,255',.95);
 });
}
function debris(c,t,k){
 // Small faceted slivers leave the ground on ballistic arcs.
 for(let i=0;i<25;i++){
  const a=hash(i+231)*TAU,born=k.contact+.13*hash(i+75),u=t-born,life=.34+.44*hash(i+14);
  if(u<0||u>=life)continue;
  const p=u/life,r=(64+185*hash(i+13))*(1-(1-p)**2);
  const x=X+r*cos(a),y=G+.3*r*sin(a)-(26+78*hash(i+2))*4*p*(1-p);
  alpha(c,(1-smooth(.46,1,p))*smooth(0,.09,p),()=>{
   glow(c,x,y,14,14,'30,55,255',.46);
   c.translate(x,y);c.rotate(Math.cos(a)*.82+u*(hash(i)-.5)*5);
   const h=2+4*hash(i+89),w=h*.4;
   path(c,[[0,-h],[w,0],[0,h],[-w,0]],'#3566ff','#d1eeff',.72);
   path(c,[[0,-h],[0,h],[-w,0]],'#9dcfff');
  });
 }
 for(let i=0;i<176;i++){
  const a=TAU*hash(i+73),late=i>92,born=late?k.fade+.24*hash(i+2):.12+1.8*hash(i+5);
  const life=late?.39+.21*hash(i+91):.36+.53*hash(i+91),p=(t-born)/life;
  if(p<=0||p>=1)continue;
  const radius=late?(i%3===0?242:146)+p*28:70+169*hash(i+3);
  const x=X+cos(a+p*.16)*radius,y=Y+sin(a+p*.16)*radius*.41+hash(i)*38-13-p*38;
  alpha(c,sin(Math.PI*p)*(late?smooth(6,23,y):1),()=>star(c,x,y,(1.1+3.2*hash(i+18))*(.85+.15*sin(t*25+i)),.18));
 }
}
function instrument(c,tex,t,k){
 if(t<=.06||t>=k.end)return;
 const lit=smooth(.43,1.14,t)*(1-smooth(k.fade,2.47,t)),snap=pulse(t,k.lock,.046);
 const charge=smooth(1.25,k.lock,t),shot=smooth(k.release,k.release+.09,t);
 const size=(24+15*smooth(.63,1.24,t)-26*charge+27*shot+2*sin(8*t))*(1-smooth(k.fade,2.39,t));
 glow(c,X,Y,227,144,'25,46,150',lit*.27);
 sky.forEach((pts,i)=>constellation(c,pts,X,Y,t,.36+i*.1,.49,2.62+.09*i,13*i,.89));
 const queue=[];
 for(let i=0;i<3;i++)pieces(queue,tex,t,k,i);
 queue.push([0,c=>alpha(c,lit,()=>{
  glow(c,X,Y,71,71,'47,83,255',.30+.19*charge);
  glow(c,X,Y,17,17,'199,231,255',.28+.67*charge*(1-shot));
  star(c,X,Y,size,0,1.12,.56);
  if(snap>.005){
   arc(c,X,Y,26+14*(1-snap),26+14*(1-snap),0,TAU,'rgba(198,225,255,'+snap*.7+')',.7);
   glow(c,X,Y,99,3,'174,198,255',snap);
  }
 })]);
 queue.sort((a,b)=>a[0]-b[0]);
 for(const [,paint] of queue)paint(c);
 lance(c,t,k);debris(c,t,k);
}
function mage(c,tex,t,k){
 const open=smooth(.02,.47,t)*(1-smooth(2.54,2.98,t));
 const light=open*(.56+.38*smooth(.5,1.42,t)),hit=pulse(t,k.contact,.085);
 const x=216+open*6,y=359-open*(14+2.3*sin(t*4));
 c.save();c.translate(120,483);c.scale(1,.24);
 const shadow=c.createRadialGradient(0,0,0,0,0,110);
 shadow.addColorStop(0,'#060716ce');shadow.addColorStop(1,'#00000000');
 c.fillStyle=shadow;c.fillRect(-111,-111,222,222);c.restore();
 glow(c,144,445,141,74,'70,95,182',open*.22+hit*.2);
 sprite(c,tex['astral-mage'],127,397,157,193);
 glow(c,100,319,32,32,'31,72,255',light);
 star(c,100,319,light*(4+3*hit));
 glow(c,206,368,42,29,'36,76,255',light*.7);
 glow(c,x,y,55,37,'78,96,255',light*.54);
 // The cover pivots around its spine. A turning leaf bridges the two paintings.
 const w=38+27*open;
 alpha(c,1-smooth(.21,.69,open),()=>sprite(c,tex['astral-cover'],x,y,41,32,-.035));
 alpha(c,smooth(.15,.65,open),()=>sprite(c,tex['astral-book'],x,y,w,34,.085));
 if(open>0&&open<1){
  const p=open*Math.PI,dx=25*cos(p),lift=17*sin(p);
  alpha(c,sin(p)**.6,()=>path(c,[[x-4,y+10],[x+dx-5,y+8-lift],[x+dx+6,y-13-lift],[x+5,y-12]],'#ffebc7','#c1945b',.7));
 }
 for(let j=0;j<8;j++){
  const p=(t*.75+j*.131)%1;
  alpha(c,open*sin(Math.PI*p),()=>star(c,x+24*sin(j*7+p),y-10-p*29,1.7));
 }
}
export function draw(ctx,tex,part,time,timing){
 ctx.imageSmoothingQuality='high';
 if(part==='mage')mage(ctx,tex,time,timing);
 else if(part==='chart')chart(ctx,time,timing);
 else if(part==='instrument')instrument(ctx,tex,time,timing);
}
