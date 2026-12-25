#!/bin/sh
# Rehace src/u/wgsl.js. Hay que pasarlo cada vez que se toque un sombreador de la versión WebGL o de esta carpeta.
# La primera vez: npm i @webgpu/glslang naga-wasm (aquí mismo)
#  1. saca.py    abre el juego en cada fase y guarda en sombra.json los sombreadores que usa la versión WebGL
#  2. auto.mjs   los pasa a WGSL con la luz y la salida del motor nuevo
#  3. std.mjs    materiales de objetos, moto, personas y pelo · mar.mjs  agua, cielo, gotas y revelado
#  4. junta.mjs  lo une todo
cd "$(dirname "$0")" && python3 saca.py && node auto.mjs && node std.mjs && node mar.mjs && node junta.mjs
