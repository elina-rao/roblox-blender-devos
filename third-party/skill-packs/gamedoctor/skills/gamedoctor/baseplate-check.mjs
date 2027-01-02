import {createInterface} from 'node:readline/promises'
import {stdin,stdout} from 'node:process'
import {pathToFileURL} from 'node:url'
import {connect,validId} from './src/studio.mjs'
import {compare,scene} from './src/engine.mjs'

const root='/Workspace/Baseplate'
function windows(text) {
  let studios
  try {studios=JSON.parse(text)?.studios}
  catch {throw Error('Expected a structured Studio list. No capture attempted.')}
  if(!Array.isArray(studios)||!studios.length) throw Error('No Studio windows available.')
  return studios
}
function target(text,id) {
  const matches=windows(text).filter(s=>s.id===id)
  const s=matches[0]
  if(!validId(id)||matches.length!==1||s.mode!=='Edit'||s.persistedToCloud!==false||
     s.file||Number(s.placeId??0)!==0||Number(s.universeId??0)!==0)
    throw Error('Expected a unique, unsaved Studio in Edit mode. No capture attempted.')
  return s.name
}
export async function run(client,ask,log) {
  const listing=await client.list()
  windows(listing)
  log('Local Studio list. Do not share private window names.')
  log(listing.replace(/[\x00-\x09\x0b-\x1f\x7f-\x9f]/g,''))
  log('Use only a NEW blank Baseplate. If the target is unclear, press Enter to stop.')
  const id=(await ask('Paste the exact studio_id of the NEW blank Baseplate: ')).trim()
  const name=target(listing,id)
  if((await ask('Confirm '+id+' is your NEW blank Baseplate by typing BASEPLATE: ')).trim()!=='BASEPLATE') throw Error('Cancelled. No capture attempted.')
  const read=async()=>{
    if(target(await client.list(),id)!==name) throw Error('Studio window changed. Stopping.')
    const data=await client.capture(id,root)
    if(data.studio!==id||data.root!==root||!data.place.startsWith('0:')||scene(data).size!==1||data.parts[0].id!==root)
      throw Error('Expected one Baseplate part in an unpublished place. Stopping.')
    return data
  }
  const before=await read()
  const after=await read()
  const rules={protect:[root]}
  const clean=compare(before,after,rules)
  if(clean.verdict!=='PASS'||clean.summary.changed) throw Error('The two live readings differ.')
  log('PASS  Two read-only Studio captures agree for /Workspace/Baseplate.')
  const copy=structuredClone(after)
  copy.parts[0].pos[0]+=0.4
  const moved=compare(before,copy,rules)
  if(moved.verdict!=='FAIL'||moved.findings[0]?.fields?.delta?.[0]!==0.4)
    throw Error('Simulated shift was not detected.')
  log('PASS  +0.4 stud X shift detected in a memory-only copy.')
  log('Finished. No Studio edits, saves, uploads or snapshot files.')
}

async function start() {
  const rl=createInterface({input:stdin,output:stdout})
  let client
  try {
    console.log('GameDoctor 0.1.0 | New Baseplate only | read-only')
    client=await connect()
    await run(client,q=>rl.question(q),console.log)
  } catch(error) {
    console.error('STOP:',JSON.stringify(error.message))
    process.exitCode=2
  } finally {client?.close();rl.close()}
}
if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href) await start()
