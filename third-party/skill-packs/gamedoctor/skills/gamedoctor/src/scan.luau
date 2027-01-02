-- GameDoctor read-only probe. The client supplies one exact name per root segment.
local route = {--[[ROUTE]]}
local http = game:GetService("HttpService")
local function encode(name)
    assert(#name > 0 and not name:find("%c"), "Empty or control character in object name")
    return (name:gsub("%%","%%25"):gsub("/","%%2F"):gsub("#","%%23"))
end
local function vec(v) return {v.X, v.Y, v.Z} end
local node = workspace
local prefix = "/Workspace"
for _, name in ipairs(route) do
    local match
    for _, child in ipairs(node:GetChildren()) do
        if child.Name == name then
            assert(not match, "Ambiguous root. Choose a uniquely named folder")
            match = child
        end
    end
    assert(match, "Missing scan root")
    node = match
    prefix = prefix .. "/" .. encode(name)
end
local parts = {}
local function visit(item, id)
    if item:IsA("BasePart") and not item:IsA("Terrain") then
        local cf = item.CFrame
        table.insert(parts, {
            id=id, pos=vec(cf.Position), size=vec(item.Size),
            axes={vec(cf.XVector),vec(cf.YVector),vec(cf.ZVector)},
            solid=item.CanCollide, alpha=item.Transparency
        })
        assert(#parts <= 5000, "Over 5000 parts. Narrow the root")
    end
    local children, counts, seen = item:GetChildren(), {}, {}
    for _,v in ipairs(children) do counts[v.Name]=(counts[v.Name] or 0)+1 end
    for _,v in ipairs(children) do
        local name = v.Name
        seen[name]=(seen[name] or 0)+1
        local suffix=counts[name]>1 and ("#"..seen[name]) or ""
        visit(v,id.."/"..encode(name)..suffix)
    end
end
visit(node,prefix)
assert(#parts>0, "No BaseParts under this root")
return http:JSONEncode({schema=1,place=tostring(game.PlaceId)..":"..game.Name,root=prefix,parts=parts})
