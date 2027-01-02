-- Test stubs: enough of Roblox to run the kit. Unknown members error, using the real API list (API table).
local T = 1000
local os = { clock = function() return T end }
local realTypeof = typeof
local function typeof(v) if type(v)=="table" then local m=getmetatable(v); if m and rawget(m,"__name") then return rawget(m,"__name") end end return realTypeof(v) end
local function value(name, ctor) local m={__name=name}; m.__index=m; return m end
local C3=value("Color3"); C3.__eq=function(a,b) return a.R==b.R and a.G==b.G and a.B==b.B end
C3.__tostring=function(c) return `{c.R}, {c.G}, {c.B}` end
function C3.Lerp(a,b,t) return setmetatable({R=a.R+(b.R-a.R)*t,G=a.G+(b.G-a.G)*t,B=a.B+(b.B-a.B)*t},C3) end
local Color3={new=function(r,g,b) return setmetatable({R=r or 0,G=g or 0,B=b or 0},C3) end}
Color3.fromRGB=function(r,g,b) return Color3.new(r/255,g/255,b/255) end
local V3={__name="Vector3"}
local function vec(x,y,z) return setmetatable({X=x,Y=y,Z=z},V3) end
V3.__index=function(v,k) if k=="Magnitude" then return math.sqrt(v.X^2+v.Y^2+v.Z^2) elseif k=="Unit" then local m=math.sqrt(v.X^2+v.Y^2+v.Z^2); return vec(v.X/m,v.Y/m,v.Z/m) end return rawget(V3,k) end
V3.__add=function(a,b) return vec(a.X+b.X,a.Y+b.Y,a.Z+b.Z) end
V3.__sub=function(a,b) return vec(a.X-b.X,a.Y-b.Y,a.Z-b.Z) end
V3.__mul=function(a,b) if type(b)=="number" then return vec(a.X*b,a.Y*b,a.Z*b) end return vec(a*b.X,a*b.Y,a*b.Z) end
V3.__div=function(a,b) return vec(a.X/b,a.Y/b,a.Z/b) end
local Vector3={new=function(x,y,z) return vec(x or 0,y or 0,z or 0) end, zero=vec(0,0,0), yAxis=vec(0,1,0), zAxis=vec(0,0,1)}
local CF={__name="CFrame"}; CF.__index=CF
function CF.PointToObjectSpace(c,p) return p-c.Position end
function CF.GetComponents(c) return c.Position.X,c.Position.Y,c.Position.Z,1,0,0,0,1,0,0,0,1 end
local function cf(p,look) return setmetatable({Position=p,LookVector=look or vec(0,0,-1),RightVector=vec(1,0,0),UpVector=vec(0,1,0)},CF) end
local CFrame={new=function(x,y,z) if type(x)=="table" then return cf(x) end return cf(vec(x or 0,y or 0,z or 0)) end,
 lookAt=function(a,b,up) local d=(b-a).Unit; assert(up,"up given"); assert(math.abs(d.X*up.X+d.Y*up.Y+d.Z*up.Z)<0.999,"lookAt with parallel up"); return cf(a,d) end}
local ENUMS={LightingStyle={"Realistic","Soft"},TonemapperPreset={"Default","Retro"},LightAttenuationMode={"Legacy","Realistic"},Material={"Neon","Concrete"},NormalId={"Front","Bottom","Top"},FinishRecordingOperation={"Commit","Cancel"},ModelLevelOfDetail={"Automatic","SLIM"},CameraType={"Custom","Scriptable"}}
local EI={__name="EnumItem",__tostring=function(e) return e.full end}
local Enum={}
for n,items in ENUMS do local s={}; for _,i in items do s[i]=setmetatable({Name=i,full=`Enum.{n}.{i}`},EI) end; Enum[n]=setmetatable(s,{__index=function(_,k) error("no enum "..n.."."..k) end}) end
local ColorSequence={new=function(c) return {c=c} end}
local NumberSequence={new=function(c) return {c=c} end}
local NumberSequenceKeypoint={new=function(t,v) assert(t>=0 and t<=1); return {t=t,v=v} end}
local RaycastParams={new=function() return {} end}

local function signal() local s={list={}}; function s:Connect(f) local c={on=true}; s.list[c]=f; function c:Disconnect() s.list[c]=nil end; return c end
 function s:Fire(...) local l=table.clone(s.list); for _,f in l do f(...) end end; function s:Wait() return s.onWait and s.onWait() end; return s end

local DEFAULTS={Lighting={ClockTime=15.5,GeographicLatitude=-30,Brightness=2,Ambient=Color3.fromRGB(20,20,20),OutdoorAmbient=Color3.fromRGB(90,90,95),ColorShift_Top=Color3.new(),ColorShift_Bottom=Color3.new(),ExposureCompensation=0,EnvironmentDiffuseScale=1,EnvironmentSpecularScale=1,ShadowSoftness=.2,GlobalShadows=true,FogEnd=100000,LightingStyle=Enum.LightingStyle.Realistic,PrioritizeLightingQuality=true,LightAttenuationMode=Enum.LightAttenuationMode.Legacy,AmbientOcclusionIntensity=1},
 Atmosphere={Density=.395,Offset=0,Haze=0,Glare=0,Color=Color3.fromRGB(199,170,107),Decay=Color3.fromRGB(92,60,13),StartDistance=0},
 BloomEffect={Enabled=true,Intensity=1,Size=24,Threshold=2},ColorCorrectionEffect={Enabled=true,Brightness=0,Contrast=0,Saturation=0,TintColor=Color3.new(1,1,1),ColorLutIntensity=1},
 SunRaysEffect={Enabled=true,Intensity=.25,Spread=1},DepthOfFieldEffect={Enabled=true,FarIntensity=.75,NearIntensity=.75,FocusDistance=.05,InFocusRadius=10},Clouds={Enabled=true,Cover=.5,Density=.7,Color=Color3.new(1,1,1)},
 ColorGradingEffect={Enabled=true,TonemapperPreset=Enum.TonemapperPreset.Default},
 PointLight={Enabled=true,Brightness=1,Color=Color3.new(1,1,1),Range=8,Shadows=false},SpotLight={Enabled=true,Brightness=1,Color=Color3.new(1,1,1),Range=16,Shadows=false,Angle=90,Face=Enum.NormalId.Front},SurfaceLight={Enabled=true,Brightness=1,Color=Color3.new(1,1,1),Range=16,Shadows=false,Angle=90,Face=Enum.NormalId.Front},
 Part={Position=vec(0,0,0),Size=vec(4,1,2),CastShadow=true,Transparency=0,Material=Enum.Material.Concrete,Color=Color3.new(.5,.5,.5),Anchored=true},
 Attachment={WorldPosition=vec(0,0,0)},Model={LevelOfDetail=Enum.ModelLevelOfDetail.Automatic},Beam={Brightness=1},Decal={EmissiveStrength=1},SurfaceAppearance={EmissiveStrength=1},SurfaceGui={Brightness=1,LightInfluence=1,Enabled=true},
 ObjectValue={},Camera={CameraType=Enum.CameraType.Custom,FieldOfView=70,CFrame=cf(vec(0,5,0))},GuiService={ReducedMotionEnabled=false},Folder={}}
local READONLY={ClassName=true}
local tags,tagSignals={},{}
local I={__name="Instance"}
local function isA(class,want) while class do if class==want then return true end; class=API[class] and API[class].super end return false end
local function has(class,k) while class do local a=API[class]; if not a then return false end; if a.m[k] then return a.m[k] end; class=a.super end return false end
local store=setmetatable({}, {__mode="k"})
local M={}
local writes=0
I.__index=function(self,k)
 local s=store[self]; if k=="ClassName" then return s.class elseif k=="Parent" then return s.parent elseif k=="Name" then return s.name or s.class end
 local kind=has(s.class,k)
 if not kind then for c in s.children do if store[c].name==k then return c end end; error(`{k} is not a valid member of {s.class}`,2) end
 if kind=="P" then
  if k=="CFrame" and s.class=="Part" then local c=cf(s.p.Position); if s.attr.turned then c.RightVector,c.UpVector=vec(0,1,0),vec(-1,0,0) end return c end
  if k=="WorldPosition" and s.p.WorldCFrame then return s.p.WorldCFrame.Position end
  if k=="ExtentsSize" then return s.p.Size end
  if k=="Position" and s.class~="Part" then error("no Position stub") end
  return s.p[k] end
 if M[k] then return M[k] end
 if s.p[k]~=nil then return s.p[k] end
 error(`stub has no {s.class}.{k}`,2)
end
I.__newindex=function(self,k,v)
 local s=store[self]
 if k=="Parent" then if s.parent then store[s.parent].children[self]=nil end; s.parent=v; if v then store[v].children[self]=true end
  for t in s.tags do if tagSignals[t] then if v then tagSignals[t].add:Fire(self) else tagSignals[t].remove:Fire(self) end end end return end
 if k=="Name" then s.name=v return end
 local kind=has(s.class,k); if kind~="P" then error(`{k} is not a valid property of {s.class}`,2) end
 if RESTRICT[k] and s.class=="Lighting" and not STUDIO then error(`The current thread cannot write '{k}' (lacking capability PluginOrOpenCloud)`,2) end
 local was=s.p[k]
 if realTypeof(v)=="string" and typeof(was)=="EnumItem" then local e=string.split(was.full,".")[2]; v=Enum[e][v] end
 if was~=nil and typeof(was)~=typeof(v) then error(`{s.class}.{k}: {typeof(was)} expected, got {typeof(v)}`,2) end
 if type(v)=="number" and v~=v then error("NaN written to "..k,2) end
 if k=="Range" then v=math.min(v,120) end
 writes+=1; s.p[k]=v
end
local function make(class) assert(API[class],"no class "..class); local o=setmetatable({},I); store[o]={class=class,children={},p=table.clone(DEFAULTS[class] or {}),attr={},tags={},attrSig={}}; return o end
local Instance={new=make}
function M.IsA(self,c) return isA(store[self].class,c) end
function M.GetAttribute(self,k) return store[self].attr[k] end
function M.SetAttribute(self,k,v) local s=store[self]; if s.attr[k]==v then return end; s.attr[k]=v; if s.attrSig[k] then s.attrSig[k]:Fire() end end
function M.GetAttributeChangedSignal(self,k) local s=store[self]; s.attrSig[k]=s.attrSig[k] or signal(); return s.attrSig[k] end
function M.GetChildren(self) local o={}; for c in store[self].children do table.insert(o,c) end return o end
function M.GetDescendants(self) local o={}; local function go(x) for c in store[x].children do table.insert(o,c); go(c) end end; go(self); return o end
function M.FindFirstChild(self,n) for c in store[self].children do if c.Name==n then return c end end return nil end
function M.FindFirstChildOfClass(self,n) for c in store[self].children do if c.ClassName==n then return c end end return nil end
function M.FindFirstAncestorOfClass(self,n) local p=store[self].parent; while p do if p.ClassName==n then return p end; p=store[p].parent end return nil end
M.FindFirstAncestorWhichIsA=function(self,n) local p=store[self].parent; while p do if isA(p.ClassName,n) then return p end; p=store[p].parent end return nil end
function M.GetFullName(self) local p=store[self].parent; return (p and M.GetFullName(p).."." or "")..self.Name end
function M.Destroy(self) self.Parent=nil end
local function svc(class,extra) local s=make(class); for k,v in extra or {} do store[s].p[k]=v end return s end
local pre=signal(); pre.onWait=function() T+=1/60; pre:Fire(1/60); return 1/60 end
local function sig(t) tagSignals[t]=tagSignals[t] or {add=signal(),remove=signal()}; return tagSignals[t] end
local workspace=svc("Workspace"); local camera=make("Camera"); store[workspace].p.CurrentCamera=camera
local terrain=make("Terrain"); terrain.Name="Terrain"; terrain.Parent=workspace; store[workspace].p.Terrain=terrain
M.GetServerTimeNow=function() return 1.77e9+T end
local rayHit=nil
M.Raycast=function() return rayHit end
local services={Lighting=svc("Lighting"),RunService=svc("RunService"),CollectionService=svc("CollectionService"),GuiService=svc("GuiService"),Players=svc("Players"),ChangeHistoryService=svc("ChangeHistoryService"),ServerStorage=svc("ServerStorage"),Stats=svc("Stats",{RenderGPUFrameTime=.004,RenderCPUFrameTime=.003,SceneDrawcallCount=500,SceneTriangleCount=9e5,ShadowsDrawcallCount=100,ShadowsTriangleCount=2e5})}
local RUNNING=false
M.IsRunning=function() return RUNNING end
M.Clone=function(self) local s=store[self]; local o=make(s.class); local n=store[o]; n.p=table.clone(s.p); n.attr=table.clone(s.attr); n.tags=table.clone(s.tags); n.name=s.name; for c in s.children do M.Clone(c).Parent=o end return o end
M.PreRender=pre
store[services.RunService].p.PreRender=pre
M.IsDescendantOf=function(self,a) local p=store[self].parent; while p do if p==a then return true end; p=store[p].parent end return false end
M.GetTagged=function(_,t) local o={}; local all=workspace:GetDescendants(); for _,x in services.ServerStorage:GetDescendants() do table.insert(all,x) end; for _,x in all do if store[x].tags[t] then table.insert(o,x) end end return o end
M.AddTag=function(_,x,t) assert(store[x],"AddTag on non-instance"); store[x].tags[t]=true; if store[x].parent and tagSignals[t] then tagSignals[t].add:Fire(x) end end
M.HasTag=function(_,x,t) return store[x].tags[t]==true end
M.GetInstanceAddedSignal=function(_,t) return sig(t).add end
M.GetInstanceRemovedSignal=function(_,t) return sig(t).remove end
local recording=0
M.TryBeginRecording=function(_,n) assert(recording==0,"nested recording"); recording+=1; return n end
M.FinishRecording=function(_,id,op) assert(op); recording-=1 end
services.ReplicatedStorage={LightKit=setmetatable({}, {__index=function(_,k) return k end})}
local game={IsLoaded=function() return true end,GetService=function(_,n) return services[n] or error("no service "..n) end}
local delayed={}
local task={wait=function(s) local e=T+(s or 0); while T<e do T+=1/60; pre:Fire(1/60) end end, delay=function(s,f) table.insert(delayed,{at=T+s,f=f}) end}
pre:Connect(function() for i=#delayed,1,-1 do if delayed[i].at<=T then local d=table.remove(delayed,i); d.f() end end end)
local function run(seconds) task.wait(seconds) end
