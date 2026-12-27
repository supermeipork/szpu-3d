#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
mkdir -p build
node --input-type=module -e "import {chapters} from './src/film.js';import {cities,viewsFor} from './src/views.js';import catalog from './src/catalog.json' with {type:'json'}; console.log(chapters.map(c=>c.name).join('')+catalog.map(c=>c.name).join('')+Object.keys(cities).flatMap(k=>viewsFor(k).map(v=>v.title)).join('')+'自由行走西丽湖园区正门水木书院崇理实景投影正业路正德校名墙东湖题刻')" > build/labels.txt
.venv/bin/pyftsubset /usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc --font-number=2 --text-file=build/labels.txt --flavor=woff2 --output-file=public/titles.woff2
