export function html(before,after,cfg,report) {
  const data=JSON.stringify({before,after,cfg,report}).replaceAll('<','\\u003c')
  return `<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'">
<title>GameDoctor · Spatial review</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f3f5f7;color:#182839;font:15px/1.5 system-ui,sans-serif}
main,header div{max-width:1240px;margin:auto;padding:0 4%}
header{background:#102836;color:white}header div,.row,.controls{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}
header div{height:68px;font-size:21px;letter-spacing:-.6px;font-weight:720}header i{display:inline-block;background:#69ebc1;color:#102836;border-radius:8px;text-align:center;width:32px;line-height:32px;font-style:normal;margin-right:10px}
small,.tag{font:600 11px/1.6 ui-monospace,monospace;letter-spacing:1px;text-transform:uppercase}
header small{color:#adbfcd}h1{font-size:clamp(24px,3.1vw,40px);margin:0;letter-spacing:-1.3px;overflow-wrap:anywhere}
h2{font-size:17px;margin:0}p{margin:4px 0;color:#596c7d;font-size:13px;overflow-wrap:anywhere}
.title{margin:30px 0 20px}.tag{padding:6px 10px;border-radius:6px;background:#dbf4ee;color:#146653}
.error,.FAIL{color:#b22b27;background:#ffebe7}.warning,.REVIEW{color:#90510c;background:#fff0d6}
.grid{display:grid;grid-template-columns:1.85fr 1fr;gap:18px}.card,.stats{background:white;border:1px solid #d9e1e6;border-radius:14px;overflow:hidden}
.stats{display:grid;grid-template-columns:repeat(5,1fr);margin-bottom:18px}.stats div{padding:14px 20px;border-right:1px solid #e8edf1}
.stats b{display:block;font-size:26px;line-height:1.2}.stats small{color:#536477}
.controls,.pad{padding:16px 19px}.controls{border-bottom:1px solid #e1e6ea}
button{cursor:pointer;font:inherit;color:inherit;border:0;background:white}button:hover{background:#f3f8f8}
nav{display:flex;border-radius:7px;background:#edf1f4;padding:3px}nav button{background:transparent;padding:5px 11px;font-size:12px;font-weight:600;border-radius:5px}nav button.active{background:#153745;color:white}
svg{width:100%;height:auto;display:block;background:#f7fafb}polygon{vector-effect:non-scaling-stroke}
.legend{font-size:12px;color:#4c6072;display:flex;gap:17px;flex-wrap:wrap;padding:15px 19px;border-top:1px solid #e1e6ea}
.legend span:before{content:"";background:var(--c);display:inline-block;width:10px;height:10px;margin-right:6px;border-radius:2px}
#list{max-height:465px;overflow:auto}.item{text-align:left;display:block;width:100%;padding:16px 20px;border-bottom:1px solid #e2e8ec;overflow-wrap:anywhere}
.item.active{background:#eff8f6;box-shadow:inset 4px 0 #11836f}.item strong{display:block;margin:7px 0 2px}.item .tag{font-size:10px;padding:3px 6px}
.item span:last-child{font:12px/1.5 monospace;color:#536477}.detail{border-top:1px solid #e2e8ec;background:#fcfdfd}
footer{margin:16px 0 30px;color:#536477;font-size:12px}
@media(max-width:800px){.grid{grid-template-columns:1fr}.stats div{padding:9px 5px;text-align:center}.stats small{font-size:9px;letter-spacing:0}.stats b{font-size:21px}header small{font-size:9px}.title{margin-top:18px}}
</style>
<header><div><span><i>✚</i>GameDoctor</span><small>Spatial review / 0.1</small></div></header>
<noscript>Open this local report in a JavaScript-enabled browser for the site plan.</noscript><main><div class="row title"><div><h1 id="title"></h1><p id="root"></p></div><span id="verdict"></span></div>
<section class="stats" id="stats"></section>
<div class="grid"><section class="card"><div class="controls"><h2>Site plan</h2><nav id="modes"></nav></div>
<svg id="plan" viewBox="0 0 760 440" role="img" aria-label="Top view of part bounds"></svg>
<div class="legend"><span style="--c:#92a9bb">Solid</span><span style="--c:#11a78a">Changed</span><span style="--c:#c84237">Error</span><span style="--c:#4184ce">Clearance zone</span></div>
<div class="pad detail" id="detail"></div></section>
<section class="card"><div class="controls"><h2>Inspection</h2><nav id="tabs"></nav></div><div id="list"></div></section></div>
<footer>Top view · X right, Z down · World units in studs. Dashed outlines show prior bounds in Overlay. Select a row to locate a part. Box checks only, not a playtest.</footer>
</main>
<script>const data=${data};(${viewer.toString()})(data)</script></html>`
}

function viewer({before,after,cfg,report:r}) {
  const $=id=>document.getElementById(id)
  function add(el,tag,str,cls='') {
    const e=document.createElement(tag)
    e.className=cls;e.textContent=str;el.appendChild(e);return e
  }
  $('title').textContent=after.place
  $('root').textContent=after.root+'   /   '+cfg.studs+' stud tolerance'
  $('verdict').textContent=r.verdict
  $('verdict').className='tag '+r.verdict
  for(const k of ['parts','changed','errors','warnings','existing']) {
    const d=add($('stats'),'div','')
    add(d,'small',k);add(d,'b',r.summary[k])
  }
  let mode='Overlay',tab='Findings'
  const rows=[...r.findings].sort((a,b)=>['error','warning','existing'].indexOf(a.level)-['error','warning','existing'].indexOf(b.level))
  let selected=rows[0]||r.changes[0]
  const changed=new Set(r.changes.map(f=>f.id))
  const errors=new Set(rows.filter(f=>f.level==='error').map(f=>f.id))
  const index=s=>new Map(s.parts.map(p=>[p.id,p]))
  const pre=index(before),post=index(after)
  const ns='http://www.w3.org/2000/svg'
  function shape(type,attrs,txt) {
    const e=document.createElementNS(ns,type)
    for(const [k,v] of Object.entries(attrs)) e.setAttribute(k,v)
    if(txt) e.textContent=txt
    $('plan').appendChild(e);return e
  }
  // Convex hull of eight projected corners, including tilted parts.
  function hull(p) {
    const a=p.axes||[[1,0,0],[0,1,0],[0,0,1]]
    const pts=Array.from({length:8},(_,i)=>[0,2].map(j=>p.pos[j]+a.reduce((v,u,k)=>v+u[j]*p.size[k]*((i>>k&1)-.5),0)))
    pts.sort(([x,y],[u,v])=>x-u||y-v)
    function half(ps) {
      const h=[]
      for(const c of ps) {
        while(h.length>1) {
          const b=h.at(-1),a=h.at(-2)
          if((b[0]-a[0])*(c[1]-a[1])>(b[1]-a[1])*(c[0]-a[0])) break
          h.pop()
        }
        h.push(c)
      }
      h.pop();return h
    }
    return [...half(pts),...half(pts.reverse())]
  }
  const all=[...before.parts,...after.parts,...cfg.zones]
  const points=new Map(all.map(p=>[p,hull(p)]))
  const limits=[Infinity,Infinity,-Infinity,-Infinity]
  for(const pts of points.values()) for(const pt of pts) for(let j=0;j<2;j++) {
    limits[j]=Math.min(limits[j],pt[j]);limits[j+2]=Math.max(limits[j+2],pt[j])
  }
  const [l,t,u,v]=limits,s=Math.min(680/(u-l),345/(v-t))
  const xy=([x,z])=>[380+(x-(l+u)/2)*s,220+(z-(t+v)/2)*s]
  function draw() {
    $('plan').replaceChildren()
    for(let x=0;x<760;x+=24) shape('path',{d:'M'+x+' 0v440',stroke:'#e7eef2'})
    for(let y=0;y<440;y+=24) shape('path',{d:'M0 '+y+'h760',stroke:'#e7eef2'})
    function poly(p,color,opacity,dashed=false,width=1.5) {
      shape('polygon',{points:points.get(p).map(xy).join(' '),stroke:color,fill:color,'fill-opacity':opacity,'stroke-width':width,'stroke-dasharray':dashed?'5 4':'none'})
    }
    const parts=mode==='Before'?before.parts:after.parts
    for(const p of parts) poly(p,mode==='Before'?'#7895aa':errors.has(p.id)?'#c84237':changed.has(p.id)?'#11a78a':'#7895aa',p.solid ? .36 : .09)
    if(mode==='Overlay') for(const p of before.parts) if(changed.has(p.id)) poly(p,'#354552',0,true)
    for(const z of cfg.zones) {
      poly(z,'#4184ce',.08,true)
      const [x,y]=xy([z.pos[0],z.pos[2]])
      shape('text',{x,y:y-7,'text-anchor':'middle',fill:'#19548c','font-size':13,'font-weight':650,stroke:'white','stroke-width':3,'paint-order':'stroke'},z.id)
    }
    $('detail').replaceChildren()
    if(!selected) {add($('detail'),'p','No changes detected.');return}
    const id=selected.id
    const part=(mode==='Before'?pre:post).get(id)
    if(part) {
      poly(part,'#102836',0,false,3)
      const [x,y]=xy([part.pos[0],part.pos[2]])
      shape('circle',{cx:x,cy:y,r:6,fill:'#102836',stroke:'white','stroke-width':2})
    }
    add($('detail'),'strong',id)
    const fmt=p=>p?'('+p.pos.map(n=>+n.toFixed(3)).join(', ')+')':'absent'
    add($('detail'),'p','XYZ   '+fmt(pre.get(id))+'   →   '+fmt(post.get(id)))
    if(selected.fields) add($('detail'),'p',JSON.stringify(selected.fields))
    if(selected.other) add($('detail'),'p','Same bounds as '+selected.other)
  }
  function nav(id,opts,current,cb) {
    $(id).replaceChildren()
    for(const opt of opts) add($(id),'button',opt,opt===current?'active':'').onclick=()=>{cb(opt);render()}
  }
  function render() {
    nav('modes',['Before','Overlay','After'],mode,x=>mode=x)
    nav('tabs',['Findings','Changes'],tab,x=>tab=x)
    const list=$('list')
    list.replaceChildren()
    const items=tab==='Findings'?rows:r.changes
    if(!items.length) add(list,'p','No '+tab.toLowerCase()+'.','pad')
    for(const f of items) {
      const row=add(list,'button','','item'+(selected===f?' active':''))
      add(row,'span',f.level||f.scope,'tag '+(f.level||''))
      add(row,'strong',(f.kind||Object.keys(f.fields).join(', '))+(f.zone?' · '+f.zone:''))
      add(row,'span',f.id)
      row.onclick=()=>{selected=f;for(const b of list.children) b.classList.toggle('active',b===row);draw()}
    }
    draw()
  }
  render()
}
