const talk=document.querySelector('#talk'), statusBox=document.querySelector('#status'),
 state=document.querySelector('#state'), web=document.querySelector('#web')
const tone=document.querySelector('#tone'), sources=document.querySelector('#sources')
function showSources(rows){
 sources.replaceChildren()
 for(const {url,title} of rows){
  const link=document.createElement('a')
  link.href=url
  if(link.protocol!=='https:')continue
  link.textContent=link.hostname;link.title=title
  link.target='_blank';link.rel='noopener noreferrer'
  sources.append(link)
 }
}
let player, first=true, recorder, timer, audioCtx, speaking=false
function ready(message){
 signal('','Mikrofon aus');state.textContent='Bereit';statusBox.textContent=message
 talk.disabled=false;talk.textContent='Sprechen';web.disabled=false
}
function speak(text,intro=false){
 const hint=intro?'Klicke auf Sprechen und danach auf Aufnahme beenden.':'Bereit für deine nächste Frage.'
 const voices=window.speechSynthesis?.getVoices().filter(v=>v.localService)||[]
 const voice=voices.find(v=>v.lang.startsWith(intro?'en':'de'))||voices.find(v=>v.lang.startsWith('de'))
 if(!voice)return ready('Keine lokale Stimme verfügbar. Bitte deutsche Systemstimme installieren. '+text)
 const u=new SpeechSynthesisUtterance(text)
 u.voice=voice;u.lang=voice.lang;u.pitch=Number(tone.value)===1?1:.52;u.rate=.84
 speaking=true;talk.disabled=false;talk.textContent='Stimme stoppen'
 u.onstart=()=>{signal('voice',voice.name);state.textContent='Spricht';statusBox.textContent=''}
 u.onend=()=>{speaking=false;ready(hint)}
 u.onerror=()=>{speaking=false;ready('Sprachausgabe unterbrochen. '+text)}
 speechSynthesis.speak(u)
}
window.speechSynthesis?.getVoices()
async function playVoice(encoded,intro){
 const data=Uint8Array.from(atob(encoded),c=>c.charCodeAt(0))
 const decoded=await audioCtx.decodeAudioData(data.buffer)
 player=audioCtx.createBufferSource()
 player.buffer=decoded
 const rate=Number(tone.value)
 player.playbackRate.value=rate
 const bass=audioCtx.createBiquadFilter()
 bass.type='lowshelf';bass.frequency.value=155;bass.gain.value=rate===1?0:4
 const clarity=audioCtx.createBiquadFilter()
 clarity.type='peaking';clarity.frequency.value=2700;clarity.Q.value=.85;clarity.gain.value=rate===1?0:2
 const limiter=audioCtx.createDynamicsCompressor()
 limiter.threshold.value=-12;limiter.knee.value=8;limiter.ratio.value=5
 limiter.attack.value=.005;limiter.release.value=.23
 player.connect(bass).connect(clarity).connect(limiter).connect(audioCtx.destination)
 player.onended=()=>{
  player=null;ready(intro?'Klicke auf Sprechen und danach auf Aufnahme beenden.':'Bereit für deine nächste Frage.')
 }
 const output=audioCtx.createAnalyser()
 limiter.connect(output)
 const samples=new Uint8Array(256)
 const playing=player
 function amplitude(){
  if(playing!==player){level=0;return}
  output.getByteTimeDomainData(samples)
  level=Math.max(0,Math.max(...samples)/128-1)
  requestAnimationFrame(amplitude)
 }
 signal('voice','Ausgabe')
 player.start()
 amplitude()
 state.textContent='Spricht';talk.disabled=false;talk.textContent='Stimme stoppen'
}
async function processAudio(blob,online,intro=false){
 signal('voice',intro?'Piper':'Whisper');state.textContent=intro?'Stimme lädt':'Erkennen';statusBox.textContent='Mikrofon aus'
 const response=await fetch(intro?'/intro':'/voice',{method:'POST',body:blob,headers:{'X-Web':online?'yes':'no'}})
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
   if(id==='tree'){updateTree(name);continue}
   if(id==='sources'){showSources(name);continue}
   if(id==='sound')return playVoice(name,intro)
   if(id==='answer')return speak(name,intro)
   if(id==='error')return ready(name)
   signal(id,name);state.textContent=parts.find(p=>p[0]===id)[1]
   statusBox.textContent=name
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
  sources.replaceChildren()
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
