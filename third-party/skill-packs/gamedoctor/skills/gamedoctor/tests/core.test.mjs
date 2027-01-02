import test from 'node:test'
import assert from 'node:assert/strict'
import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'
import {fileURLToPath} from 'node:url'
import {spawnSync} from 'node:child_process'
import {compare,scene,overlaps} from '../src/engine.mjs'
import {install} from '../src/install.mjs'
import {connect,probe,nativeCommand} from '../src/studio.mjs'
const file=p=>fileURLToPath(new URL(p,import.meta.url))
const sample=n=>JSON.parse(fs.readFileSync(file('../examples/'+n+'.json')))
const a=sample('before'), b=sample('after'), rules=sample('policy')
const mutate=fn=>{const v=structuredClone(a);fn(v.parts[0],v);return v}
const report=fn=>compare(a,mutate(fn),rules)
test('market scene separates protected and allowed changes',()=>{
 const r=compare(a,b,rules)
 assert.deepEqual(r.summary,{parts:13,changed:4,errors:3,warnings:0,existing:0,cleared:0})
 assert.deepEqual(r.findings.map(f=>f.kind),['protected','invisible blocker','blocker'])
 assert.deepEqual(r.findings[0].fields.delta,[.4,0,0])
})
test('existing issues are separated',()=>assert.equal(compare(b,b,rules).summary.existing,2))
test('removed obstructions are reported',()=>assert.equal(compare(b,a,rules).summary.cleared,2))
test('solid touching bottom is clear',()=>assert.equal(compare(a,a,rules).findings.length,0))
test('non-collidable invisible part does not block',()=>{
 const v=structuredClone(b);v.parts.at(-2).solid=false
 assert.equal(compare(a,v,rules).summary.errors,2)
})
test('strict path boundaries',()=>assert.throws(()=>compare(a,mutate(p=>p.pos[0]++),{allow:['/Workspace/Block/Caf']}),/matched no parts/))
test('protection wins',()=>assert.equal(compare(a,b,{allow:[a.root],protect:rules.protect}).summary.errors,1))
test('tolerance',()=>assert.equal(report(p=>p.pos[0]+=.02).verdict,'PASS'))
test('rotation about Z',()=>assert.equal(report(p=>p.axes=[[0,1,0],[-1,0,0],[0,0,1]]).changes[0].fields.degrees,90))
test('rotation 180',()=>assert.equal(report(p=>p.axes=[[-1,0,0],[0,-1,0],[0,0,1]]).changes[0].fields.degrees,180))
test('solid, size and visibility',()=>assert.deepEqual(report(p=>{p.solid=false;p.size[0]=25;p.alpha=.75}).changes[0].fields,{size:[25,10,14],solid:false,alpha:.75}))
test('deletion',()=>assert.equal(report((_,v)=>v.parts.shift()).changes[0].fields.existence,'removed'))
test('identical solid bounds',()=>assert.ok(report((p,v)=>v.parts.push({...p,id:p.id+' alias'})).findings.some(f=>f.kind.includes('identical'))))
test('reject incomplete, mismatched or ambiguous snapshots',()=>{
 for(const fn of [p=>p.size[0]=-1,p=>p.pos[1]=NaN,p=>p.axes=[[1,0,0],[1,0,0],[0,0,1]],(_,v)=>v.place='other',(p,v)=>v.parts.push(p)]) assert.throws(()=>report(fn))
 assert.throws(()=>compare(a,b,{protect:['/Workspace/Missing']}))
 assert.throws(()=>compare(a,b,{tolerence:1}))
})
test('separating axis for rotated thin boxes',()=>{
 const c=Math.SQRT1_2
 const p=[...scene(mutate(p=>{p.axes=[[c,c,0],[-c,c,0],[0,0,1]];p.pos=[0,0,0];p.size=[10,.2,.2]})).values()][0]
 assert.equal(overlaps(p,{...p,pos:[1,0,0]}),false)
 assert.equal(overlaps(p,{...p,pos:[1,1,0]}),true)
})
test('read-only probe and quoted root',()=>{
 const code=probe('/Workspace/A" B/$&')
 assert.ok(code.includes('{"A\\" B","$&"}'))
 assert.doesNotMatch(code,/Destroy|PivotTo|Instance.new|SetAttribute|\.Parent\s*=/)
 assert.throws(()=>probe('/Workspace//X'))
})
for(const mode of ['ok','legacy','truncated']) test('fake Studio '+mode,async t=>{
 const client=await connect([process.execPath,file('./fake.mjs'),mode],3000)
 t.after(()=>client.close())
 assert.equal(await client.list(),'id: test')
 if(mode==='ok') assert.deepEqual(await client.capture('test',a.root),{...a,studio:'test'})
 else await assert.rejects(client.capture('test',a.root))
})
const dir=t=>{const p=fs.mkdtempSync(path.join(os.tmpdir(),'gd-'));t.after(()=>fs.rmSync(p,{recursive:true,force:true}));return p}
const cli=(cwd,args,script=file('../src/cli.mjs'))=>spawnSync(process.execPath,[script,...args],{cwd,encoding:'utf8'})
test('both agent installs run from another folder and uninstall keeps other files',t=>{
 const d=dir(t); install('init','both',d)
 assert.equal(install('init','both',d).codex,'already installed')
 for(const folder of ['.agents','.claude']){
   const base=path.join(d,folder,'skills/gamedoctor')
   assert.equal(cli(d,['demo'],path.join(base,'src/cli.mjs')).status,0)
   assert.ok(fs.readFileSync(path.join(base,'SKILL.md'),'utf8').includes(folder+'/skills/gamedoctor'))
   fs.writeFileSync(path.join(base,'notes'),'mine')
 }
 install('uninstall','both',d)
 assert.equal(install('status','both',d).claude,'absent')
 assert.ok(fs.existsSync(path.join(d,'.agents/skills/gamedoctor/notes')))
})
test('user changes block uninstall before any removal',t=>{
 const d=dir(t); install('init','both',d)
 fs.appendFileSync(path.join(d,'.claude/skills/gamedoctor/SKILL.md'),'hello')
 assert.throws(()=>install('uninstall','both',d))
 assert.equal(install('status','codex',d).codex,'ready')
})
test('refuse symlinked directories',t=>{
 const d=dir(t)
 fs.symlinkSync(dir(t),path.join(d,'.agents'),'junction')
 assert.throws(()=>install('init','both',d))
})
test('CLI exit codes and exclusive file creation',t=>{
 const d=dir(t), [first,last,cfg]=['before','after','policy'].map(n=>file('../examples/'+n+'.json'))
 assert.equal(cli(d,['diff',first,last,'--policy',cfg]).status,1)
 assert.equal(cli(d,['diff',first,first]).status,0)
 assert.equal(cli(d,['diff',first,last,'--html','a.html']).status,3)
 assert.equal(cli(d,['demo','--html','a.html']).status,2)
 assert.equal(cli(d,['capture','x.json']).status,2)
})

test('timeout closes the session before caller cleanup',async t=>{
 const client=await connect([process.execPath,file('./fake.mjs'),'silent'],1500)
 t.after(()=>client.close())
 await assert.rejects(client.list(),/timeout/)
 await assert.rejects(client.list(),/disconnected/)
})
test('never send wildcard IDs',async t=>{
 const client=await connect([process.execPath,file('./fake.mjs'),'ok'],3000)
 t.after(()=>client.close())
 for(const id of ['all','*','ALL',' ']) await assert.rejects(client.capture(id,a.root),/Explicit/)
})
test('Windows batch launcher handles a LocalAppData path with spaces',{skip:process.platform!=='win32'},t=>{
 const base=path.join(dir(t),'test profile')
 fs.mkdirSync(path.join(base,'Roblox'),{recursive:true})
 fs.writeFileSync(path.join(base,'Roblox','mcp.bat'),'@echo ready\r\n')
 const [cmd,...args]=nativeCommand()
 const result=spawnSync(cmd,args,{windowsVerbatimArguments:true,windowsHide:true,encoding:'utf8',env:{...process.env,LOCALAPPDATA:base}})
 assert.equal(result.stdout.trim(),'ready',result.stderr)
})
