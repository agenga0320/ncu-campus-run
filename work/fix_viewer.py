from pathlib import Path
p=Path('work/viewer-template.html');s=p.read_text(encoding='utf-8-sig');s=s.replace("if(o.isMesh){if(o.userData.category==='building')buildings.push(o);if(o.name.startsWith('GEO-tree'))trees.push(o);}","if(o.userData.category==='building')buildings.push(o);if(o.isMesh&&o.name.startsWith('GEO-tree'))trees.push(o);")
s=s.replace("ray.intersectObjects(buildings,false);if(hits.length)choose(hits[0].object,false)","ray.intersectObjects(buildings,true);if(hits.length){let o=hits[0].object;while(o&&!o.userData.category)o=o.parent;if(o)choose(o,false)}")
p.write_text(s,encoding='utf8')
