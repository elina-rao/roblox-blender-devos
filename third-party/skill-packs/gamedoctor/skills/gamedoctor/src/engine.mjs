const dot = (a,b) => a.reduce((s,x,i)=>s+x*b[i],0)
const sub = (a,b) => a.map((x,i)=>x-b[i])
const cross = ([x,y,z],[u,v,w]) => [y*w-z*v,z*u-x*w,x*v-y*u]
const basis = [[1,0,0],[0,1,0],[0,0,1]]
const round = n => Math.round(n*10000)/10000
const vector = a => Array.isArray(a) && a.length===3 && a.every(n=>Number.isFinite(n)&&Math.abs(n)<=1e8)
const valid = (ok,why) => {if(!ok) throw Error(why)}
const label = s => typeof s==='string' && s.length>0 && s.length<=2048 && !/[\x00-\x1f\x7f]/.test(s)
const path = s => label(s) && s.startsWith('/Workspace/') && !s.includes('//') && !s.endsWith('/')
const under = (s,p) => s===p || s.startsWith(p+'/')

function box(p) {
  valid(vector(p.pos)&&vector(p.size)&&p.size.every(x=>x>0),'Invalid box: '+p.id)
  const axes = p.axes===undefined ? basis : p.axes
  valid(Array.isArray(axes)&&axes.length===3&&axes.every(vector)
    && axes.every(a=>Math.abs(dot(a,a)-1)<0.0001)
    && Math.abs(dot(axes[0],axes[1]))<0.0001
    && Math.hypot(...sub(cross(axes[0],axes[1]),axes[2]))<0.0001,'Invalid rotation: '+p.id)
  return {...p,axes}
}

export function scene(raw) {
  valid(raw?.schema===1 && label(raw.place) && label(raw.root) &&
    (raw.root==='/Workspace'||path(raw.root)) && Array.isArray(raw.parts),'Invalid or incomplete scene')
  const seen = new Map()
  for(const p of raw.parts) {
    valid(path(p.id)&&under(p.id,raw.root)&&!seen.has(p.id),'Invalid or duplicate part ID: '+p.id)
    valid(typeof p.solid==='boolean' && Number.isFinite(p.alpha)&&p.alpha>=0&&p.alpha<=1,'Invalid collision or transparency: '+p.id)
    seen.set(p.id,box(p))
  }
  return seen
}

export function policy(raw={}) {
  valid(raw && typeof raw==='object'&&!Array.isArray(raw),'Invalid policy')
  const cfg={studs:0.02,degrees:0.25,allow:[],protect:[],zones:[],...raw}
  valid(Object.keys(cfg).every(k=>['studs','degrees','allow','protect','zones'].includes(k)),'Unknown policy field')
  valid([cfg.studs,cfg.degrees].every(n=>Number.isFinite(n)&&n>=0),'Invalid tolerance')
  for(const a of [cfg.allow,cfg.protect]) valid(Array.isArray(a)&&a.every(path),'Invalid scope')
  const names=new Set()
  valid(Array.isArray(cfg.zones),'Invalid zones')
  for(const z of cfg.zones) {
    valid(label(z.id)&&!names.has(z.id),'Invalid or duplicate zone')
    names.add(z.id)
    box(z)
  }
  return cfg
}

// Separating-axis test on two oriented boxes. Face contact is not penetration.
export function overlaps(a,b) {
  const delta=sub(a.pos,b.pos)
  const radius = (p,n)=>p.axes.reduce((r,u,i)=>r+Math.abs(dot(u,n))*p.size[i]/2,0)
  for(const axis of [...a.axes,...b.axes,...a.axes.flatMap(x=>b.axes.map(y=>cross(x,y)))]) {
    const norm=Math.hypot(...axis)
    if(norm<1e-7) continue
    const n=axis.map(x=>x/norm)
    if(Math.abs(dot(delta,n))>=radius(a,n)+radius(b,n)-1e-5) return false
  }
  return true
}

function angle(a,b) {
  const trace=a.axes.reduce((s,v,i)=>s+dot(v,b.axes[i]),0)
  const skew=a.axes.map((v,i)=>cross(v,b.axes[i])).reduce((x,y)=>x.map((v,i)=>v+y[i]))
  return Math.atan2(Math.hypot(...skew),trace-1)*180/Math.PI
}
function duplicates(map) {
  const first=new Map(), pairs=new Map()
  for(const id of [...map.keys()].sort()) {
    const p=map.get(id)
    if(!p.solid) continue
    const key=JSON.stringify([p.pos,p.size,p.axes])
    if(first.has(key)) pairs.set(id,first.get(key))
    else first.set(key,id)
  }
  return pairs
}

export function compare(before,after,rules={}) {
  const a=scene(before), b=scene(after), cfg=policy(rules)
  valid(before.place===after.place&&before.root===after.root,'Different place or scan root')
  const ids=[...new Set([...a.keys(),...b.keys()])].sort()
  valid(before.studio===after.studio,'Different Studio IDs')
  valid(ids.length>0,'Empty comparison')
  for(const prefix of [...cfg.protect,...cfg.allow]) {
    valid(ids.some(id=>under(id,prefix)),'Scope matched no parts: '+prefix)
  }
  const changes=[], findings=[], resolved=[]
  const zones=cfg.zones.map(box)
  const oldPairs=duplicates(a), newPairs=duplicates(b)
  for(const id of ids) {
    const x=a.get(id),y=b.get(id)
    const fields={}
    if(!x || !y) fields.existence=y?'added':'removed'
    else {
      const d=sub(y.pos,x.pos),theta=angle(x,y)
      if(Math.hypot(...d)>cfg.studs+1e-9) fields.delta=d.map(round)
      if(theta>cfg.degrees+1e-9) fields.degrees=round(theta)
      if(Math.max(...sub(y.size,x.size).map(Math.abs))>cfg.studs+1e-9) fields.size=y.size
      if(x.solid!==y.solid) fields.solid=y.solid
      if(Math.abs(x.alpha-y.alpha)>0.001) fields.alpha=round(y.alpha)
    }
    if(Object.keys(fields).length) {
      const scope=cfg.protect.some(p=>under(id,p))?'protected':
        cfg.allow.some(p=>under(id,p))?'allowed':'unexpected'
      changes.push({id,scope,fields})
      if(scope!=='allowed') findings.push({level:scope==='protected'?'error':'warning',kind:scope,id,fields})
    }
    for(const z of zones) {
      const blocked=p=>p?.solid && overlaps(p,z)
      const prior=blocked(x), current=blocked(y)
      if(current) {
        const invisible=y.alpha>=0.99
        const fresh=!prior || (invisible && x.alpha<0.99)
        findings.push({level:fresh?'error':'existing',kind:invisible?'invisible blocker':'blocker',zone:z.id,id})
      } else if(prior) resolved.push({id,zone:z.id})
    }
    if(newPairs.has(id)) findings.push({level:oldPairs.get(id)===newPairs.get(id)?'existing':'warning',
      kind:'identical solid bounds',id,other:newPairs.get(id)})
  }
  const count=level=>findings.filter(f=>f.level===level).length
  const summary={parts:b.size,changed:changes.length,errors:count('error'),warnings:count('warning'),existing:count('existing'),cleared:resolved.length}
  const verdict=summary.errors?'FAIL':summary.warnings?'REVIEW':'PASS'
  return {verdict,summary,changes,findings,resolved}
}
