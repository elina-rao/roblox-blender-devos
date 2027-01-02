import test from 'node:test'
import assert from 'node:assert/strict'
import fs from 'node:fs'
import vm from 'node:vm'
import {html} from '../src/report.mjs'
import {compare} from '../src/engine.mjs'

class Element {
  constructor(tag) {
    this.tag=tag
    this.children=[]
    this.attrs={}
    this.classList={toggle:()=>{}}
  }
  setAttribute(k,v){this.attrs[k]=String(v)}
  replaceChildren(){this.children=[]}
  appendChild(e){this.children.push(e)}
}
test('self-contained report: render, select, filter and escape names',()=>{
  const [a,b,c]=['before','after','policy'].map(n=>JSON.parse(fs.readFileSync(new URL('../examples/'+n+'.json',import.meta.url))))
  a.place=b.place='</script><script>neverRun()</script>'
  const out=html(a,b,c,compare(a,b,c))
  assert.equal(out.match(/<script>/g).length,1)
  const nodes=Object.fromEntries([...out.matchAll(/ id="(\w+)"/g)].map(([,id])=>[id,new Element(id)]))
  const document={createElement:t=>new Element(t),createElementNS:(_,t)=>new Element(t),getElementById:id=>nodes[id]}
  vm.runInNewContext(out.split('<script>')[1].split('</script>')[0],{document},{timeout:2000})
  assert.equal(nodes.title.textContent,a.place)
  assert.equal(nodes.list.children.length,3)
  nodes.list.children[1].onclick()
  assert.match(nodes.detail.children[0].textContent,/Glass/)
  nodes.modes.children[0].onclick()
  assert.equal(nodes.plan.children.filter(e=>e.tag==='polygon').length,13)
  nodes.tabs.children[1].onclick()
  assert.equal(nodes.list.children.length,4)
  nodes.modes.children[2].onclick()
  assert.equal(nodes.plan.children.filter(e=>e.tag==='polygon').length,16)
  for(const e of nodes.plan.children) assert.doesNotMatch(e.attrs.points||'',/NaN|Infinity/)
})
