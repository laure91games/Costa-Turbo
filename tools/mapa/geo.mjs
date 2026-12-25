import fs from 'fs';import {feature,merge} from 'topojson-client';
const es=JSON.parse(fs.readFileSync('node_modules/es-atlas/es/municipalities.json'));console.log(Object.keys(es.objects),es.bbox,es.transform);
const ab=feature(es,es.objects.autonomous_regions);console.log(ab.features.map(f=>f.id+' '+JSON.stringify(f.properties).slice(0,60)).join('\n'));
const w=JSON.parse(fs.readFileSync('node_modules/world-atlas/countries-10m.json')),ct=feature(w,w.objects.countries).features.filter(f=>['Portugal','France','Morocco','Algeria','Andorra','Tunisia','Italy','Gibraltar'].includes(f.properties.name));
fs.writeFileSync('g.json',JSON.stringify({ccaa:ab,otros:{type:'FeatureCollection',features:ct}}));
