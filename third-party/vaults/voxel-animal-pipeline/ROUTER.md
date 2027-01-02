# ROUTER (generated, do not edit)

Made by `python3 _tools/index.py` from every note's frontmatter. Read `AGENTS.md` first.
Search instead of reading: `python3 _tools/find.py "<task in plain words>"` prints the 3 best notes' tl;dr.
`python3 _tools/find.py --read "<note>" "<heading words>"` prints one section.

## Notes by stage

### 01 Character and Story
- [[Biome data files]]: The fields of biomes/<Biome>/animals.json and pack.json that the tools read, with a small example.
- [[Start – Character and Story]]: Give each animal a name, a nature, a short story and one signature detail, and write them into the biome data.

### 02 References and Sheets
- [[Start – References and Sheets]]: Write the sheet prompt, let the user draw the concept sheet by hand in ChatGPT on the vault's blank template and get the user's approval of sheet and size.

### 03 Voxel Model
- [[Atlas pages]]: Why a model gets 4 atlas pages, how to estimate the pages in spec_gen and how to stay at 3 or fewer.
- [[Model conventions]]: The axes, grid, bone, budget, neon and glass rules that spec.json must follow because the kit, the clips and the installer rely on them.
- [[Start – Voxel Model]]: Copy an archetype, write spec_gen.py from the approved sheet and build the voxel model, atlas and rig with tools/voxel/build.py.

### 04 Mutations
- [[Start – Mutations]]: Make the Golden, Crystal and Spectral atlases, the Tint atlas the kit turns into Rainbow, and the 512 px icons.

### 05 Animation
- [[Clip review lessons]]: What blind reviewers reward in calm creature clips, with the numbers that lifted animation scores above 8.5.
- [[Clip templates and bones]]: The three clip templates, the bone names they assume, effect markers and the clipcheck.json fields.
- [[Motion limits and Deep Blue]]: Where the motion limits come from (the Deep Blue baseline), the clip lengths per size class and how motioncheck judges speed and jerk.
- [[Paw slip]]: Why paws slide in Walk or Run, how clipcheck measures the slip against NOMINAL and what fixes it.
- [[Start – Animation]]: Make the six slow, smooth clips from a template and pass the whole gate with tools/anim/finish.py.

### 06 VFX
- [[Effect kinds]]: The fx fields of animals.json and the eleven effect kinds the installer can build.
- [[Start – VFX]]: Give the animal its signature effect as data in animals.json, within the three-tone, burst-based phone budget.
- [[VFX grading]]: Grade effects blind from three Studio snapshots per effect, because one snapshot scores low.

### 07 Grading
- [[Start – Grading]]: Grade model, animation and VFX blind with three Sonnet raters and a weighted median, at most two fix rounds.

### 08 Exports
- [[Start – Exports]]: Export textures, .blend, FBX, GLB and OBJ for other engines and verify every file and atlas page.

### 09 Roblox
- [[Kit v1.1 in a place]]: Put the installed models and VoxelAnimalKit v1.1 into a place so the animals animate, change mutation and fire their effects.
- [[Start – Roblox]]: Upload as Restricted assets after the user's confirmation, then install the animal into Roblox Studio with Rojo and the Studio MCP.

### 10 Skills and Tools
- [[Codex CLI]]: Install Codex CLI, sign in with ChatGPT, and run it without hangs or swapped images (stdin, -i order, parallel runs).
- [[Start – Skills and Tools]]: Where to get every skill, MCP server and program the pipeline needs, which versions were tested, and how _tools/setup.py checks them.

### 20 Animals
- [[Start – Animals]]: One note per animal built with this vault, grouped by biome, with its character, sheet, scores, times and asset ids.

### root
- [[000 Start Here]]: What this vault is, how to set it up in ten minutes, how to build the first animal and how to work on the Claude Pro plan.
- [[AGENTS]]: Rules every AI agent reads first in this vault, kept short on purpose.
- [[Decisions]]: Every big decision with its date, what was decided and why.
- [[Lessons]]: General lessons that change how the next animal is built, one heading per lesson.
- [[Open Questions]]: Questions only the user can decide; AI must not decide them alone.
- [[Symptoms]]: Error or odd result, its cause and the fix that worked, one heading per symptom.

## Keywords
- **ai**: [[AGENTS]]
- **animals**: [[Start – Animals]]
- **animals-json**: [[Biome data files]]
- **animation**: [[Clip review lessons]], [[Clip templates and bones]], [[Motion limits and Deep Blue]], [[Paw slip]], [[Start – Animation]]
- **atlas**: [[Atlas pages]]
- **baseline**: [[Motion limits and Deep Blue]]
- **biomes**: [[Start – Animals]]
- **blend**: [[Start – Exports]]
- **blender**: [[Start – Skills and Tools]], [[Start – Voxel Model]]
- **bones**: [[Clip templates and bones]]
- **brainstorming**: [[Start – Character and Story]]
- **budgets**: [[Model conventions]]
- **character**: [[Biome data files]], [[Start – Character and Story]]
- **chatgpt**: [[Start – References and Sheets]]
- **clipcheck**: [[Clip templates and bones]], [[Paw slip]]
- **clips**: [[Start – Animation]]
- **codex**: [[Codex CLI]], [[Start – Skills and Tools]]
- **conventions**: [[Model conventions]]
- **crystal**: [[Start – Mutations]]
- **data**: [[Biome data files]]
- **debugging**: [[Symptoms]]
- **decisions**: [[Decisions]]
- **deep-blue**: [[Motion limits and Deep Blue]]
- **effects**: [[Effect kinds]], [[Start – VFX]]
- **errors**: [[Symptoms]]
- **exports**: [[Start – Exports]]
- **fbx**: [[Start – Exports]]
- **finish**: [[Start – Animation]]
- **fixes**: [[Symptoms]]
- **fx**: [[Effect kinds]]
- **glb**: [[Start – Exports]]
- **golden**: [[Start – Mutations]]
- **grading**: [[Start – Grading]], [[VFX grading]]
- **hangs**: [[Codex CLI]]
- **hub**: [[000 Start Here]], [[Start – Animals]], [[Start – Animation]], [[Start – Character and Story]], [[Start – Exports]], [[Start – Grading]], [[Start – Mutations]], [[Start – References and Sheets]], [[Start – Roblox]], [[Start – Skills and Tools]], [[Start – VFX]], [[Start – Voxel Model]]
- **icons**: [[Start – Mutations]]
- **images**: [[Codex CLI]]
- **install**: [[Start – Roblox]]
- **jerk**: [[Motion limits and Deep Blue]]
- **keyframesequence**: [[Start – Animation]]
- **kinds**: [[Effect kinds]]
- **kit**: [[Kit v1.1 in a place]]
- **lessons**: [[Clip review lessons]], [[Lessons]]
- **lights**: [[Effect kinds]]
- **limits**: [[Motion limits and Deep Blue]]
- **markers**: [[Clip templates and bones]]
- **mcp**: [[Start – Skills and Tools]]
- **median**: [[Start – Grading]]
- **model**: [[Model conventions]], [[Start – Voxel Model]]
- **motion**: [[Motion limits and Deep Blue]]
- **mutations**: [[Start – Mutations]]
- **nominal**: [[Paw slip]]
- **notes**: [[Start – Animals]]
- **obj**: [[Start – Exports]]
- **open-cloud**: [[Start – Roblox]]
- **pack-json**: [[Biome data files]]
- **pages**: [[Atlas pages]]
- **particles**: [[Effect kinds]], [[Start – VFX]]
- **paws**: [[Paw slip]]
- **pixelspercell**: [[Atlas pages]]
- **place**: [[Kit v1.1 in a place]]
- **poses**: [[Clip review lessons]]
- **pro-mode**: [[000 Start Here]]
- **questions**: [[Open Questions]]
- **rainbow**: [[Start – Mutations]]
- **raters**: [[Start – Grading]]
- **references**: [[Start – References and Sheets]]
- **restricted**: [[Start – Roblox]]
- **review**: [[Clip review lessons]], [[Start – Grading]], [[VFX grading]]
- **roblox**: [[Kit v1.1 in a place]], [[Start – Roblox]]
- **rojo**: [[Start – Roblox]], [[Start – Skills and Tools]]
- **rubrics**: [[Start – Grading]]
- **rules**: [[AGENTS]]
- **run**: [[Paw slip]]
- **runtime**: [[Kit v1.1 in a place]]
- **score**: [[VFX grading]]
- **setup**: [[000 Start Here]], [[Codex CLI]], [[Start – Skills and Tools]]
- **sheets**: [[Codex CLI]], [[Start – References and Sheets]]
- **skeleton**: [[Clip templates and bones]]
- **skills**: [[Start – Skills and Tools]]
- **sliding**: [[Paw slip]]
- **slip**: [[Paw slip]]
- **snapshots**: [[VFX grading]]
- **spec**: [[Model conventions]], [[Start – Voxel Model]]
- **spectral**: [[Start – Mutations]]
- **start**: [[000 Start Here]]
- **stdin**: [[Codex CLI]]
- **story**: [[Start – Character and Story]]
- **studio**: [[Start – Roblox]]
- **superpowers**: [[Start – Skills and Tools]]
- **symptoms**: [[Symptoms]]
- **template**: [[Start – References and Sheets]]
- **templates**: [[Clip templates and bones]]
- **texture**: [[Atlas pages]]
- **textures**: [[Start – Exports]]
- **timing**: [[Clip review lessons]], [[Motion limits and Deep Blue]], [[Start – Grading]]
- **upload**: [[Start – Roblox]]
- **vfx**: [[Effect kinds]], [[Start – VFX]], [[VFX grading]]
- **voxel**: [[Atlas pages]], [[Model conventions]], [[Start – Voxel Model]]
- **voxelanimalkit**: [[Kit v1.1 in a place]]
- **walk**: [[Paw slip]]
