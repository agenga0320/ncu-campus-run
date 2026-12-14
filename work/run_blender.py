import socket,json,sys,pathlib
s=socket.create_connection(('127.0.0.1',9876),10);s.settimeout(180)
code=pathlib.Path(sys.argv[1]).read_text(encoding='utf-8-sig')
s.sendall(json.dumps({'type':'execute_code','params':{'code':code}}).encode())
b=b''
while True:
 chunk=s.recv(1048576)
 if not chunk:raise RuntimeError('connection closed')
 b+=chunk
 try:
  d=json.loads(b);print(json.dumps(d,ensure_ascii=True));break
 except json.JSONDecodeError:pass
s.close()
