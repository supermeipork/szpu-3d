#!/bin/bash
set -euo pipefail
id="$1"
npx gltf-transform webp build/"$id".glb build/"$id"-textures.glb --quality 89
if [[ "$id" == east ]]; then
    node tools/precise_ground.mjs
    cp build/east-precise.glb public/models/east.glb
    exit 0
fi
npx gltf-transform meshopt build/"$id"-textures.glb build/"$id"-packed.glb --quantize-position 16 --quantize-color 8 --level high
cp build/"$id"-packed.glb public/models/"$id".glb
