import fs from 'node:fs'
import path from 'node:path'
import {fileURLToPath} from 'node:url'

const src=fileURLToPath(new URL('.',import.meta.url))
const files=['cli.mjs','engine.mjs','studio.mjs','scan.luau','report.mjs','install.mjs']
const agents={codex:'.agents',claude:'.claude'}
const exists=p=>fs.lstatSync(p,{throwIfNoEntry:false})
function checkDir(p) {
  const s=exists(p)
  if(s&&(!s.isDirectory()||s.isSymbolicLink())) throw Error('Unsafe directory: '+p)
}
export function install(action,agent='both',cwd=process.cwd()) {
  const names=agent==='both'?Object.keys(agents):[agent]
  const plan=[]
  for(const name of names) {
    if(!Object.hasOwn(agents,name)) throw Error('Choose codex, claude or both')
    const rel=agents[name]+'/skills/gamedoctor'
    const base=path.join(cwd,rel)
    for(const d of [agents[name],agents[name]+'/skills',rel,rel+'/src',rel+'/examples']) checkDir(path.join(cwd,d))
    const entries=files.map(f=>['src/'+f,fs.readFileSync(path.join(src,f))])
    for(const f of ['before.json','after.json','policy.json'])
      entries.push(['examples/'+f,fs.readFileSync(path.join(src,'..','examples',f))])
    entries.push(['SKILL.md',Buffer.from(fs.readFileSync(path.join(src,'..','SKILL.md'),'utf8').replaceAll('@DIR@',rel))])
    let present=0
    for(const [f,bytes] of entries) {
      const dest=path.join(base,f),s=exists(dest)
      if(!s) continue
      if(!s.isFile()||s.isSymbolicLink()||!fs.readFileSync(dest).equals(bytes)) throw Error('Refusing modified or unrelated file: '+dest)
      present++
    }
    plan.push({name,base,entries,present})
  }
  const out={}
  for(const {name,base,entries,present} of plan) {
    if(action==='init') {
      fs.mkdirSync(path.join(base,'src'),{recursive:true})
      fs.mkdirSync(path.join(base,'examples'),{recursive:true})
      for(const [f,bytes] of entries) {
        const dest=path.join(base,f)
        if(!exists(dest)) fs.writeFileSync(dest,bytes,{flag:'wx'})
      }
      out[name]=present===entries.length?'already installed':'installed'
    } else if(action==='uninstall') {
      for(const [f,bytes] of entries) {
        const dest=path.join(base,f)
        if(exists(dest)?.isFile() && fs.readFileSync(dest).equals(bytes)) fs.unlinkSync(dest)
      }
      for(const dir of [path.join(base,'src'),path.join(base,'examples'),base]) {
        if(exists(dir)&&!fs.readdirSync(dir).length) fs.rmdirSync(dir)
      }
      out[name]=present?'removed':'absent'
    } else out[name]=present===entries.length?'ready':present?'incomplete':'absent'
  }
  return out
}
