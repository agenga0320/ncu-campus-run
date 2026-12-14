from pathlib import Path
for p in map(Path,['work/walk.html','outputs/NCU-Walk.html']):
 data=p.read_bytes()
 assert data.count(b'turn(e.clientX-drag[0],')==1
 p.write_bytes(data.replace(b'turn(e.clientX-drag[0],',b'turn(drag[0]-e.clientX,'))
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='msedge',headless=True,args=['--enable-unsafe-swiftshader'])
 page=b.new_page()
 page.goto(p.resolve().as_uri())
 page.wait_for_selector('#world')
 for start,end in [(650,550),(550,650)]:
  page.mouse.move(start,350)
  before=page.evaluate('yaw')
  page.mouse.down()
  page.mouse.move(end,350,steps=3)
  page.mouse.up()
  delta=page.evaluate('yaw')-before
  print(start,end,delta)
  assert abs(delta-(start-end)*.0035)<.001
 b.close()
