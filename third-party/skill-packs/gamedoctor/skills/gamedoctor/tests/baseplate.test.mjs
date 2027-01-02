import test from 'node:test'
import assert from 'node:assert/strict'
import {spawnSync} from 'node:child_process'
import {fileURLToPath} from 'node:url'
import {mkdtempSync,rmSync,writeFileSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
import {run} from '../baseplate-check.mjs'
const root='/Workspace/Baseplate'
test('wrapper preserves STOP status when Node exits with code 2',t=>{
 const dir=mkdtempSync(join(tmpdir(),'gd wrapper '))
 t.after(()=>rmSync(dir,{recursive:true,force:true}))
 const win=process.platform==='win32'
 const wrapper=win?'Baseplate-Windows.cmd':'Baseplate-Mac.command'
 const file=fileURLToPath(new URL('../'+wrapper,import.meta.url))
 const stub=join(dir,'stop.cjs')
 writeFileSync(stub,'process.exit(2)')
 const result=spawnSync(win?'cmd.exe':'sh',win?['/d','/c',wrapper]:[file],{
   cwd:fileURLToPath(new URL('../',import.meta.url)),input:'\n',timeout:8000,
   env:{...process.env,NODE_OPTIONS:'--require "'+stub.replaceAll('\\','/')+'"'}
 })
 assert.equal(result.status,2)
})
const fresh={id:'id-456',name:'Baseplate',mode:'Edit',persistedToCloud:false}
function setup(answers,place='0:Baseplate',move=false,listing=()=>[fresh]) {
  const calls=[], log=[]
  const client={
    async list(){return JSON.stringify({studios:listing(calls.length)})},
    async capture(studio,path){
      calls.push([studio,path])
      return {studio,place,root,schema:1,parts:[{id:root,pos:[move?calls.length:0,0,0],size:[512,16,512],solid:true,alpha:0}]}
    }
  }
  return {calls,log,run:()=>run(client,async()=>answers.shift(),x=>log.push(x))}
}
test('select only requested Studio and one part',async()=>{
 const t=setup(['id-456','BASEPLATE'])
 await t.run()
 assert.deepEqual(t.calls,[['id-456',root],['id-456',root]])
 assert.equal(t.log.filter(x=>x.startsWith('PASS')).length,2)
})
for(const id of ['','id-45','unknown','studios','Baseplate']) test('skip missing or invalid id '+id,async()=>{
 const t=setup([id,'BASEPLATE']);await assert.rejects(t.run()); assert.equal(t.calls.length,0)
})
test('stop before reading unsafe or ambiguous windows',async()=>{
 for(const entries of [[],[fresh,fresh],...[{placeId:9},{file:'saved.rbxl'},{mode:'Play'},{persistedToCloud:true},{persistedToCloud:undefined}].map(p=>[{...fresh,...p}])]){
   const t=setup(['id-456','BASEPLATE'],undefined,false,()=>entries)
   await assert.rejects(t.run());assert.equal(t.calls.length,0)
 }
})
test('recheck identity before each capture',async()=>{
 const t=setup(['id-456','BASEPLATE'],undefined,false,n=>n?[{...fresh,id:'id-789'}]:[fresh])
 await assert.rejects(t.run());assert.equal(t.calls.length,1)
})
test('cancellation makes no capture',async()=>{
 const t=setup(['id-456','']);await assert.rejects(t.run());assert.equal(t.calls.length,0)
})
test('published place stops before second capture',async()=>{
 const t=setup(['id-456','BASEPLATE'],'123:Different');await assert.rejects(t.run());assert.equal(t.calls.length,1)
})
test('reject moving baseline',async()=>{
 const t=setup(['id-456','BASEPLATE'],'0:Baseplate',true);await assert.rejects(t.run(),/readings differ/)
})
