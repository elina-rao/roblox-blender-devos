-- Engine-independent checks for the Lua-compatible probe. Run from the repository.
local f=assert(io.open("src/scan.luau","r"))
local code=f:read("*a")
f:close()
local function run(root)
    return assert(load((code:gsub("%-%-%[%[ROUTE%]%]",root))))()
end
local function vec(x,y,z) return {X=x,Y=y,Z=z} end
local function obj(name,children)
    return {Name=name,GetChildren=function()return children or {} end,
        IsA=function(_,k)return k=="BasePart" and not children end,
        CFrame={Position=vec(1,2,3),XVector=vec(1,0,0),YVector=vec(0,1,0),ZVector=vec(0,0,1)},
        Size=vec(4,5,6),Transparency=1,CanCollide=true}
end
game={PlaceId=100, Name="Fixture",GetService=function(_,name)
    assert(name=="HttpService")
    return {JSONEncode=function(_,t)return t end}
end}
workspace=obj("Workspace",{obj("Block",{obj("A/B#%"),obj("Tree"),obj("Tree")})})
local s=run('"Block"')
assert(s.place=="100:Fixture" and #s.parts==3)
assert(s.parts[1].id=="/Workspace/Block/A%2FB%23%25")
assert(s.parts[2].id=="/Workspace/Block/Tree#1" and s.parts[3].id=="/Workspace/Block/Tree#2")
assert(s.parts[1].solid and s.parts[1].alpha==1 and s.parts[1].pos[2]==2)
assert(not pcall(run,'"Unknown"'))
workspace=obj("Workspace",{obj("Block"),obj("Block")})
assert(not pcall(run,'"Block"'))
print("Probe mock passed")
