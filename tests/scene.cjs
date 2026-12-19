// Run with node tests/scene.cjs. No browser or downloaded dependencies needed.
const assert=require('node:assert/strict')
const fs=require('node:fs')
const vm=require('node:vm')
const canvas={getContext:()=>({})}
const logged=[]
const env=vm.createContext({
 document:{querySelector:()=>canvas},performance:{now:()=>1000},
 matchMedia:()=>({matches:false}),requestAnimationFrame:()=>{},
 logEvent:(id,name)=>logged.push([id,name])
})
const run=script=>vm.runInContext(script,env)
run(fs.readFileSync('interface/scene.js','utf8'))
env.updateTree({model:'qwen3:1.7b',knowledge:['a.json','b.json','c.json'],drafts:[]})
for(const [id,name,key] of [
 ['voice','Mikrofon an','Mikrofon'],['voice','Whisper','Whisper'],
 ['voice','Piper · de_DE-thorsten-medium','Piper'],['voice','Ausgabe','Ausgabe'],
 ['memory','memory.db','memory.db'],['memory','older.json','older.json'],
 ['research','bing · nicht verfügbar','bing'],['code','qwen3:1.7b','qwen3:1.7b'],
 ['code','new.py.txt','new.py.txt'],
 ['code','Skills · Morgenbriefing','Skills'],['research','Browser · https://youtube.com','Browser']
]){
 env.signal(id,name)
 assert.equal(run('leaf'),key)
 assert.ok(env.branches(id)[1].includes(key))
}
assert.equal(run("hits.get('research/bing').failed"),true)
assert.deepEqual([...env.branches('memory')[1]],['memory.db','older.json','a.json','b.json'])
assert.equal(run('files.drafts[0]'),'new.py.txt')
assert.equal(run('model'),'qwen3:1.7b')
assert.equal(env.nextMouth(1,false,.8),0)
assert.equal(env.nextMouth(.8,true,0),0)
assert.ok(env.nextMouth(0,true,.4)>.3)
const spectrum=new Uint8Array(512)
spectrum[7]=180
assert.ok(env.lipShape(spectrum,48000)<0)
spectrum[7]=0
spectrum[45]=180
assert.ok(env.lipShape(spectrum,48000)>0)
assert.equal(env.lipShape(new Uint8Array(512),44100),0)
env.signal('tool','weather · Berlin')
assert.deepEqual([...env.branches('tool')[1]],['weather'])
assert.deepEqual(logged.at(-1),['tool','weather · Berlin'])
assert.equal(run("parts.length"),6)
