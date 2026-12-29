# A FiveM event a cheater cannot abuse

A small resource: a medic treats a nearby patient. The client only says *who*. The server checks the value, the pause, the job and the distance.

- `fxmanifest.lua`, `server.lua`: the resource. Give it your framework's duty check: until then it refuses everyone.
- `world.luau`, `checks.luau`: the test. Do not copy them to a server.

Run the test from this folder with [Luau](https://github.com/luau-lang/luau/releases):

```bash
cat world.luau server.lua checks.luau > /tmp/treat.luau && luau /tmp/treat.luau
```

**Tested:** the rules, with stand-ins for the FiveM functions. **Not tested:** on a FiveM server.
