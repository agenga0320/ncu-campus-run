from pathlib import Path
for p in Path('work').glob('*.py'):
 s=p.read_text(encoding='utf-8-sig')
 old='C:/Users/陳鉅仁/Documents/NCU-Campus'
 if old in s:p.write_text(s.replace(old,'C:/Users/陳鉅仁/Documents/NCU-Campus'),encoding='utf8')
s=Path('work/walk.html').read_text(encoding='utf-8-sig')
Path('outputs/NCU-Walk.html').write_text(s.replace('__THREE__',Path('work/three.js').read_text(encoding='utf8')).replace('__DATA__',Path('work/walk114.json').read_text(encoding='utf8')),encoding='utf8')
