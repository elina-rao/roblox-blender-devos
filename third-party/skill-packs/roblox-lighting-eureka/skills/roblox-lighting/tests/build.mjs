// Puts the kit, stand-ins for Roblox and the tests into one file for the Luau Playground.
//   node tests/build.mjs out.luau
// Then https://play.luau.org : paste out.luau, choose "No Check", Run. The last line should say "0 failed".
// The stand-ins know Roblox's real list of classes and members (fetched below), so a wrong name in the kit fails.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const kit = path.join(here, '../scripts');
const DUMP = 'https://raw.githubusercontent.com/MaximumADHD/Roblox-Client-Tracker/roblox/API-Dump.json';
const need = new Set('Instance Object Lighting Atmosphere PostEffect BloomEffect ColorCorrectionEffect SunRaysEffect DepthOfFieldEffect ColorGradingEffect Clouds Light PointLight SpotLight SurfaceLight Part FormFactorPart BasePart PVInstance Attachment Model WorldRoot Workspace Terrain Beam FaceInstance Decal SurfaceAppearance SurfaceGui SurfaceGuiBase LayerCollector GuiBase2d GuiBase ObjectValue ValueBase Camera RunService CollectionService GuiService Players ServerStorage ChangeHistoryService Stats Folder BlurEffect Sky'.split(' '));

const answer = await fetch(DUMP);
if (!answer.ok) throw new Error(`API list: ${answer.status}`);
const classes = (await answer.json()).Classes.filter(c => need.has(c.Name));
const read = file => fs.readFileSync(file, 'utf8');

let out = 'local API={' + classes.map(c => {
	const parent = c.Superclass === '<<<ROOT>>>' ? 'nil' : `"${c.Superclass}"`;
	return `${c.Name}={super=${parent},m={${c.Members.map(m => `["${m.Name}"]="${m.MemberType[0]}"`).join(',')}}}`;
}).join(',') + '}\n';
out += 'local STUDIO=true\nlocal RESTRICT={LightingStyle=true,PrioritizeLightingQuality=true,LightAttenuationMode=true}\n';
out += read(path.join(here, 'stubs.luau'));
out += '\nlocal MODS,CACHE={}, {}\nlocal function require(n) if CACHE[n]==nil then CACHE[n]=MODS[n]() end return CACHE[n] end\n';
out += 'local script={Parent=setmetatable({}, {__index=function(_,k) return k end})}\n';
for (const file of fs.readdirSync(kit).filter(f => f.endsWith('.luau'))) {
	const body = read(path.join(kit, file)).replace(/^--!strict/, '').replace(/^export type/gm, 'type');
	out += `MODS.${file.replace('.luau', '')}=function()\n${body}\nend\n`;
}
// The example in references/kit.md is run too.
const example = [...read(path.join(here, '../references/kit.md')).matchAll(/```lua\r?\n([\s\S]*?)```/g)].map(m => m[1]);
out += `local function EXAMPLE_CLIENT()\n${example[0]}\nend\nlocal function EXAMPLE_SERVER()\n${example[1]}\nend\nlocal Shots\n`;
out += read(path.join(here, 'tests.luau'));
fs.writeFileSync(process.argv[2] ?? 'out.luau', out);
console.log(`${out.length} characters`);
