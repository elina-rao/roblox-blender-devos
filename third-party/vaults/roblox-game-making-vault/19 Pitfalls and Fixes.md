---
tags: [roblox, fixes]
---
# Pitfalls and Fixes

Search this page for what you're seeing.

## Code
| What you see | Likely cause | Fix |
|---|---|---|
| Script won't compile, "too many local variables" | Over 200 locals in one function or script | Move code to modules, keep state in a table |
| Many scripts fail together at start | One shared module errored while loading, often a data store call | Put risky calls inside functions |
| Works in Studio, not live | Test tools, unpublished data, asset permissions | Test in a private published place |
| Error about `GetDebugId` | It only works in plugins and the command bar | Make your own ids with a counter |
| Table comes back without its methods | Sent through a remote or bindable, which strips metatables | Send plain data |
| Function calls itself forever | A find-and-replace also changed the inside of the function | Check every replaced place |
| Something acts twice | Two copies of a script, or a connection made twice | Search for the name, disconnect on cleanup |
| Player stuck crouching or blocking | The "stop" request was rate limited or lost | Never drop release messages. Time states out |
| NaN errors spreading | A zero-length vector was made into a direction, or a bad number came from a client | Check length first, reject NaN |

## Characters and combat
| What you see | Likely cause | Fix |
|---|---|---|
| My joint changes do nothing | The Animator overwrites them | Write `Transform` in `PreSimulation` |
| Pose flickers | Two scripts own the joint | One owner |
| Feet slide | Steps driven by time | Drive them by distance travelled |
| Swing hits after the damage | Damage timing changed, clip didn't | Keep both in one table |
| Clicks ignored on slow weapons only | Input memory shorter than the move | Hold presses longer |
| Swing plays but can't hit | Server refused and never said | Tell the client about refusals |
| Skill works on monsters, not players | It loops over an enemies list | One shared "valid targets" function |
| Parry sometimes shows as a miss | Window timer plays the miss without checking | Check the outcome first |
| NPC half in the floor | Placed by the head or wrong pivot | Place by the root height |
| Weapon stuck on the back | Server and client disagree on "drawn" | One attribute decides |

## Models and world
| What you see | Likely cause | Fix |
|---|---|---|
| Mesh invisible from one side | Faces inside out | Flip normals in Blender |
| Model sinks or jumps when placed | Pivot moved, often by setting `PrimaryPart` | Set the pivot again |
| Model faces backwards | Different forward axis | Turn it 180 degrees in Blender and apply |
| Stretched ball turns into a small sphere | Ball parts can't stretch | Use a block with a sphere mesh, or a MeshPart |
| Rays hit empty air near unions | Rough collision shape | Test against simple parts |
| Camera shoves inside a building | Invisible solid parts, or beams the camera ignores | Adjust the blockers, bring the camera closer indoors |
| Hand edits disappeared | A generator script ran again | Remove generators after use, keep backups |
| Things missing far away | Streaming | See [[17 Performance and Streaming]] |

## UI and effects
| What you see | Likely cause | Fix |
|---|---|---|
| Label over a head never shows | BillboardGui parented to a Model | Parent it to a part or set `Adornee` |
| Item preview is blank | ViewportFrame built while hidden | Build it when opened |
| Two HUDs on top of each other | An old UI script still runs | Delete it |
| First spell stutters | Everything created at once | Pool and preload |
| Warning circle stays on the floor | Attacker died mid-move | Clean up by owner |
| Effect appears at the world centre | Position set before parenting | Parent first, then set `WorldPosition` |
| Sound is silent | Wrong id or no permission | Check `IsLoaded` and the console |

## Vehicles
| What you see | Likely cause | Fix |
|---|---|---|
| Steering feels delayed | Server owns the physics | Give the driver network ownership |
| Spins out | Too much power for the grip | Lower torque or drive all wheels |
| Front wheels wobble | Steering parts too light | Make them heavier |

## Studio itself
| What you see | Likely cause | Fix |
|---|---|---|
| Runs at about 15 fps | The window is in the background | Bring it to the front |
| Work lost after a crash | The place was never saved to a file | Save As on day one |
| "Save" goes somewhere odd | You opened an auto-recovery file | Save As to your real file |
| Edits gone after stopping play | They were made while playing | Copy them before you stop |

Next: [[20 Working Together on One Place]]
