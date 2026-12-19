const talk=document.querySelector('#talk'), statusBox=document.querySelector('#status'),
 state=document.querySelector('#state'), web=document.querySelector('#web')
const tone=document.querySelector('#tone'), sources=document.querySelector('#sources')
const previews=document.querySelector('#previews'), heard=document.querySelector('#heard')
const entries=document.querySelector('#entries')
// Remember voice and network choice. Network access is on unless switched off.
tone.value=localStorage.getItem('tone')||tone.value
if(![...tone.options].some(o=>o.value===tone.value))tone.value='tief'
web.checked=localStorage.getItem('web')!=='off'
tone.onchange=()=>localStorage.setItem('tone',tone.value)
web.onchange=()=>{localStorage.setItem('web',web.checked?'on':'off');logEvent('core',web.checked?'Netzzugang freigegeben':'Netzzugang gesperrt')}
const names={core:'Planung',voice:'Sprache',memory:'Gedächtnis',research:'Netz',code:'Code',tool:'Werkzeug',sources:'Quellen',heard:'Eingabe'}
let lastLog=''
function logEvent(id,text){
 if(!entries||!id)return
 const line=id+text
 if(line===lastLog)return
 lastLog=line
 const item=document.createElement('li'),stamp=document.createElement('time'),kind=document.createElement('span'),body=document.createElement('div')
 stamp.textContent=new Date().toLocaleTimeString('de-DE')
 kind.textContent=names[id]||id;body.textContent=text
 if(id==='tool')item.className='tool'
 if(String(text).includes('nicht verfügbar')||String(text).includes('fehlgeschlagen'))item.className='fail'
 item.append(stamp,kind,body);entries.prepend(item)
 while(entries.childElementCount>80)entries.lastChild.remove()
}
function panel(domain,title,excerpt,url){
 const card=document.createElement(url?'a':'div')
 if(url){card.href=url;card.target='_blank';card.rel='noopener noreferrer'}
 for(const [tag,value] of [['small',domain],['strong',title],['span',excerpt]]){
  const node=document.createElement(tag)
  node.textContent=value
  card.append(node)
 }
 previews.append(card)
}
function showSources(rows){
 previews.replaceChildren()
 sources.replaceChildren()
 for(const {url,title,text} of rows){
  const link=document.createElement('a')
  link.href=url
  if(link.protocol!=='https:')continue
  link.textContent=link.hostname;link.title=title
  link.target='_blank';link.rel='noopener noreferrer'
  sources.append(link)
  if(previews.childElementCount<2)panel(link.hostname,title,text||'',link.href)
 }
}
async function loadModels(){
 const list=document.querySelector('#models')
 try{
  const result=await fetch('/models')
  if(!result.ok)throw Error()
  const data=await result.json()
  model=data['Dialog und Code']
  logEvent('core','Systemstart · '+model)
  logEvent('tool','Werkzeuge geladen · '+(data['Werkzeuge']||'').split(', ').length)
  for(const [role,id] of Object.entries(data)){
   const title=document.createElement('dt'), value=document.createElement('dd')
   title.textContent=role;value.textContent=id;list.append(title,value)
  }
 }catch{list.textContent='Modellliste momentan nicht verfügbar.'}
}
loadModels()
let player, first=true, recorder, timer, audioCtx, speaking=false, reply=''
function ready(message){
 signal('','Mikrofon aus');state.textContent='Bereit'
 // Keep the last spoken answer readable; hints go to the footer.
 if(reply)document.querySelector('#event').textContent=message
 else statusBox.textContent=message
 talk.disabled=false;talk.textContent='Sprechen';web.disabled=false
}
function speak(text,intro=false){
 const hint=intro?'Klicke auf Sprechen und danach auf Aufnahme beenden.':'Bereit für deine nächste Frage.'
 const voices=window.speechSynthesis?.getVoices().filter(v=>v.localService)||[]
 const voice=voices.find(v=>v.lang.startsWith(intro?'en':'de'))||voices.find(v=>v.lang.startsWith('de'))
 if(!voice)return ready('Keine lokale Stimme verfügbar. Bitte deutsche Systemstimme installieren. '+text)
 const u=new SpeechSynthesisUtterance(text)
 u.voice=voice;u.lang=voice.lang;u.pitch=tone.value==='klar'?.8:.3;u.rate=.86
 speaking=true;talk.disabled=false;talk.textContent='Stimme stoppen'
 u.onstart=()=>{signal('voice',voice.name);state.textContent='Spricht';statusBox.textContent=''}
 u.onend=()=>{speaking=false;ready(hint)}
 u.onerror=()=>{speaking=false;ready('Sprachausgabe unterbrochen. '+text)}
 speechSynthesis.speak(u)
}
window.speechSynthesis?.getVoices()
// Voice styles. The deep voices are naturally deep speakers, so playback stays at
// normal speed; the effects only add body, a little metal and room.
const styles={
 tief:{rate:1,bass:4,presence:2,drive:.06,comb:0,buzz:0,hall:.12},
 maschine:{rate:1,bass:5,presence:3,drive:.12,comb:.14,buzz:0,hall:.2},
 dunkel:{rate:1,bass:5,presence:1.5,drive:.06,comb:0,buzz:0,hall:.16},
 klar:{rate:1,bass:2,presence:1,drive:0,comb:0,buzz:0,hall:.06}
}
let hallBuffer
function hall(ctx){
 // Synthetic 3.2 s hall: decaying stereo noise with a slightly darker tail.
 if(hallBuffer?.sampleRate===ctx.sampleRate)return hallBuffer
 const length=Math.round(ctx.sampleRate*3.2)
 hallBuffer=ctx.createBuffer(2,length,ctx.sampleRate)
 for(let c=0;c<2;c++){
  const data=hallBuffer.getChannelData(c);let low=0
  for(let i=0;i<length;i++){
   low=.82*low+.18*(Math.random()*2-1)
   data[i]=low*Math.pow(1-i/length,2.6)*(i<ctx.sampleRate*.012?0:1)
  }
 }
 return hallBuffer
}
function saturation(amount){
 const curve=new Float32Array(1024),k=1+amount*9
 for(let i=0;i<1024;i++){const x=i/511.5-1;curve[i]=Math.tanh(k*x)/Math.tanh(k)}
 return curve
}
async function playVoice(encoded,intro){
 const data=Uint8Array.from(atob(encoded),c=>c.charCodeAt(0))
 const decoded=await audioCtx.decodeAudioData(data.buffer)
 const style=styles[tone.value]||styles.tief
 player=audioCtx.createBufferSource()
 player.buffer=decoded
 player.playbackRate.value=style.rate
 const bass=audioCtx.createBiquadFilter()
 bass.type='lowshelf';bass.frequency.value=150;bass.gain.value=style.bass
 const mud=audioCtx.createBiquadFilter()
 mud.type='peaking';mud.frequency.value=420;mud.Q.value=1.1;mud.gain.value=-style.bass*.35
 const clarity=audioCtx.createBiquadFilter()
 clarity.type='peaking';clarity.frequency.value=2600;clarity.Q.value=.85;clarity.gain.value=style.presence
 const drive=audioCtx.createWaveShaper()
 drive.curve=saturation(style.drive);drive.oversample='4x'
 const limiter=audioCtx.createDynamicsCompressor()
 limiter.threshold.value=-14;limiter.knee.value=6;limiter.ratio.value=6
 limiter.attack.value=.004;limiter.release.value=.25
 const voice=audioCtx.createGain()
 player.connect(bass).connect(mud).connect(clarity).connect(drive).connect(voice)
 const stops=[]
 if(style.buzz){
  // Slight amplitude modulation gives the synthetic, mechanical grain.
  const carrier=audioCtx.createOscillator(),depth=audioCtx.createGain()
  carrier.frequency.value=48;depth.gain.value=style.buzz;voice.gain.value=1-style.buzz
  carrier.connect(depth).connect(voice.gain);carrier.start();stops.push(carrier)
 }
 voice.connect(limiter)
 if(style.comb){
  // Short feedback delay: metallic resonance of a voice inside a machine.
  const delay=audioCtx.createDelay(.05),back=audioCtx.createGain(),wet=audioCtx.createGain()
  delay.delayTime.value=.0095;back.gain.value=.42;wet.gain.value=style.comb
  voice.connect(delay).connect(back).connect(delay);delay.connect(wet).connect(limiter)
 }
 if(style.hall){
  const room=audioCtx.createConvolver(),wet=audioCtx.createGain()
  room.buffer=hall(audioCtx);wet.gain.value=style.hall
  voice.connect(room).connect(wet).connect(limiter)
 }
 limiter.connect(audioCtx.destination)
 player.onended=()=>{
  stops.forEach(o=>o.stop())
  level=0;articulation=0;player=null;spectrum=null;ready(intro?'Klicke auf Sprechen und danach auf Aufnahme beenden.':'Bereit für deine nächste Frage.')
 }
 const output=audioCtx.createAnalyser()
 limiter.connect(output)
 output.fftSize=1024
 output.smoothingTimeConstant=.42
 const bins=new Uint8Array(output.frequencyBinCount)
 const samples=new Uint8Array(output.fftSize)
 const playing=player
 function amplitude(){
  if(playing!==player){level=0;return}
  output.getByteTimeDomainData(samples)
  output.getByteFrequencyData(bins)
  spectrum=bins
  articulation=.55*articulation+.45*lipShape(bins,audioCtx.sampleRate)
  let sum=0
  for(const sample of samples)sum+=((sample-128)/128)**2
  level=Math.min(1,3.8*Math.sqrt(sum/samples.length))
  requestAnimationFrame(amplitude)
 }
 signal('voice','Ausgabe')
 player.start()
 amplitude()
 state.textContent='Spricht';talk.disabled=false;talk.textContent='Stimme stoppen'
}
async function processAudio(blob,online,intro=false){
 signal('voice',intro?'Piper':'Whisper');state.textContent=intro?'Stimme lädt':'Erkennen';statusBox.textContent='Mikrofon aus'
 reply='';if(!intro)heard.textContent=''
 const response=await fetch(intro?'/intro':'/voice',{method:'POST',body:blob,headers:{'X-Web':online?'yes':'no','X-Voice':tone.value}})
 if(!response.ok)throw Error()
 const stream=response.body.pipeThrough(new TextDecoderStream()).getReader()
 let buffer=''
 while(true){
  const {done,value}=await stream.read()
  if(done)throw Error()
  buffer+=value
  const lines=buffer.split('\n');buffer=lines.pop()
  for(const line of lines){
   const [id,name]=JSON.parse(line)
   if(id==='research'&&name==='Websuche'){
    previews.replaceChildren()
    panel('Websuche','DuckDuckGo · Bing','Suche läuft …')
    panel('Nachschlagen','Wikipedia','Suche läuft …')
   }
   if(id==='tree'){updateTree(name);continue}
   if(id==='heard'){heard.textContent=name;logEvent('heard',name);continue}
   if(id==='reply'){reply=name;statusBox.textContent=name;continue}
   if(id==='tool'){signal('tool',name);state.textContent='Werkzeug';continue}
   if(id==='sources'){showSources(name);continue}
   if(id==='sound'&&!sources.childElementCount)previews.replaceChildren()
   if(id==='sound')return playVoice(name,intro)
   if(id==='answer')return speak(name,intro)
   if(id==='error')return ready(name)
   signal(id,name);state.textContent=(parts.find(p=>p[0]===id)||[,id])[1]
   if(!reply)statusBox.textContent=name
  }
 }
}
function stop(){
 clearTimeout(timer)
 if(recorder?.state==='recording'){talk.disabled=true;recorder.stop()}
}
talk.onclick=async()=>{
 if(player)return player.stop()
 if(first){
  talk.disabled=true
  try{
   audioCtx=new AudioContext();await audioCtx.resume()
   first=false
   await processAudio(null,false,true)
  }catch{ready('Sprachausgabe fehlgeschlagen. Server und Audio prüfen.')}
  return
 }
 if(speaking){speechSynthesis.cancel();speaking=false;return ready('Ausgabe gestoppt.')}
 if(recorder?.state==='recording')return stop()
 talk.disabled=true;web.disabled=true
 let stream
 try{
  stream=await navigator.mediaDevices.getUserMedia({audio:true})
  previews.replaceChildren();sources.replaceChildren()
  const online=web.checked, chunks=[]
  recorder=new MediaRecorder(stream)
  recorder.ondataavailable=e=>chunks.push(e.data)
  recorder.onstop=()=>{
   stream.getTracks().forEach(t=>t.stop());level=0
   processAudio(new Blob(chunks,{type:recorder.mimeType}),online).catch(()=>ready('Aufnahme konnte nicht verarbeitet werden. Server prüfen.'))
  }
  audioCtx??=new AudioContext()
  const meter=audioCtx.createAnalyser(), samples=new Uint8Array(256)
  audioCtx.createMediaStreamSource(stream).connect(meter)
  function measure(){
   if(recorder.state!=='recording')return
   meter.getByteTimeDomainData(samples);level=Math.max(...samples)/128-1
   requestAnimationFrame(measure)
  }
  recorder.start();measure();timer=setTimeout(stop,45000)
  signal('voice','Mikrofon an');state.textContent='Hört zu'
  statusBox.textContent='Bis zu 45 Sekunden · Zum Senden Aufnahme beenden'
  talk.disabled=false;talk.textContent='Aufnahme beenden'
 }catch{
  stream?.getTracks().forEach(t=>t.stop());ready('Bitte Mikrofonzugriff erlauben und Aufnahme erneut starten.')
 }
}
