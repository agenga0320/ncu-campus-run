import urllib.request,pathlib,concurrent.futures
urls={'three':'https://cdn.jsdelivr.net/npm/three@0.128.0/build/three.min.js','controls':'https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js','loader':'https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/loaders/GLTFLoader.js'}
def get(k,u):pathlib.Path('work/'+k+'.js').write_bytes(urllib.request.urlopen(u,timeout=30).read());return k
with concurrent.futures.ThreadPoolExecutor() as ex: print(list(ex.map(lambda kv:get(*kv),urls.items())))
