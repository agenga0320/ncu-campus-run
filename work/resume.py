from pathlib import Path
p=Path('work/viewer-template.html')
s=p.read_text(encoding='utf8').replace('toneMappingExposure=1.05','toneMappingExposure=.59').replace('1000,1300,1400','625,895,935').replace('controls.target.copy(center);controls.update()}home()', 'controls.target.copy(center);camera.position.sub(center).multiplyScalar(Math.max(1,1.31/camera.aspect)).add(center);controls.update()}home()').replace('center.x,1900','center.x,Math.max(1400,1950/camera.aspect)').replace('maxDistance=3200','maxDistance=6500').replace('o.userData.height_m+','Number(o.userData.height_m.toFixed(1))+')
p.write_text(s,encoding='utf8')
exec(Path('work/package_viewer.py').read_text(encoding='utf-8-sig'))
p=Path('work/check_viewer.py')
s=p.read_text(encoding='utf-8-sig').replace('page.select_option(\'#buildings\',index=1)',"""assert page.locator('#buildings option').count()==112
 page.select_option('#buildings',label='總圖書館')
 assert page.locator('#name').inner_text()=='總圖書館'""").replace("print('errors',json.dumps(errors))","assert not errors, errors\n print('viewer OK')")
exec(s)
