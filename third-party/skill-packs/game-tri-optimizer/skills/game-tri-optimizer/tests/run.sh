#!/bin/sh
# sh tests/run.sh : makes the samples and tries every mode on them, one after the other
cd "$(dirname "$0")/.."; B="${BLENDER:-blender}"; go() { "$B" -b -t 2 --factory-startup -P scripts/tri_cut.py -- "$@" views=3 2>&1 | grep -E "TRI_CUT|Error|line "; }
[ -f tests/out/in/rock.glb ] || "$B" -b -t 2 --factory-startup -P tests/make_samples.py -- tests/out/in > /dev/null 2>&1
go in=tests/out/in/voxel_huts.glb out=tests/out/huts
go in=tests/out/in/hard_crate.glb out=tests/out/crate hidden=1 tex=1024
go in=tests/out/in/rock.glb out=tests/out/rock mode=auto lods=0.5,0.2
go in=tests/out/in/skinned_arm.glb out=tests/out/arm mode=target ratio=0.5 fmt=fbx
go in=tests/out/in/sheet_and_paint.glb out=tests/out/sheet
