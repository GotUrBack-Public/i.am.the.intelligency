const canvas=document.querySelector('canvas'), ctx=canvas.getContext('2d')
const parts=[
 ['core','Planung',0,0,'#83ffe1',1.28],
 ['voice','Sprache',-1.95,-.94,'#77caff',.82],
 ['memory','Gedächtnis',1.95,-.94,'#b3a2ff',.82],
 ['research','Recherche',-1.95,.94,'#68e4ed',.82],
 ['code','Code',1.95,.94,'#ffb78d',.82]
]
let active='', leaf='', yaw=.28, tilt=.12, zoom=1, drag=false, level=0
function signal(id,name){
 active=id; leaf=name
 document.querySelector('#event').textContent=name
}
canvas.onpointerdown=e=>{canvas.setPointerCapture(e.pointerId);drag=true}
canvas.onlostpointercapture=()=>drag=false
canvas.onpointermove=e=>{if(drag){yaw+=e.movementX*.01;tilt+=e.movementY*.01}}
canvas.onwheel=e=>{e.preventDefault();zoom=Math.min(1.65,Math.max(.65,zoom-e.deltaY*.001))}
const {sin,cos,PI}=Math
const cloud=[]
for(let side of [-1,1])for(let i=0;i<590;i++){
 const a=i*2.39996, b=Math.acos(1-2*(i+.5)/590)
 const p=sin(b)*cos(a), q=cos(b), z=sin(a)*sin(b)
 const f=1+.09*sin(13*p+3*cos(4*z))*cos(11*q+z*4)+.04*cos(22*z)
 cloud.push([side*(.35+.32*p*f),.54*q*f+.09*z,.72*z*f])
}
function line(x,y,u,v){
 ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(u,v);ctx.stroke()
}
function dot(x,y,r){
 ctx.beginPath();ctx.arc(x,y,r,0,PI*2);ctx.fill()
}
let last=-100
function frame(t){
 requestAnimationFrame(frame)
 if(t-last<32)return
 last=t
 const w=canvas.clientWidth,h=canvas.clientHeight,d=Math.min(devicePixelRatio,2)
 if(canvas.width!==Math.round(w*d)||canvas.height!==Math.round(h*d)){
  canvas.width=Math.round(w*d);canvas.height=Math.round(h*d)
 }
 ctx.setTransform(d,0,0,d,w/2,h/2);ctx.clearRect(-w/2,-h/2,w,h)
 const s=Math.min(w/7.6,h/3.95), narrow=w/h<1.38
 const spin=yaw+(matchMedia('(prefers-reduced-motion: reduce)').matches?0:t*.000095)
 ctx.textAlign='center'
 for(const [id,title,X,Y,color,size] of parts){
  const on=active===id,x=X*s,y=Y*(narrow?h*.31:s), r=s*size*zoom*(on?1.06+.04*sin(t/95)+level*.18:1)
  ctx.strokeStyle=ctx.fillStyle=color
  if(X){
   ctx.globalAlpha=on?.8:.22
   line(0,0,x,y)
   if(on){const k=t%1000/1000;dot(k*x,k*y,3)}
   for(let i=-1;i<=1;i++){
    const u=x+Math.sign(x)*s*1.04,v=y+i*.42*s
    ctx.globalAlpha=on&&i===0?1:.27
    line(x,y,u,v);dot(u,v,on&&i===0?4:2)
    for(let j of [-1,1]){
     const a=u+Math.sign(x)*.48*s,b=v+j*.14*s
     line(u,v,a,b);dot(a,b,1.6)
     if(on&&i===0){const k=t%700/700;dot(u+k*(a-u),v+k*(b-v),2.5)}
    }
   }
  }
  ctx.globalAlpha=on?.44:.17
  const glow=ctx.createRadialGradient(x,y,0,x,y,r)
  glow.addColorStop(0,color);glow.addColorStop(1,'transparent')
  ctx.fillStyle=glow;dot(x,y,r);ctx.fillStyle=color
  let prev=[]
  for(let [a,b,c] of cloud){
   const u=a*cos(spin)+c*sin(spin), z=c*cos(spin)-a*sin(spin)
   const v=b*cos(tilt)-z*sin(tilt),depth=b*sin(tilt)+z*cos(tilt)
   const scale=r/(1-depth*.24),px=x+u*scale,py=y+v*scale
   ctx.globalAlpha=Math.min(1,(.54+depth*.56)*(on?1.45:1))
   const radius=Math.max(.56,scale*.012)
   ctx.fillRect(px,py,radius,radius)
   const neighbor=prev[prev.length-34]
   if(neighbor&&Math.hypot(neighbor[0]-px,neighbor[1]-py)<r*.17){
    ctx.globalAlpha*=.34;line(px,py,...neighbor)
   }
   prev.push([px,py])
  }
  ctx.globalAlpha=1;ctx.font='13px system-ui'
  ctx.fillText(title,x,y+size*s*.64+14)
  if(on&&X&&!narrow){
   ctx.font='11px monospace';ctx.fillText(leaf.length>19?leaf.slice(0,10)+'…'+leaf.slice(-7):leaf,x+Math.sign(x)*s*1.03,y-s*.65)
  }
 }
}
requestAnimationFrame(frame)
