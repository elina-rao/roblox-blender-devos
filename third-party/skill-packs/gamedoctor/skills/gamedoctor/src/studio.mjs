import {spawn} from 'node:child_process'
import {readFileSync} from 'node:fs'
import {createInterface} from 'node:readline'
import {scene} from './engine.mjs'

export function rootId(root) {
  return root.split('/').map(s=>s.replaceAll('%','%25').replaceAll('#','%23')).join('/')
}

export function probe(root) {
  if(!/^\/Workspace(?:\/[^/\x00-\x1f\x7f]+)*$/u.test(root)) throw Error('Expected /Workspace or /Workspace/Folder')
  const segments=root.split('/').slice(2).map(name=>JSON.stringify(name)).join(',')
  return readFileSync(new URL('./scan.luau',import.meta.url),'utf8')
    .replace('--[[ROUTE]]',()=>segments)
}

export function nativeCommand() {
  // cmd /s removes the outer quote pair before executing the batch path.
  if(process.platform==='win32') return ['cmd.exe','/d','/s','/c','""%LOCALAPPDATA%\\Roblox\\mcp.bat""']
  if(process.platform==='darwin') return ['/Applications/RobloxStudio.app/Contents/MacOS/StudioMCP']
  throw Error('Live capture requires Windows or macOS. Use demo or diff offline.')
}

// One short-lived stdio session. Only list and the bundled probe can be invoked.
export async function connect(command=nativeCommand(),timeout=30000) {
  const child=spawn(command[0],command.slice(1),{
    windowsHide:true,windowsVerbatimArguments:process.platform==='win32'&&command[0]==='cmd.exe',
    stdio:['pipe','pipe','ignore']
  })
  let seq=0,closed=false
  const pending=new Map()
  function abort(err) {
    closed=true
    for(const {reject} of pending.values()) reject(err)
    pending.clear()
  }
  child.on('error',abort)
  child.stdin.on('error',abort)
  child.on('close',()=>abort(Error('Studio MCP stopped. Check Studio MCP settings.')))
  const reader=createInterface({input:child.stdout})
  const send=body=>child.stdin.write(JSON.stringify({jsonrpc:'2.0',...body})+'\n')
  reader.on('line',line=>{
    let msg
    try {msg=JSON.parse(line)} catch {return}
    if(!msg || msg.jsonrpc!=='2.0') return
    if(msg.method) {
      if(msg.id!==undefined) send(msg.method==='ping'?{id:msg.id,result:{}}:{id:msg.id,error:{code:-32601,message:'Unsupported'}})
      return
    }
    const p=pending.get(msg.id)
    if(!p) return
    pending.delete(msg.id)
    if(msg.error) p.reject(Error(msg.error.message||'MCP error'))
    else p.resolve(msg.result)
  })
  function request(method,params) {
    if(closed) throw Error('MCP disconnected')
    const id=++seq
    return new Promise((resolve,reject)=>{
      const timer=setTimeout(()=>{abort(Error('MCP timeout: '+method));close()},timeout)
      pending.set(id,{resolve:v=>{clearTimeout(timer);resolve(v)},reject:e=>{clearTimeout(timer);reject(e)}})
      send({id,method,params})
    })
  }
  let closing=false
  function close() {
    if(closing) return
    closing=true
    abort(Error('MCP disconnected'))
    reader.close()
    child.stdin.end()
    setTimeout(()=>{
      if(child.exitCode!==null||child.signalCode!==null||!child.pid) return
      if(process.platform==='win32'&&command[0]==='cmd.exe') {
        const stop=spawn('taskkill.exe',['/pid',String(child.pid),'/t','/f'],{windowsHide:true,stdio:'ignore'})
        stop.on('error',()=>child.kill())
      } else child.kill()
    },500).unref()
  }
  try {
    await request('initialize',{protocolVersion:'2025-06-18',capabilities:{},clientInfo:{name:'GameDoctor',version:'0.1.0'}})
    send({method:'notifications/initialized'})
    const {tools}=await request('tools/list',{})
    async function call(name,args) {
      const result=await request('tools/call',{name,arguments:args})
      const text=result.content?.filter(c=>c.type==='text').map(c=>c.text).join('\n')
      if(result.isError) throw Error('Studio rejected '+name+': '+text?.slice(0,300))
      return text || JSON.stringify(result.structuredContent)
    }
    return {
      close,
      list:()=>call('list_roblox_studios',{}),
      async capture(studio,root) {
        if(typeof studio!=='string'||!validId(studio)) throw Error('Explicit Studio ID required')
        const props=tools.find(t=>t.name==='execute_luau')?.inputSchema?.properties
        const field=['code','source','script','luau','code_to_execute','luau_code'].find(k=>props?.[k])
        if(!field||!props.studio_id||!props.datamodel_type) throw Error('Incompatible Studio MCP schema. Need execute_luau with explicit studio_id and datamodel_type.')
        const modes=props.datamodel_type.enum
        const edit=modes?modes.find(v=>String(v).toLowerCase()==='edit'):'Edit'
        if(!edit) throw Error('Studio Edit mode unavailable')
        const output=await call('execute_luau',{studio_id:studio,datamodel_type:edit,[field]:probe(root)})
        const data=decode(output)
        const expected=rootId(root)
        if(data.root!==expected || !scene(data).size) throw Error('Unexpected scan root or empty result')
        return {...data,studio}
      }
    }
  } catch(e) {close();throw e}
}

export const validId=id=>/^[a-zA-Z0-9_{}.-]{1,180}$/.test(id)&&!/^all$/i.test(id)

function decode(value,depth=0) {
  if(depth>5) throw Error('Nested response too deep')
  if(value?.schema===1) return value
  if(typeof value==='string') {
    const s=value.trim()
    let json
    try {json=JSON.parse(s)} catch {
      const start=s.indexOf('{'),end=s.lastIndexOf('}')
      if(start>=0&&end>start) try {json=JSON.parse(s.slice(start,end+1))} catch {}
    }
    if(json!==undefined) return decode(json,depth+1)
  } else if(value && typeof value==='object') {
    for(const child of Object.values(value)) {
      try {return decode(child,depth+1)} catch {}
    }
  }
  throw Error('Incomplete Studio result. Try a smaller root. No snapshot written.')
}
