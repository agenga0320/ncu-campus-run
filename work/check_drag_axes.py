from pathlib import Path
from playwright.sync_api import sync_playwright
for p in map(Path,['work/walk.html','outputs/NCU-Walk.html']):
 data=p.read_bytes()
 old=b'turn(drag[0]-e.clientX,e.clientY-drag[1])'
 assert data.count(old)==1
 p.write_bytes(data.replace(old,b'turn(drag[0]-e.clientX,drag[1]-e.clientY)'))
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='msedge',headless=True,args=['--enable-unsafe-swiftshader'])
 page=b.new_page()
 page.goto(p.resolve().as_uri())
 page.wait_for_selector('#world')
 for dx,dy in [(0,-100),(0,100),(-100,0),(100,0)]:
  page.mouse.move(600,350)
  yaw,pitch=page.evaluate('[yaw,pitch]')
  page.mouse.down()
  page.mouse.move(600+dx,350+dy,steps=3)
  page.mouse.up()
  y,t=page.evaluate('[yaw,pitch]')
  print(dx,dy,round(y-yaw,3),round(t-pitch,3))
  assert abs(y-yaw+dx*.0035)<.001 and abs(t-pitch-dy*.0035)<.001
 b.close()
