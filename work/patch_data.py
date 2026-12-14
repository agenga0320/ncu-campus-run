from pathlib import Path
p=Path('work/prepare_data.py');s=p.read_text(encoding='utf8').replace("if tags.get('building'):","if any(tags.get(k) for k in ['building','natural','leisure']):")
s=s.replace("ways[int(m.attrib['ref'])]['tags'].update(tags)","ways[int(m.attrib['ref'])]['tags'].update(tags); ways[int(m.attrib['ref'])]['holes']=[xy(ways[int(h.attrib['ref'])]['geometry']) for h in r.findall('member') if h.attrib['role']=='inner' and int(h.attrib['ref']) in ways]")
s=s.replace("'points':pts,'height':h", "'points':pts,'holes':e.get('holes',[]),'height':h")
s=s.replace("'points':pts,'tags':t", "'points':pts,'holes':e.get('holes',[]),'tags':t")
p.write_text(s,encoding='utf8')
