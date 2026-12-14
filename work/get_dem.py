import requests,zipfile,pathlib
url='https://opdadm.moi.gov.tw/api/v1/no-auth/resource/api/dataset/B6219841-E247-4743-958D-77FB61067092/resource/D788C60B-33CB-4A84-A438-EC6E8B7060F1/download'
u=next(l.split(',')[-1] for l in requests.get(url).content.decode('utf8').splitlines() if '桃園' in l)
print(u);r=requests.get(u,timeout=60);print(r.status_code,len(r.content),r.content[:40]);pathlib.Path('work/taoyuan.zip').write_bytes(r.content)
z=zipfile.ZipFile('work/taoyuan.zip');print(z.namelist()[:4])
