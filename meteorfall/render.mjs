// All positions are in the 960 x 540 camera plane. The leading edge is the flight pivot.
const X=491,Y=383,angle=-.605,TAU=Math.PI*2;
const {sin,cos,exp,PI}=Math;
const sat=x=>Math.max(0,Math.min(1,x)), ramp=(a,b,t)=>sat((t-a)/(b-a));
const smooth=(a,b,t)=>{const p=ramp(a,b,t);return p*p*(3-2*p)};
const out=p=>1-(1-p)**3;
function random(seed){return ()=>((seed=Math.imul(1664525,seed)+1013904223>>>0)/4294967296)}
const rand=random(1707);
const list=(n,fn)=>Array.from({length:n},(_,i)=>fn(i));
const scatter=list(540,()=>list(9,rand));
const cuts=[[457,799,317,202],[775,777,206,224],[1002,787,211,216],
 [427,1013,314,204],[766,1002,188,221],[982,1005,252,211]];
function canvas(w,h){
 const a=document.createElement('canvas');a.width=w;a.height=h;return a;
}
function poly(c,pts){c.beginPath();for(const [x,y] of pts)c.lineTo(x,y);c.closePath()}
function withLayer(c,a,fn,blend='source-over'){
 if(a<=0)return;c.save();c.globalAlpha*=sat(a);c.globalCompositeOperation=blend;fn();c.restore();
}
function halo(c,x,y,w,h,color,alpha,blend='lighter'){
 if(alpha<=0||w<=0||h<=0)return;
 withLayer(c,alpha,()=>{
  c.translate(x,y);c.scale(w,h);
  const g=c.createRadialGradient(0,0,0,0,0,1);
  g.addColorStop(0,color);g.addColorStop(.23,color+'b0');g.addColorStop(.58,color+'38');g.addColorStop(1,color+'00');
  c.fillStyle=g;c.fillRect(-1,-1,2,2);
 },blend);
}
function stroke(c,pts,col,width,closed=false){
 c.beginPath();for(const [x,y] of pts)c.lineTo(x,y);if(closed)c.closePath();
 c.strokeStyle=col;c.lineWidth=width;c.stroke();
}
function spark(c,x,y,dx,dy,w,alpha){
 if(alpha<=0)return;
 c.save();c.globalAlpha*=sat(alpha);c.globalCompositeOperation='lighter';
 stroke(c,[[x-dx,y-dy],[x,y]],'#ff4107',w*1.75);
 stroke(c,[[x-dx*.48,y-dy*.48],[x,y]],'#ffcf55',w*.8);c.restore();
}
function stone(c,atlas,i,x,y,w,h,rot,a,flip=false){
 withLayer(c,a,()=>{c.translate(x,y);c.rotate(rot);if(flip)c.scale(-1,1);
  c.drawImage(atlas,...cuts[i%6],-w/2,-h/2,w,h)});
}

// Cut a single forearm and staff at the shoulder, preserving the outline of the robe.
let rig;
function prepare(atlas){
 const arm=canvas(458,508),body=canvas(458,508);
 for(const [sheet,isArm] of [[arm,true],[body,false]]){
  const g=sheet.getContext('2d');g.drawImage(atlas,0,746,458,508,0,0,458,508);
  g.clearRect(418,247,40,261);
  g.globalCompositeOperation=isArm?'destination-in':'destination-out';
  poly(g,[[309,0],[458,0],[458,370],[321,334],[311,293],[313,247],[292,218],[283,191],[308,158]]);
  g.fill();
 }
 const rock=canvas(1120,740),g=rock.getContext('2d');
 g.drawImage(atlas,90,0,1120,740,0,0,1120,740);
 // Separate the incandescent seams from the opaque basalt for the heat ramp.
 const hot=canvas(1120,740),cool=canvas(1120,740);
 for(const [sheet,lit] of [[hot,true],[cool,false]]){
  const k=sheet.getContext('2d'),im=g.getImageData(0,0,1120,740),v=im.data;
  for(let i=0;i<v.length;i+=4){
   const heat=sat((v[i]-v[i+2]-35)/126)*sat((v[i]-65)/135);
   if(lit){v[i+3]*=heat;v[i+1]*=.72;v[i+2]*=.45}
   else {const grey=(v[i]+v[i+1]+v[i+2])*.13;for(let j=0;j<3;j++)v[i+j]=v[i+j]*(1-heat)+grey*heat}
  }
  k.putImageData(im,0,0);
 }
 return {body,arm,rock,hot,cool};
}
function mage(c,t,k){
 const raise=smooth(.02,.53,t)*(1-smooth(2.38,k.end,t));
 const swing=.46*(1-raise)-.055*sin(PI*smooth(.04,.49,t))+.09*exp(-(((t-1.68)/.064)**2));
 halo(c,107,476,112,22,'#03030a',.87,'source-over');
 halo(c,143,467,50,13,'#000000',.94,'source-over');
 c.save();c.translate(51,311);c.scale(.337,.337);
 const pivot=[295,193];
 c.save();c.translate(...pivot);c.rotate(swing);c.translate(-295,-193);
 c.drawImage(rig.arm,0,0);
 const power=raise*(.86+.12*sin(29*t));
 halo(c,416,54,106,106,'#ff4803',power*.7);
 halo(c,416,54,28,32,'#ffb22b',power);
 for(let i=0;i<14;i++){
  const [u,v,w]=scatter[i],p=(t*1.7+u)%1;
  spark(c,414+(v-.5)*69*p,56-p*90,1,5,2+w*2,power*(1-p));
 }
 c.restore();c.drawImage(rig.body,0,0);c.restore();
}
function motion(t,k){
 const d=ramp(k.dive,k.contact,t),p=.13*d+.87*d**2.65;
 const travel=312*(1-p),s=(.43+.57*p)*(.72+.28*smooth(k.summon,.93,t));
 return {x:X+travel*cos(angle),y:Y+travel*sin(angle),s,p,d};
}
function seal(c,t,k){
 const a=smooth(0,.21,t)*(1-smooth(2.16,2.91,t));
 if(!a)return;
 const draw=out(ramp(0,.55,t)),r=259;
 withLayer(c,a,()=>{
  c.translate(X,Y);c.scale(1,.335);c.lineJoin='round';
  for(const [radius,width] of [[r,2.5],[r-10,1.7],[r-38,.95]]){
   const arc=list(241,i=>[radius*sin(TAU*draw*i/240),-radius*cos(TAU*draw*i/240)]);
   stroke(c,arc,'#b4100820',width+7);
   stroke(c,arc,'#dc2514',width);
  }
  for(let i=0;i<32*draw;i++){
   c.save();c.rotate(i*TAU/32);c.translate(0,-r+5);
   if(i%4===0){
    stroke(c,[[0,-22],[5,0],[18,6],[5,10],[0,46],[-5,10],[-18,6],[-5,0]],'#ff5131',2,true);
    stroke(c,[[0,-17],[0,41]],'#ff6327',1.2);
   }else if(i%2===0)stroke(c,[[0,-7],[5,3],[0,15],[-5,3],[0,-7],[0,23]],'#ff4519',1.7);
   else stroke(c,[[0,0],[0,8]],'#ed4219',1.7);
   c.restore();
  }
  c.globalAlpha*=smooth(.1,.52,t)*(1-smooth(k.contact,k.contact+.09,t));
  c.rotate(.25*(1-smooth(0,.58,t)));
  for(const radius of [32,58]){c.beginPath();c.arc(0,0,radius,0,TAU);c.lineWidth=2;c.strokeStyle='#fa451e';c.stroke()}
  stroke(c,list(16,i=>[sin(i*PI/8)*(i%2?19:i%4?64:85),cos(i*PI/8)*(i%2?19:i%4?64:85)]),'#ff5722',3,true);
  for(let i=0;i<8;i++)stroke(c,[[0,0],[sin(i*PI/4)*67,cos(i*PI/4)*67]],'#ff5022',1.4);
 },'lighter');
 halo(c,X,Y,306,113,'#f22108',a*.16);
 halo(c,X,Y,37,13,'#ff5820',a*.68);
}
function wave(c,fire,t,k){
 const p=ramp(k.contact+.048,2.28,t);
 if(!p||p===1)return;
 const radius=38+329*(1-(1-p)**8.7),a=smooth(0,.09,p)*(1-smooth(.37,1,p));
 // Each tongue follows the tangent of the projected ring. Gaps reveal the stone floor.
 for(let i=0;i<105;i++){
  const [u,v,w,h]=scatter[i],b=TAU*(i+u*.7)/105+.13*p;
  const r=radius+(v-.5)*12,x=X+cos(b)*r,y=Y+sin(b)*r*.33;
  withLayer(c,a*(.025+w**3*.73),()=>{
   c.translate(x,y);c.rotate(Math.atan2(.33*cos(b),-sin(b)));
   c.drawImage(fire,0,0,1672,403,-7,-4,17+52*h,2+8*w);
  },'lighter');
  if(i%3===0)halo(c,x,y,34,11,'#f54406',a*.39);
 }
}
function ground(c,atlas,fire,t,k){
 if(t<=0||t>=k.end)return;
 const dt=t-k.contact,m=motion(t,k),fade=1-smooth(2.42,2.995,t);
 seal(c,t,k);
 const shadow=smooth(.55,.92,t)*(1-smooth(1.65,1.9,t));
 halo(c,X+180*(1-m.p),Y-39*(1-m.p),120+45*m.p,38+10*m.p,'#080306',shadow*.92,'source-over');
 if(t<k.contact){
  for(let i=0;i<40;i++){
   const [u,v,w,h]=scatter[i],r=55+v*188,b=u*TAU,x=X+r*cos(b),y=Y+.33*r*sin(b);
   const a=smooth(.23,.88,t),j=Math.abs(sin(t*(19+w*16)+u*10))*a*(1+m.d*5);
   stone(c,atlas,i,x,y-j,2+h*5,2+h*3,b,a*.8);
  }
  return;
 }
 const heat=1-smooth(2.06,2.96,t);
 halo(c,X,Y,236,79,'#10090b',fade,'source-over');
 halo(c,X,Y,425,177,'#ff4507',heat*(.48+.18*exp(-dt*8)));
 // Reveal the branches outward without translating the fracture lines.
 withLayer(c,heat,()=>{
  const r=26+335*out(ramp(0,.18,dt));
  c.beginPath();c.ellipse(X,Y,r,r*.41,0,0,TAU);c.clip();
  for(let j=0;j<2;j++){
   c.save();c.translate(X,Y);c.scale(1,.38);c.rotate(j*1.08);
   c.globalAlpha*=j?.62:1;
   c.drawImage(fire,914,419,758,522,-327,-217,676,456);c.restore();
  }
 },'lighter');
 wave(c,fire,t,k);
}
function slabs(c,atlas,t,k,front){
 const dt=t-k.contact,fade=1-smooth(2.42,2.995,t);
 if(dt<=0||fade<=0)return;
 // Raised slabs are foreshortened in front of the crater and remain after the blast.
 for(let i=0;i<26;i++){
  const [u,v,w,h,q]=scatter[155+i],b=(i+u*.45)*TAU/26;
  if((sin(b)>0)!==front)continue;
  const p=out(ramp(.002+q*.04,.15+h*.08,dt)),r=(33+v*109)*p;
  const x=X+r*cos(b),y=Y+r*.31*sin(b)+8,size=(31+w*52)*p;
  halo(c,x,y+5,size*.78,11,'#130709',fade*.9,'source-over');
  stone(c,atlas,i,x,y-7*p,size,size*(.44+h*.26),.17*sin(b*3)+.16*cos(b),fade*p,cos(b)<0);
 }
}

// Partition the painted rock into convex pieces. Each fragment keeps its own
// surface coordinates, follows a ballistic arc and tumbles about its centroid.
function bisect(points,a,b){
 const f=([x,y])=>(x-(a[0]+b[0])/2)*(b[0]-a[0])+(y-(a[1]+b[1])/2)*(b[1]-a[1]);
 const result=[];
 points.forEach((p,i)=>{
  const q=points[(i+1)%points.length],v=f(p),w=f(q);
  if(v<=0)result.push(p);
  if((v<0&&w>0)||(v>0&&w<0))result.push([p[0]+(q[0]-p[0])*v/(v-w),p[1]+(q[1]-p[1])*v/(v-w)]);
 });
 return result;
}
const sites=list(40,i=>[140+(i%8)*120+rand()*70,80+Math.floor(i/8)*138+rand()*65]);
const pieces=sites.map((site,i)=>{
 let polygon=[[0,0],[1120,0],[1120,740],[0,740]];
 for(const other of sites)if(site!==other&&polygon.length)polygon=bisect(polygon,site,other);
 return {site,polygon,params:scatter[260+i]};
});
function rock(c,t,k,m){
 const a=smooth(k.summon,.76,t)*(1-smooth(2.39,2.8,t));
 if(!a)return;
 const heat=smooth(.61,1.32,t);
 withLayer(c,a,()=>{
  c.translate(m.x,m.y);c.scale(m.s,m.s);
  // The bottom edge sits exactly at ground height when the leading face lands.
  c.transform(.265,.012,.015,.324,0,0);c.translate(-155,-718);
  if(t<=k.release){
   c.drawImage(rig.cool,0,0);
   withLayer(c,heat,()=>c.drawImage(rig.rock,0,0));
   withLayer(c,heat*(.14+.08*sin(t*25)),()=>c.drawImage(rig.hot,0,0),'lighter');
   return;
  }
  for(const {site:[x,y],polygon,params:[u,v,w,h,q,j]} of pieces){
   const start=Math.max(0,t-k.release-.142*(1-y/740)-.022*v);
   const age=start*smooth(0,.23,start);
   const fall=Math.sqrt(Math.max(0,714-y)*.302/824+.032)+.13*h;
   const p=sat(age/fall),spread=1-(1-p)**1.55;
   const dx=((x-570)*.61+(u-.64)*930)*spread;
   const dy=(714-y+(v-.51)*188)*p-(270+820*w)*p*(1-p);
   const bounce=sat((age-fall)/.17);
   const shrink=1-.32*smooth(0,1,p)-.67*smooth(.57+j*.2,1,age);
   withLayer(c,1-smooth(.39+q*.18,.83+j*.13,age),()=>{
    c.translate(x+dx,y+dy-85*bounce*(1-bounce));c.rotate((h-.5)*4.3*spread);
    c.scale(shrink*(.88+.12*cos(p*TAU)),shrink*(1-.37*p));c.translate(-x,-y);
    poly(c,polygon);c.clip();c.drawImage(rig.rock,0,0);
    withLayer(c,.42*(1-p),()=>c.drawImage(rig.hot,0,0),'lighter');
   });
  }
 });
}
function plume(c,atlas,fire,t,k,m){
 const power=smooth(.61,1.18,t)*(1-smooth(1.76,2.09,t));
 if(!power)return;
 c.save();c.translate(m.x,m.y);c.rotate(angle);c.scale(m.s,m.s);
 const length=(605+198*m.d)*(1-.38*smooth(1.75,2.08,t));
 halo(c,214,-13,309,115,'#ff3b02',power*.54);
 // Two turbulent streams slide through the wake along the flight axis.
 for(let j=0;j<2;j++)withLayer(c,power*(j?.53:1),()=>{
  c.translate(5+34*j,-14);if(j)c.scale(1,-1);
  const h=220+12*sin(24*t+3*j);
  c.drawImage(fire,0,0,1672,404,0,-h*.60,length*(1+.035*sin(t*31+2*j)),h);
 },'lighter');
 for(let i=0;i<121;i++){
  const [u,v,w,h,q]=scatter[310+i],p=(u+t*(.65+v))%1;
  const x=65+p*length*.86,y=-12+(w-.5)*(126+p*150)+sin(t*13+v*21)*6;
  if(i<13)stone(c,atlas,i,x,y,9+q*22,7+q*15,p*3,power*(1-p),i%2);
  else spark(c,x,y,-(2+h*17),0,.5+q*1.1,power*(1-p));
 }
 c.restore();
}
function dust(c,t,k){
 const dt=t-k.contact;
 if(dt<=.09)return;
 for(let i=0;i<85;i++){
  const [u,v,w,h,q]=scatter[70+i],p=ramp(.045+q*.09,.86+h*.46,dt);
  if(!p||p>=1)continue;
  const r=75+(105+w*154)*out(p),b=u*TAU;
  const x=X+cos(b)*r,y=Y+sin(b)*r*.32-9-p*(13+v*39);
  const a=sin(PI*p)*.32*(1-smooth(2.7,3,t));
  halo(c,x,y,(22+w*43)*(1+p),13+h*22,p<.4?'#b67349':'#806861',a,'source-over');
 }
}
function burst(c,atlas,fire,t,k){
 const dt=t-k.contact;if(dt<0)return;
 const flash=exp(-dt*17),a=1-smooth(.09,.42,dt),r=out(ramp(0,.106,dt));
 withLayer(c,a,()=>{
  const w=74+r*231,h=34+r*137;
  c.drawImage(fire,0,414,902,520,X-w*.47,Y-h*.85,w,h);
  c.globalAlpha*=.24;c.drawImage(fire,0,414,902,520,X-w*.48,Y-h*.28,w*1.13,h*.33);
 },'lighter');
 halo(c,X,Y,176,66,'#ff6a0a',.61*a+.36*flash);
 halo(c,X,Y,56+flash*28,36+flash*24,'#ffb735',a);
 halo(c,X,Y,29+flash*12,18+flash*9,'#ffffcc',a);
 halo(c,X,Y,204,3.2,'#ffcc63',flash);
 for(const [dx,dy,width,turn] of [[-96,-98,41,-1.1],[-56,-137,32,.5],[135,-51,58,.17]]){
  const p=sat(dt/.52),travel=out(p),lift=4*p*(1-p);
  stone(c,atlas,1,X+dx*travel*1.54,Y+dy*lift,width*r,width*.78*r,turn+p*2.1,1-smooth(.32,.55,dt),dx<0);
 }
 // Large slabs launch before the surface wave. The vertical velocity is
 // independent of horizontal travel, then changes sign at the apex.
 for(let i=0;i<64;i++){
  const [u,v,w,h,q,j]=scatter[190+i],big=i<10;
  const age=dt-(big?0:.025+q*.082),life=.36+w*.48;
  if(age<=0||age>life+.24)continue;
  const p=sat(age/life),side=i%2?1:-1;
  const x=X+side*(12+v*92+(100+u*158)*(1-(1-p)**1.62));
  const y=Y+(q-.55)*103*p-(big?135+j*755:90+w*622)*p*(1-p);
  const size=(big?24+h*36:4+h*15)*out(sat(age/.061));
  const alpha=1-smooth(life-.04,life+.24,age);
  stone(c,atlas,i,x,y,size,size*(.5+j*.37),side*(q*2.1-1.2+p*(1.1+v*4)),alpha,side<0);
  if(big)halo(c,x-side*size*.21,y+size*.18,size*.52,size*.4,'#ff4a08',.46*alpha*(1-p));
 }
 for(let i=0;i<310;i++){
  const [u,v,w,h,q,j,b]=scatter[i],age=dt-u*.15,life=.22+v*.75;
  if(age<0||age>life)continue;
  const p=age/life,vx=(w-.5)*(700+710*h),vy=-120-q*630;
  const x=X+vx*age*(1-.40*p),y=Y+vy*age+640*age*age+45*(j-.5);
  if(y>Y+55)continue;
  const len=.004+.017*(1-p)**3;
  spark(c,x,y,vx*len*(1-.8*p),(vy+1280*age)*len,.45+b*1.18,1-p*p);
 }
 for(let i=0;i<108;i++){
  const [u,v,w,h,q]=scatter[410+i],p=ramp(.27+u*.45,.84+h*.49,dt);
  if(!p||p===1)continue;
  const x=X+(v-.45)*(166+p*153)+8*sin(7*p+q*31),y=Y+26*(q-.5)-p*(32+w*132);
  spark(c,x,y,1,-2-h*2,1.1+q,Math.sin(PI*p));
  if(i%4===0)halo(c,x,y,7,6,'#ff3d00',sin(PI*p)*.6);
 }
}
export function draw(c,tex,part,t,k){
 c.imageSmoothingEnabled=true;c.imageSmoothingQuality='high';
 const atlas=tex['meteorfall-atlas'],fire=tex['meteorfall-fire'];
 if(!rig)rig=prepare(atlas);
 if(part==='mage')return mage(c,t,k);
 if(t<=0||t>=k.end)return;
 if(part==='ground')return ground(c,atlas,fire,t,k);
 const m=motion(t,k);
 slabs(c,atlas,t,k,false);dust(c,t,k);plume(c,atlas,fire,t,k,m);rock(c,t,k,m);burst(c,atlas,fire,t,k);slabs(c,atlas,t,k,true);
}
