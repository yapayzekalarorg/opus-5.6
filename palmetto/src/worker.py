"""Kalici Blender iscisi: her denemede Blender'i yeniden acmamak icin.
blender -b --factory-startup -P src/worker.py -- PORT
Istemci: python src/run.py PORT betik.py [argumanlar]"""
import socket, sys, json, io, os, traceback, contextlib, gc
port = int(sys.argv[sys.argv.index('--') + 1])
SRC = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SRC)
srv = socket.socket(); srv.bind(('127.0.0.1', port)); srv.listen(1)
print('WORKER READY', port, flush=True)
OWN = {os.path.splitext(f)[0] for f in os.listdir(SRC)}
while True:
    c, _ = srv.accept()
    data = b''
    while not data.endswith(b'\n'):
        k = c.recv(65536)
        if not k: break
        data += k
    try: job = json.loads(data)
    except Exception: c.close(); continue
    if job['file'] == 'quit': c.sendall(b'bye\n'); c.close(); break
    class W(io.TextIOBase):
        def write(self, s):
            try: c.sendall(s.encode('utf8'))
            except Exception: pass
            return len(s)
    for m in list(sys.modules):
        if m in {os.path.splitext(f)[0] for f in os.listdir(SRC)}: del sys.modules[m]
    sys.argv = [job['file']] + job['args']
    with contextlib.redirect_stdout(W()), contextlib.redirect_stderr(W()):
        try: exec(compile(open(job['file'], encoding='utf8').read(), job['file'], 'exec'), {'__name__': '__main__', '__file__': job['file']})
        except SystemExit: pass
        except BaseException: traceback.print_exc()
    gc.collect(); c.close()
