import socket, sys, json, os
p = int(sys.argv[1]); f = sys.argv[2]
s = socket.create_connection(('127.0.0.1', p))
s.sendall((json.dumps({'file': f if f == 'quit' else os.path.abspath(f), 'args': sys.argv[3:]}) + '\n').encode())
while True:
    d = s.recv(65536)
    if not d: break
    sys.stdout.write(d.decode('utf8', 'replace')); sys.stdout.flush()
