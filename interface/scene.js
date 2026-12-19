// Orthographic projection of paired, folded cortical surfaces.
const canvas=document.querySelector('canvas'), g=canvas.getContext('2d')
const parts=[
 ['core','Planung','#74ffdf'],['voice','Sprache','#69dcff'],
 ['memory','Gedächtnis','#bc9aff'],['research','Recherche','#64ecbb'],['code','Code','#ffb074']
]
const {sin,cos,PI,abs}=Math, tau=2*PI
let seed=741
function random(){seed=(1664525*seed+1013904223)>>>0;return seed/4294967296}
const dust=Array.from({length:1050},()=>[random(),random(),random()])
let files={knowledge:[],drafts:[]}, model='Qwen', level=0, active='', leaf=''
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
 if(id==='core'||(id==='code'&&!name.endsWith('.txt')&&!name.startsWith('Skills')))model=name
 const dir=name.endsWith('.json')?'knowledge':name.endsWith('.py.txt')?'drafts':null
 if(dir)files[dir]=[name,...files[dir].filter(f=>f!==name)].slice(0,3)
 if(id)hits.set(id+'/'+leaf,{at:performance.now(),failed:name.includes('nicht verfügbar')})
 document.querySelector('#event').textContent=(dir?'data/'+dir+'/':'')+name
}
function branches(id){
 switch(id){
 case 'voice':return ['Audio',['Mikrofon','Whisper','Piper','Ausgabe']]
 case 'memory':return ['knowledge/',['memory.db',...files.knowledge]]
 case 'research':return ['Websuche',['duckduckgo','bing','Wikipedia','Browser']]
 case 'code':return ['drafts/',[model,'Skills',...files.drafts]]
 }
}
const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches
let yaw=.09, tilt=-.95, zoom=1, drag=null
canvas.onpointerdown=e=>{canvas.setPointerCapture(e.pointerId);drag=[e.clientX,e.clientY]}
canvas.onlostpointercapture=()=>drag=null
canvas.onpointermove=e=>{
 if(drag){
  yaw+=(e.clientX-drag[0])*.009;tilt+=(e.clientY-drag[1])*.009
  drag=[e.clientX,e.clientY]
 }else{
  const hit=locations.find(([x,y])=>Math.hypot(e.offsetX-x,e.offsetY-y)<16)
  canvas.title=hit?hit[2]:''
 }
}
function resetScene(){yaw=.09;tilt=-.95;zoom=1}
canvas.ondblclick=resetScene
canvas.onwheel=e=>{e.preventDefault();zoom=Math.max(.65,Math.min(1.34,zoom-e.deltaY*.001))}
function surface(n,m){
 const points=[],edges=[]
 for(const side of [-1,1]){
  const start=points.length
  for(let i=0;i<=n;i++)for(let j=0;j<m;j++){
   const a=PI*(i+.1)/(n+.2), b=tau*j/m
   const x=sin(a)*cos(b), y=cos(a), z=sin(a)*sin(b)
   // Interlocking sulci, a central fissure and a narrower temporal lobe.
   const fold=sin(15*z+2.6*sin(4*y+2*x)+1.2*sin(7*x+side))+1.1*cos(12*x+2.4*sin(5*y+z)+side)
   const f=.94+.085*Math.tanh(fold*1.7)+.035*sin(16*y+4*x+z)
   const u=side*(.014+.92*(x>0?.11+.89*x:.11*(1+x))*(.96-.10*y)*f)
   const index=points.length
   points.push([u,.73*y*f+.08*z+.07*x, .94*z*f*(1-.12*y),fold])
   edges.push([index,start+i*m+(j+1)%m])
   if(i)edges.push([index,index-m])
  }
 }
 return {points,edges}
}
const big=surface(45,76), small=surface(25,42)
function dot(x,y,r){g.beginPath();g.arc(x,y,r,0,tau);g.fill()}
function glow(x,y,r,color,strength){
 const fill=g.createRadialGradient(x,y,0,x,y,r)
 fill.addColorStop(0,color);fill.addColorStop(1,'transparent')
 g.globalAlpha=strength;g.fillStyle=fill;g.fillRect(x-r,y-r,r*2,r*2)
}
function line(x,y,u,v){g.beginPath();g.moveTo(x,y);g.lineTo(u,v);g.stroke()}
function brain(x,y,r,color,main,pulse,t,offset){
 const mesh=main?big:small
 const a=yaw+offset+(reduced?0:.18*sin(t*.00035))
 const ca=cos(a),sa=sin(a),ct=cos(tilt),st=sin(tilt)
 glow(x,y,r*1.75,color,.18+.18*pulse)
 g.strokeStyle=g.fillStyle=color
 const pos=mesh.points.map(([u,v,w,fold])=>{
  const z=w*ca-u*sa, depth=v*st+z*ct
  const k=r*(1+.09*depth)
  return [x+k*(u*ca+w*sa),y+k*(v*ct-z*st),depth,fold]
 })
 g.lineWidth=main?.85:.7
 const layers=[[],[],[],[],[]]
 for(const edge of mesh.edges){
  const point=pos[edge[0]]
  layers[Math.min(4,Math.max(0,Math.floor(1.6+2.5*point[2]+.63*point[3])))].push(edge)
 }
 for(let layer=0;layer<5;layer++){
  g.globalAlpha=[.06,.12,.23,.39,.66][layer]*(1+.4*pulse)
  g.beginPath()
  for(const [i,j] of layers[layer]){
   const [px,py]=pos[i]
   g.moveTo(px,py);g.lineTo(pos[j][0],pos[j][1])
  }
  g.stroke()
 }
 for(let i=0;i<pos.length;i+=3){
  const [px,py,d,f]=pos[i]
  if(d<-.1||f<-.75)continue
  g.globalAlpha=.5+.46*Math.min(1,abs(d))
  const size=i%39===0?2.45:1.04
  g.fillRect(px,py,size,size)
 }
}
function thread(x,y,u,v,color,energy,t,seedValue){
 g.strokeStyle=g.fillStyle=color
 const mid=(x+u)/2
 function point(k){
  const j=1-k
  return [x*j*j*j+3*mid*k*j+u*k*k*k,y+(v-y)*k*k*(3-2*k)]
 }
 g.lineWidth=1;g.globalAlpha=.32+.5*energy;g.beginPath();g.moveTo(x,y)
 g.bezierCurveTo(mid,y,mid,v,u,v);g.stroke()
 if(!energy||reduced)return
 const p=(t*.0014+seedValue)%1
 g.globalAlpha=.84*energy;g.beginPath()
 for(let i=0;i<=40;i++){
  const k=i/40,[a,b]=point(k)
  g.lineTo(a,b+sin(i*45+t*.03)*sin(k*PI)*4)
 }
 g.stroke()
 const [a,b]=point(p)
 glow(a,b,13,color,.9*energy);g.globalAlpha=energy;g.fillStyle='white';dot(a,b,2.4)
}
function label(text,x,y,size,color,align='center',max=400){
 g.textAlign=align;g.textBaseline='middle';g.font=size+'px monospace'
 g.fillStyle=color;g.globalAlpha=1;g.fillText(text,x,y,max)
}
let mouth=0, articulation=0
function lipShape(spectrum, sampleRate){
 const step=sampleRate/(2*spectrum.length)
 let low=0, high=0
 for(let i=1;i<spectrum.length && i*step<3600;i++){
  const f=i*step
  if(f<120)continue
  if(f<950)low+=spectrum[i]**2
  else high+=spectrum[i]**2
 }
 return Math.max(-1,Math.min(1,(high-low*2)/(high+low*2+1)))
}
const portrait=[]
function bell(v){return Math.exp(-v*v)}
for(let i=1;i<94;i++){
 const y=-1+2*i/94
 const width=.76*Math.sqrt(1-y*y)*(1-.21*Math.max(0,y))
 for(let j=-55;j<=55;j++){
  const a=j*1.52/55,x=sin(a)*width,u=abs(x)
  const eye=bell((u-.29)/.19)*bell((y+.08)/.085)
  const brow=bell((u-.3)/.22)*bell((y+.21-.24*(.32-u))/.065)
  const nose=.24*bell(x/.108)*bell((y-.08)/.29)+.12*bell(x/.145)*bell((y-.216)/.072)
  const lip=y-.448+.04*bell(x/.24)-.012*cos(31*x)
  const aperture=bell(x/.202)
  const z=cos(a)*(.81-.19*y*y)+nose+.085*brow-.12*eye+.09*bell(lip/.068)*aperture+.09*bell((u-.4)/.2)*bell((y-.15)/.16)
  if(eye>.49||abs(lip)<.021*aperture)continue
  const shade=.32+.32*cos(a)+.21*brow+.3*nose-.47*eye+.3*bell(lip/.048)*aperture
  portrait.push([x,y,z,shade,(lip>0?.14:-.045)*aperture*bell(lip/.22),.064*bell((y-.78)/.33),x*bell(x/.27)*bell(lip/.12),brow])
 }
}
function nextMouth(previous,playing,volume){
 if(!playing||volume<.025)return 0
 return previous*.38+Math.min(1,volume*1.8)*.62
}
function drawFace(cx,cy,r,time){
 const talking=active==='voice'&&leaf==='Ausgabe'
 mouth=nextMouth(mouth,talking&&!reduced,level)
 const turn=.095*sin(time*.00053)
 const blink=1-bell(((time+380*sin(time*.00066))%4800-4300)/85)
 const nod=.019*sin(time*.0013)+mouth*.033
 const lift=active==='voice'&&leaf==='Mikrofon'?.038:mouth*.022
 const breath=.013*sin(time*.00155)
 glow(cx,cy,r*1.56,'#11acd8',.22)
 g.fillStyle='#a1f7ff'
 for(const [x,y,z,shade,lip,jaw,width,brow] of portrait){
  const px=cx+r*(x+turn*(z-.45)+width*articulation*mouth*.52), py=cy+r*(y+(.17+nod)*(z-.68)+mouth*(lip+jaw)-lift*brow+breath)
  g.globalAlpha=Math.min(1,shade)
  const s=Math.max(.85,r*.013*shade*1.5)
  g.fillRect(px,py,s,s)
 }
 for(const sign of [-1,1]){
  const x=cx+r*(sign*.29+turn*.23),y=cy+(-.09+breath)*r
  glow(x,y,r*.22,'#ff2a1a',blink*(.55+.35*mouth))
  g.fillStyle='#ffd9d2';g.globalAlpha=.98
  for(let i=-12;i<=12;i++){
   const k=i/12
   dot(x+k*r*.145,y+(.024*k*k-.011*k*sign)*r,Math.max(.45,r*.034*(1-k*k)*blink))
  }
  if(blink>.3){
   const gaze=x+r*.024*sin(time*.0011)
   g.fillStyle='#ff1a0a';dot(gaze,y,r*.036*blink)
   g.fillStyle='#fff2ee';dot(gaze-r*.008,y-r*.01,r*.01*blink)
  }
 }
}

let last=-100
function frame(t){
 requestAnimationFrame(frame)
 if(t-last<(active?33:65))return
 last=t
 const w=canvas.clientWidth,h=canvas.clientHeight,d=Math.min(devicePixelRatio,2)
 if(w<10||h<10)return
 if(canvas.width!==Math.round(w*d)||canvas.height!==Math.round(h*d)){
  canvas.width=Math.round(w*d);canvas.height=Math.round(h*d)
 }
 g.setTransform(d,0,0,d,0,0);g.clearRect(0,0,w,h)
 locations.length=0
 const cx=w/2,cy=h*.517,tall=w/h<1.42||w<760,compact=w<730
 const orbit=Math.min(w*(tall?.318:.238),h*(tall?.31:.395)),r=orbit/2.18
 const time=reduced?0:t
 for(const [x,y,z] of dust){
  g.fillStyle='#98ccff';g.globalAlpha=z*.43
  g.fillRect(x*w,y*h,z*1.6,z*1.6)
 }
 g.strokeStyle='#5eaea9';g.lineWidth=.8
 for(const scale of [1.32,1.39,1.78,2.18]){
  g.globalAlpha=scale>1.5?.11:.32
  g.beginPath();g.arc(cx,cy,r*scale,0,tau);g.stroke()
 }
 for(let i=0;i<120;i++){
  const a=i*tau/120+time*.00003, k=i%10===0?1.47:1.405
  g.globalAlpha=i%10===0?.85:.38
  line(cx+cos(a)*r*1.36,cy+sin(a)*r*1.36,cx+cos(a)*r*k,cy+sin(a)*r*k)
 }
 for(const [key,value] of hits)if(t-value.at>1700)hits.delete(key)
 function heat(id,key){
  const hit=hits.get(id+'/'+key)
  if(active===id&&key===leaf)return 1
  return hit?Math.max(0,1-(t-hit.at)/1700):0
 }
 const layout=parts.map(([id,title,color],i)=>{
  const sign=i%2?-1:1, row=i<=2?-1:1
  const angle=[0,-1,1,-2,2][i]*tau/5
  const x=cx+sin(angle)*orbit,y=cy-cos(angle)*orbit
  const [folder,items]=i?branches(id):['',[model]]
  const power=Math.max(active===id?1:0,...items.map(name=>heat(id,name)))
  const radius=r*.485
  const originX=cx+sin(angle)*r*1.06,originY=cy-cos(angle)*r*1.06
  thread(originX,originY,x,y,color,power,time,.1)
  if(i){
   for(let j=-3;j<=3;j++){
    const delta=j*r*.055
    thread(originX,originY+delta,x,y-delta,color,0,time,i*.21)
   }
   const rootX=tall?cx+sign*w*.12:cx+sign*w*.302,rootY=cy+row*h*(tall?.344:.241)
   const fileTree=id==='memory'||id==='code'
   const folderPower=fileTree?Math.max(0,...items.slice(1).map(key=>heat(id,key))):power
   thread(x,y,rootX,rootY,color,folderPower,time,0)
   g.fillStyle=color;g.globalAlpha=1;dot(rootX,rootY,3)
   const dist=Math.min(34,h*(tall?.03:.055))
   if(!tall)label(folder,rootX,rootY+16,11,color,'center',w*.09)
   else label(folder,cx+sign*w*.32,rootY-row*12,10,color,'center',w*.21)
   items.forEach((name,j)=>{
    const key=heat(id,name),error=hits.get(id+'/'+name)?.failed
    const ink=error?'#ff7858':color
    const u=tall?cx+sign*w*.205:rootX+sign*w*.083
    const v=tall?rootY+row*(3+(items.length-1-j)*dist):rootY+(j-(items.length-1)/2)*dist
    const direct=!tall&&(id==='memory'||id==='code')&&j===0
    thread(direct?x:rootX,direct?y:rootY,u,v,ink,key,time,j*.12)
    if(key)glow(u,v,17,ink,key*.86)
    g.fillStyle=ink;g.globalAlpha=key?1:.74;dot(u,v,key?4:2.4)
    const display=name.length>17?name.slice(0,6)+'…'+name.slice(-7):name
    label(display,u+sign*9,v,compact?10:12,key?ink:'#a7bccb',sign===1?'left':'right',tall?w*.26:w*.095-14)
    locations.push([u,v,name])
   })
  }
  return {x,y,id,title,color,radius,power,i}
 })
 drawFace(cx,cy,r*1.06,time)
 for(const {x,y,id,title,color,radius,power,i} of layout){
  const pulse=reduced?0:.014*sin(time*.0017+i)+power*.043*sin(time*.007)+(id==='voice'?level*.19:0)
  brain(x,y,radius*zoom*(1+pulse)*.94,color,!i,power,time,i%2?-.38:.18)
  const below=tall&&i>2?-1:1
  label(title.toUpperCase(),x,y+below*(radius*1.02+11),compact?10:13,color)
  if(!i&&!tall)label(model,x+radius+16,y,11,'#c0d0dc','left')
 }
}
requestAnimationFrame(frame)
