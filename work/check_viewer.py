from playwright.sync_api import sync_playwright
from pathlib import Path
import json
with sync_playwright() as p:
 browser=p.chromium.launch(channel='msedge',headless=True,args=['--allow-file-access-from-files'])
 page=browser.new_page(viewport={'width':1440,'height':1000},device_scale_factor=1)
 errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto(Path('outputs/NCU-campus-viewer.html').resolve().as_uri())
 page.wait_for_function('window.ncuReady===true',timeout=60000)
 page.screenshot(path='work/viewer-check.png')
 print('buildings',page.locator('#buildings option').count()-1)
 page.select_option('#buildings',index=1)
 print('selected',page.locator('#name').inner_text())
 page.click('#top');page.click('#trees');page.click('#home')
 print('errors',json.dumps(errors))
 browser.close()
