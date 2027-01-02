import {createInterface} from 'node:readline'
import fs from 'node:fs'
const data=fs.readFileSync(new URL('../examples/before.json',import.meta.url),'utf8')
const mode=process.argv[2]
for await (const line of createInterface({input:process.stdin})) {
  const {id,method,params}=JSON.parse(line)
  if(id===undefined) continue
  let result={}
  if(method==='tools/list') result={tools:[{name:'execute_luau',inputSchema:{properties:mode==='legacy'?{}:{studio_id:{},source:{},datamodel_type:{enum:['edit','client']}}}}]}
  if(method==='tools/call') {
    if(mode==='silent') continue
    const a=params.arguments
    if(params.name==='list_roblox_studios') result={content:[{type:'text',text:'id: test'}]}
    else if(params.name==='execute_luau'&&a.source.includes('local route = {"Block"}')&&a.studio_id==='test'&&a.datamodel_type==='edit')
      result={content:[{type:'text',text:mode==='truncated'?data.slice(0,-50):JSON.stringify({result:data})}]}
    else result={isError:true,content:[{type:'text',text:'unexpected request'}]}
  }
  console.log(JSON.stringify({jsonrpc:'2.0',id,result}))
}
