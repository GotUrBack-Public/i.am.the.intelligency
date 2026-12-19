// HUD of The Intelligence: a mechanical red eye with iris blades, a voice
// spectrum ring and six module nodes that light up with live app events.
const canvas=document.querySelector('canvas'), g=canvas.getContext('2d')
const parts=[
 ['core','Planung','#ff3b2f'],['voice','Sprache','#ff6a3d'],['memory','Gedächtnis','#ff9a4a'],
 ['research','Recherche','#ff4f6a'],['code','Code','#ffb35c'],['tool','Werkzeuge','#ff2a1a']
]
const {sin,cos,PI,abs,min,max}=Math, tau=2*PI
let seed=741
function random(){seed=(1664525*seed+1013904223)>>>0;return seed/4294967296}
const dust=Array.from({length:420},()=>[random(),random(),random()])
let files={knowledge:[],drafts:[]}, model='Qwen', level=0, active='', leaf='', tools=[]
let spectrum=null, articulation=0, mouth=0
const hits=new Map(), locations=[]
function updateTree(tree){
 files={knowledge:tree.knowledge.slice(0,3),drafts:tree.drafts.slice(0,3)}
 model=tree.model
}
function signal(id,name){
 active=id
 leaf=name.split(' · ')[0]
 if(id==='voice'){
  if(name.startsWith('Mikrofon'))leaf='Mikrofon'
  else if(name.startsWith('Piper'))leaf='Piper'
  else if(name!=='Whisper')leaf='Ausgabe'
 }
 if(name.startsWith('Skills'))leaf='Skills'
 if(id==='tool')tools=[leaf,...tools.filter(t=>t!==leaf)].slice(0,4)
 if(id==='core'||(id==='code'&&!name.endsWith('.txt')&&!name.startsWith('Skills')))if(name!=='System')model=name
 const dir=name.endsWith('.json')?'knowledge':name.endsWith('.py.txt')?'drafts':null
 if(dir)files[dir]=[name,...files[dir].filter(f=>f!==name)].slice(0,3)
 if(id)hits.set(id+'/'+leaf,{at:performance.now(),failed:name.includes('nicht verfügbar')})
 const event=document.querySelector('#event')
 if(event)event.textContent=(dir?'data/'+dir+'/':'')+name
 if(typeof logEvent==='function')logEvent(id,name)
}
function branches(id){
 switch(id){
 case 'voice':return ['Audio',['Mikrofon','Whisper','Piper','Ausgabe']]
 case 'memory':return ['knowledge/',['memory.db',...files.knowledge]]
 case 'research':return ['Websuche',['duckduckgo','bing','Wikipedia','Browser']]
 case 'code':return ['drafts/',[model,'Skills',...files.drafts]]
 case 'tool':return ['Werkzeuge',tools.length?tools:['bereit']]
 case 'core':return ['Modell',[model]]
 }
}
// Kept for the voice player: share of high against low frequencies, -1 … 1.
function lipShape(data,sampleRate){
 const step=sampleRate/(2*data.length)
 let low=0, high=0
 for(let i=1;i<data.length && i*step<3600;i++){
  const f=i*step
  if(f<120)continue
  if(f<950)low+=data[i]**2
  else high+=data[i]**2
 }
 return max(-1,min(1,(high-low*2)/(high+low*2+1)))
}
function nextMouth(previous,playing,volume){
 if(!playing||volume<.025)return 0
 return previous*.38+min(1,volume*1.8)*.62
}
const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches
let zoom=1
canvas.onwheel=e=>{e.preventDefault();zoom=max(.75,min(1.3,zoom-e.deltaY*.001))}
canvas.ondblclick=()=>{zoom=1}
canvas.onpointermove=e=>{
 const hit=locations.find(([x,y])=>Math.hypot(e.offsetX-x,e.offsetY-y)<18)
 canvas.title=hit?hit[2]:''
}
function glow(x,y,r,color,strength){
 const fill=g.createRadialGradient(x,y,0,x,y,r)
 fill.addColorStop(0,color);fill.addColorStop(1,'transparent')
 g.globalAlpha=strength;g.fillStyle=fill;g.beginPath();g.arc(x,y,r,0,tau);g.fill()
}
function arc(x,y,r,a,b,width,color,alpha){
 g.globalAlpha=alpha;g.strokeStyle=color;g.lineWidth=width
 g.beginPath();g.arc(x,y,r,a,b);g.stroke()
}
function label(text,x,y,size,color,align='center',alpha=1,maxWidth=260){
 g.globalAlpha=alpha;g.fillStyle=color;g.textAlign=align;g.textBaseline='middle'
 g.font=size+'px "JetBrains Mono",ui-monospace,monospace';g.fillText(text,x,y,maxWidth)
}
function heat(id,key,t){
 if(active===id&&(key===undefined||key===leaf))return 1
 if(key===undefined){
  let best=0
  for(const [k,v] of hits)if(k.startsWith(id+'/'))best=max(best,1-(t-v.at)/2200)
  return max(0,best)
 }
 const hit=hits.get(id+'/'+key)
 return hit?max(0,1-(t-hit.at)/2200):0
}
function mode(){
 if(active==='voice'&&leaf==='Mikrofon')return 'listen'
 if(active==='voice'&&leaf==='Ausgabe')return 'speak'
 if(active&&active!=='voice')return 'think'
 return 'idle'
}
let iris=.55
function drawEye(cx,cy,R,t){
 const state=mode(), time=reduced?0:t
 mouth=nextMouth(mouth,state==='speak'&&!reduced,level)
 const target={idle:.52+.03*sin(time*.0012),listen:.32,think:.42+.05*sin(time*.006),speak:.5+.3*mouth}[state]
 iris+=(target-iris)*.18
 // outer glow and housing
 glow(cx,cy,R*2.1,'#ff1a0a',.10+.12*mouth+(state==='think'?.06:0))
 const shell=g.createRadialGradient(cx-R*.25,cy-R*.3,R*.2,cx,cy,R*1.05)
 shell.addColorStop(0,'#2a2a2e');shell.addColorStop(.7,'#111114');shell.addColorStop(1,'#050506')
 g.globalAlpha=1;g.fillStyle=shell;g.beginPath();g.arc(cx,cy,R*1.02,0,tau);g.fill()
 arc(cx,cy,R*1.02,0,tau,2,'#3a3a40',1)
 arc(cx,cy,R*.93,0,tau,1,'#55252a',.8)
 // bolts on the housing
 for(let i=0;i<12;i++){
  const a=i*tau/12+.13
  g.globalAlpha=.7;g.fillStyle='#4b4b52';g.beginPath();g.arc(cx+cos(a)*R*.975,cy+sin(a)*R*.975,R*.014,0,tau);g.fill()
 }
 // lens chamber
 const lens=g.createRadialGradient(cx,cy,0,cx,cy,R*.86)
 lens.addColorStop(0,'#2b0303');lens.addColorStop(.6,'#120102');lens.addColorStop(1,'#020000')
 g.globalAlpha=1;g.fillStyle=lens;g.beginPath();g.arc(cx,cy,R*.86,0,tau);g.fill()
 // red core
 const coreR=R*.86*iris, flicker=reduced?1:.93+.07*sin(t*.05)*sin(t*.013)
 glow(cx,cy,coreR*2.4,'#ff2010',.55*flicker+.35*mouth)
 const core=g.createRadialGradient(cx,cy,0,cx,cy,coreR)
 core.addColorStop(0,'#fff4dc');core.addColorStop(.12,'#ffd27a');core.addColorStop(.3,'#ff3a12')
 core.addColorStop(.75,'#a80c06');core.addColorStop(1,'#300202')
 g.globalAlpha=1;g.fillStyle=core;g.beginPath();g.arc(cx,cy,coreR,0,tau);g.fill()
 // iris blades: eight overlapping plates around the aperture
 const blades=8, spin=time*.00008+(1-iris)*1.4
 for(let i=0;i<blades;i++){
  const a=spin+i*tau/blades, a2=a+tau/blades*1.35
  const inner=coreR, outer=R*.86
  g.beginPath()
  g.moveTo(cx+cos(a)*inner,cy+sin(a)*inner)
  g.lineTo(cx+cos(a)*outer,cy+sin(a)*outer)
  g.arc(cx,cy,outer,a,a2)
  g.lineTo(cx+cos(a2-.25)*inner*1.05,cy+sin(a2-.25)*inner*1.05)
  g.closePath()
  const plate=g.createLinearGradient(cx+cos(a)*outer,cy+sin(a)*outer,cx+cos(a2)*inner,cy+sin(a2)*inner)
  plate.addColorStop(0,'#1d1d21');plate.addColorStop(1,'#3a3a41')
  g.globalAlpha=.94;g.fillStyle=plate;g.fill()
  g.globalAlpha=.55;g.strokeStyle='#6b2b2b';g.lineWidth=1;g.stroke()
 }
 // inner aperture rim
 arc(cx,cy,coreR,0,tau,2,'#ff5a2a',.85)
 // listening scan line
 if(state==='listen'&&!reduced){
  const a=t*.004
  g.globalAlpha=.75;g.strokeStyle='#ff5a3a';g.lineWidth=2
  g.beginPath();g.moveTo(cx,cy);g.lineTo(cx+cos(a)*R*.86,cy+sin(a)*R*.86);g.stroke()
 }
 // glass reflections
 g.globalAlpha=.18;g.fillStyle='#ffffff'
 g.beginPath();g.ellipse(cx-R*.3,cy-R*.36,R*.26,R*.11,-.6,0,tau);g.fill()
 g.globalAlpha=.08;g.beginPath();g.ellipse(cx+R*.36,cy+R*.4,R*.12,R*.05,-.6,0,tau);g.fill()
}
function drawRings(cx,cy,R,t){
 const time=reduced?0:t, state=mode()
 // spectrum ring: live voice output, microphone level otherwise
 const bars=120
 for(let i=0;i<bars;i++){
  const a=i*tau/bars-PI/2
  let v
  if(spectrum&&state==='speak'){const k=Math.floor((i<bars/2?i:bars-i)/(bars/2)*spectrum.length*.45);v=spectrum[k]/255}
  else v=state==='listen'?level*(.4+.6*abs(sin(i*1.7+t*.01))):.04+.03*sin(i*.5+time*.002)
  const r1=R*1.12, r2=r1+R*(.04+.42*v)
  g.globalAlpha=.35+.6*v;g.strokeStyle=v>.55?'#ffd08a':'#ff3a22';g.lineWidth=2
  g.beginPath();g.moveTo(cx+cos(a)*r1,cy+sin(a)*r1);g.lineTo(cx+cos(a)*r2,cy+sin(a)*r2);g.stroke()
 }
 // rotating HUD segments
 const speed=state==='think'?.0011:.00018
 for(const [r,count,width,alpha,dir] of [[1.68,6,2,.55,1],[1.8,24,1,.35,-1],[2.02,3,3,.3,1]]){
  for(let i=0;i<count;i++){
   const a=dir*time*speed+i*tau/count
   arc(cx,cy,R*r,a,a+tau/count*.62,width,'#ff3a22',alpha)
  }
 }
 // tick ring with degree marks
 for(let i=0;i<180;i++){
  const a=i*tau/180, k=i%15===0?1.94:i%5===0?1.91:1.895
  g.globalAlpha=i%15===0?.7:.22;g.strokeStyle='#ff6a4a';g.lineWidth=1
  g.beginPath();g.moveTo(cx+cos(a)*R*1.88,cy+sin(a)*R*1.88);g.lineTo(cx+cos(a)*R*k,cy+sin(a)*R*k);g.stroke()
 }
 for(let i=0;i<12;i++){
  const a=i*tau/12-PI/2
  label(String(i*30).padStart(3,'0'),cx+cos(a)*R*2.1,cy+sin(a)*R*2.1,9,'#ff7a5a','center',.45)
 }
 // thinking sweep
 if(state==='think'&&!reduced){
  const a=t*.003
  arc(cx,cy,R*1.5,a,a+.9,3,'#ffb35c',.8)
  arc(cx,cy,R*1.5,a+PI,a+PI+.9,3,'#ffb35c',.8)
 }
}
function drawNode(x,y,id,title,color,items,t,side,R){
 const power=heat(id,undefined,t)
 // hexagon
 const s=R*.17
 g.beginPath()
 for(let i=0;i<6;i++){const a=i*tau/6+PI/6;g[i?'lineTo':'moveTo'](x+cos(a)*s,y+sin(a)*s)}
 g.closePath()
 g.globalAlpha=.85;g.fillStyle='#0d0405';g.fill()
 g.globalAlpha=.4+.6*power;g.strokeStyle=color;g.lineWidth=1.5+power*1.5;g.stroke()
 if(power)glow(x,y,s*2.4,color,.5*power)
 g.globalAlpha=.6+.4*power;g.fillStyle=color;g.beginPath();g.arc(x,y,s*.22+power*s*.12,0,tau);g.fill()
 label(title.toUpperCase(),x,y-s-11,11,color,'center',.75+.25*power)
 const align=side<0?'right':'left', tx=x+side*(s+12)
 items.slice(0,4).forEach((name,j)=>{
  const key=heat(id,name,t), error=hits.get(id+'/'+name)?.failed
  const text=name.length>22?name.slice(0,9)+'…'+name.slice(-9):name
  const ty=y-15+j*14
  label((error?'✕ ':key?'▶ ':'· ')+text,tx,ty,10,error?'#ff7860':key?'#ffe0c0':'#b08a86',align,key?1:.7,180)
  locations.push([tx+side*40,ty,name])
 })
}
let last=-100
function frame(t){
 requestAnimationFrame(frame)
 if(t-last<(active?30:48))return
 last=t
 const w=canvas.clientWidth,h=canvas.clientHeight,d=min(devicePixelRatio,2)
 if(w<10||h<10)return
 if(canvas.width!==Math.round(w*d)||canvas.height!==Math.round(h*d)){
  canvas.width=Math.round(w*d);canvas.height=Math.round(h*d)
 }
 g.setTransform(d,0,0,d,0,0);g.clearRect(0,0,w,h)
 locations.length=0
 const tall=w/h<1.25, cx=w/2, cy=h*.5
 const R=min(w*(tall?.15:.105),h*.17)*zoom
 // background: grid, dust, scan line
 g.globalAlpha=.05;g.strokeStyle='#ff3a22';g.lineWidth=1
 for(let x=(cx%48);x<w;x+=48){g.beginPath();g.moveTo(x,0);g.lineTo(x,h);g.stroke()}
 for(let y=(cy%48);y<h;y+=48){g.beginPath();g.moveTo(0,y);g.lineTo(w,y);g.stroke()}
 for(const [x,y,z] of dust){g.globalAlpha=z*.35;g.fillStyle='#ff8a6a';g.fillRect(x*w,y*h,z*1.4,z*1.4)}
 if(!reduced){
  const y=(t*.06)%(h+80)-40
  const sweep=g.createLinearGradient(0,y-40,0,y+40)
  sweep.addColorStop(0,'transparent');sweep.addColorStop(.5,'#ff2a1a');sweep.addColorStop(1,'transparent')
  g.globalAlpha=.05;g.fillStyle=sweep;g.fillRect(0,y-40,w,80)
 }
 for(const [key,value] of hits)if(t-value.at>2200)hits.delete(key)
 // module nodes on an ellipse around the eye
 const rx=tall?w*.36:min(w*.33,R*4.2), ry=tall?h*.34:R*2.55
 parts.forEach(([id,title,color],i)=>{
  const a=-PI/2+i*tau/parts.length
  const x=cx+cos(a)*rx, y=cy+sin(a)*ry, side=cos(a)<-.01?-1:1
  const power=heat(id,undefined,t)
  // conduit from the eye to the node, with a travelling pulse
  const ex=cx+cos(a)*R*2.05, ey=cy+sin(a)*R*2.05
  g.globalAlpha=.18+.5*power;g.strokeStyle=color;g.lineWidth=1+power
  g.beginPath();g.moveTo(ex,ey);g.lineTo(x,y);g.stroke()
  if(power&&!reduced){
   const k=(t*.0016+i*.17)%1
   glow(ex+(x-ex)*k,ey+(y-ey)*k,10,color,power)
  }
  drawNode(x,y,id,title,color,branches(id)[1],t,side,R)
 })
 drawRings(cx,cy,R,t)
 drawEye(cx,cy,R,t)
}
requestAnimationFrame(frame)
