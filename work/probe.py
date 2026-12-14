import socket,json
s=socket.create_connection(('127.0.0.1',9876),10)
s.settimeout(20)
s.sendall(json.dumps({'type':'get_scene_info','params':{}}).encode())
b=b''
while True:
 b+=s.recv(65536)
 try:
  print(json.dumps(json.loads(b),ensure_ascii=False));break
 except json.JSONDecodeError: pass
s.close()
