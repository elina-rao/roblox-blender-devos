#!/usr/bin/env node
import fs from 'node:fs'
import path from 'node:path'
import {setTimeout as delay} from 'node:timers/promises'
import {compare,scene,policy} from './engine.mjs'
import {install} from './install.mjs'
import {connect,probe,rootId} from './studio.mjs'
import {html} from './report.mjs'

const help=`GameDoctor 0.1.0   |   Roblox spatial checks
  demo [--html report.html]                    Run the offline sample
  init|status|uninstall [--agent codex|claude|both]  Current directory only
  diff before.json after.json [--policy rules.json] [--html report.html] [--json]
  probe --root /Workspace/City                Print the read-only Luau probe
  studios                                     Explicit live discovery
  capture fresh.json --studio ID --root /Workspace/City
  check before.json --studio ID --root /Workspace/City [--policy rules.json] [--html report.html]
  watch before.json --studio ID --root /Workspace/City --samples N [--interval seconds] [--policy rules.json]
All output files must be new. Volumes are world-space boxes. Exit 0 pass, 1 regression, 2 input/transport error, 3 review.
`
function parse(argv) {
  const [cmd,...args]=argv
  const allowed={init:'agent',status:'agent',uninstall:'agent',demo:'html json',diff:'policy html json',studios:'',
    capture:'studio root',check:'studio root html policy json',watch:'studio root samples interval policy',probe:'root'}
  if(!Object.hasOwn(allowed,cmd)) throw Error('Unknown command. Run --help')
  const flags=Object.create(null), pos=[]
  while(args.length) {
    const arg=args.shift()
    if(!arg.startsWith('--')) {pos.push(arg);continue}
    const key=arg.slice(2)
    if(!key||!allowed[cmd].split(' ').includes(key)||key in flags) throw Error('Unexpected flag '+arg)
    if(key==='json') flags[key]=true
    else {
      const val=args.shift()
      if(!val||val.startsWith('--')) throw Error('Missing value for '+arg)
      flags[key]=val
    }
  }
  if(pos.length!==({diff:2,capture:1,check:1,watch:1}[cmd]??0)) throw Error('Wrong argument count. Run --help')
  return {cmd,pos,flags}
}
const read=file=>JSON.parse(fs.readFileSync(file,'utf8'))
const write=(file,data)=>fs.writeFileSync(file,data,{flag:'wx',mode:0o600})
function emit(a,b,cfg,flags) {
  const report=compare(a,b,cfg)
  if(flags.html) write(flags.html,html(a,b,cfg,report))
  if(flags.json) console.log(JSON.stringify(report,null,2))
  else {
    console.log(report.verdict,JSON.stringify(report.summary))
    const rows=report.findings.slice().sort((x,y)=>['error','warning','existing'].indexOf(x.level)-['error','warning','existing'].indexOf(y.level))
    for(const row of rows.slice(0,10)) console.log(JSON.stringify(row))
    if(rows.length>10) console.log('Truncated. Use --json for full findings.')
  }
  return {FAIL:1,REVIEW:3,PASS:0}[report.verdict]
}
function detect() {
  const dirs=(process.env.PATH||'').split(path.delimiter).filter(Boolean)
  const suffixes=process.platform==='win32'?['.exe','.cmd','.bat',''] : ['']
  return ['codex','claude'].filter(name=>dirs.some(dir=>suffixes.some(ext=>{
    const p=path.join(dir,name+ext)
    try {fs.accessSync(p,fs.constants.X_OK);return fs.statSync(p).isFile()} catch {return false}
  })))
}
async function main(argv) {
  if(!argv.length||['help','--help','-h'].includes(argv[0])) {console.log(help);return 0}
  const {cmd,pos,flags:f}=parse(argv)
  if(['init','status','uninstall'].includes(cmd)) {
    const skills=install(cmd,f.agent)
    console.log(JSON.stringify({skills,cliOnPath:detect()}))
    return 0
  }
  if(cmd==='demo') {
    const sample=name=>read(new URL('../examples/'+name+'.json',import.meta.url))
    emit(sample('before'),sample('after'),sample('policy'),f)
    if(!f.json) console.log('Offline demo complete. FAIL is the expected sample verdict.')
    return 0
  }
  const rules=policy(f.policy?read(f.policy):{})
  if(cmd==='diff') return emit(read(pos[0]),read(pos[1]),rules,f)
  if(cmd!=='studios') {
    if(!f.root) throw Error('Supply --root explicitly')
    if(cmd==='probe') {console.log(probe(f.root));return 0}
    if(!f.studio) throw Error('Supply --studio explicitly')
    probe(f.root)
  }
  let before
  if(cmd==='check'||cmd==='watch') {
    before=read(pos[0])
    scene(before)
    if(before.root!==rootId(f.root)) throw Error('Scan root differs from baseline')
    if(before.studio!==f.studio) throw Error('Studio ID changed. Capture a new baseline.')
  }
  const samples=cmd==='watch'?Number(f.samples):1, interval=Number(f.interval??10)
  if(!Number.isInteger(samples)||samples<1||samples>60||!Number.isInteger(interval)||interval<5||interval>300) throw Error('Use 1–60 samples and an interval of 5–300 seconds.')
  if(cmd==='capture'&&fs.existsSync(pos[0])) throw Error('Output already exists')
  const server=await connect()
  try {
    if(cmd==='studios') {console.log(await server.list());return 0}
    let code=0
    for(let i=0;i<samples;i++) {
      if(i) await delay(interval*1000)
      const snapshot=await server.capture(f.studio,f.root)
      if(cmd==='capture') {
        write(pos[0],JSON.stringify(snapshot))
        console.log('Captured '+snapshot.parts.length+' parts')
        return 0
      }
      if(cmd==='watch') console.log('Sample '+(i+1)+'/'+samples)
      code=emit(before,snapshot,rules,f)
      if(code===1) break
    }
    return code
  } finally {server.close()}
}
main(process.argv.slice(2)).then(code=>{process.exitCode=code}).catch(err=>{
  console.error('GameDoctor:',JSON.stringify(err.message));process.exitCode=2
})
