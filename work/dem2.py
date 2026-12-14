import requests,concurrent.futures,re
def fetch(i):
 try:
  d=requests.get('https://data.gov.tw/api/v2/rest/dataset/'+str(i),timeout=12).text.replace('\\/','/')
  u=re.findall(r'https[^"]+/download',d)[0];s=requests.get(u,timeout=15).content.decode('utf8','replace')
  print(i,s[:80])
  for l in s.splitlines():
   if '桃園' in l:
    url=l.split(',')[-1].strip('"').replace(':443/','/')
    r=requests.get(url,timeout=40);print(i,url,r.status_code,len(r.content))
    if r.content[:2]==b'PK':open('work/dem'+str(i)+'.zip','wb').write(r.content)
 except Exception as e:print(str(e)[:140])
with concurrent.futures.ThreadPoolExecutor(3) as ex:list(ex.map(fetch,[178729,176927,35430]))
