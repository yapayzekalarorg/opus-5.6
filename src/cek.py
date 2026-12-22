"""Güvenli çekim denetçisi. Tek başsız Chrome, düşük öncelik, kart kilidi, bellek ve sıcaklık denetimi.
 python src/cek.py --dene ID:kare,kare --ornek 8 --olcek 1     -> cache/deneme/ID_kare.png
 python src/cek.py --render [--bas 0 --son 900] [--parca 60]   -> cache/kare/NNNN.png, sağlam kareler atlanır
 python src/cek.py --durum"""
import argparse,ctypes,http.server,json,os,shutil,struct,subprocess,sys,threading,time,zlib
SRC=os.path.dirname(os.path.abspath(__file__)); KOK=os.path.normpath(os.path.join(SRC,'..')); CACHE=os.path.join(KOK,'cache'); KARE=os.path.join(CACHE,'kare'); DEN=os.path.join(CACHE,'deneme'); KILIT=os.path.normpath(os.path.join(KOK,'..','kart-kilidi')); GUNLUK=os.path.join(CACHE,'gunluk.txt')
BEN='filiz-evrenler'
class MS(ctypes.Structure): _fields_=[('n',ctypes.c_ulong),('load',ctypes.c_ulong)]+[(k,ctypes.c_ulonglong) for k in ('top','bos','ct','cb','v','vb','e')]
def ram(): m=MS(); m.n=ctypes.sizeof(MS); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return m.bos/2**30
def gpu():
    try: a=subprocess.run(['nvidia-smi','--query-gpu=memory.used,temperature.gpu','--format=csv,noheader,nounits'],capture_output=True,text=True,timeout=20,creationflags=0x08000000).stdout.split(','); return float(a[0]),float(a[1])
    except Exception: return 0.,0.
def yaz(*a):
    s=time.strftime('%H:%M:%S ')+' '.join(map(str,a)); print(s,flush=True); os.makedirs(CACHE,exist_ok=True); open(GUNLUK,'a',encoding='utf-8').write(s+'\n')
def saglam(p):
    try:
        d=open(p,'rb').read(); i=8; son=b''
        if d[:8]!=b'\x89PNG\r\n\x1a\n': return False
        while i+12<=len(d):
            n,t=struct.unpack('>I4s',d[i:i+8]); c=d[i+8+n:i+12+n]
            if len(c)<4 or zlib.crc32(d[i+4:i+8+n])!=struct.unpack('>I',c)[0]: return False
            i+=12+n; son=t
            if t==b'IEND': break
        return son==b'IEND'
    except Exception: return False
def canli(pid):
    h=ctypes.windll.kernel32.OpenProcess(0x1000,False,pid)
    if not h: return False
    k=ctypes.c_ulong(); ctypes.windll.kernel32.GetExitCodeProcess(h,ctypes.byref(k)); ctypes.windll.kernel32.CloseHandle(h); return k.value==259
def kilitle(bekle=3600):
    t0=time.time(); soyle=0
    while True:
        try:
            os.mkdir(KILIT); json.dump(dict(sahip=BEN,pid=os.getpid(),zaman=time.strftime('%d.%m.%Y %H:%M:%S')),open(os.path.join(KILIT,BEN+'.json'),'w')); return
        except FileExistsError:
            try:
                f=os.path.join(KILIT,BEN+'.json')
                if os.path.exists(f) and not canli(json.load(open(f))['pid']): os.remove(f); os.rmdir(KILIT); yaz('kendi eski kilidim temizlendi'); continue
            except Exception: pass
            if time.time()-soyle>60: soyle=time.time(); yaz('kart-kilidi dolu, bekleniyor:',os.listdir(KILIT) if os.path.isdir(KILIT) else '')
            if time.time()-t0>bekle: raise SystemExit('kilit alinamadi')
            time.sleep(5)
def birak():
    f=os.path.join(KILIT,BEN+'.json')
    if os.path.exists(f): os.remove(f); 
    try: os.rmdir(KILIT)
    except OSError: pass
def al(bekle=3600):
    """Koşullar uygunken kilidi alır; bellek dolu diye kilidi boşuna tutmaz."""
    while True:
        uygun(bekle); kilitle(bekle); v,t=gpu()
        if ram()>=1.15 and t<=70 and v<2300: return
        birak(); time.sleep(5)
def uygun(bekle=1800,az=1.2):
    t0=time.time(); s=0
    while True:
        r=ram(); v,t=gpu()
        if r>=az and t<=68 and v<2200: return r
        if time.time()-s>60: s=time.time(); yaz(f'bekleniyor: bos RAM {r:.2f} GB, kart {v:.0f} MB, {t:.0f} C')
        if time.time()-t0>bekle: raise SystemExit('bellek uygun olmadi')
        time.sleep(5)
def kis(t):
    e=[l for l in t.split('\n') if 'ERROR' in l or l.startswith('>')]; return (' | '.join(e) if e else t)[:700]
class Sunucu:
    def __init__(s):
        ham={}; s.ham=ham
        class H(http.server.SimpleHTTPRequestHandler):
            def __init__(q,*a,**k): super().__init__(*a,directory=KOK,**k)
            def log_message(q,*a): pass
            def end_headers(q): q.send_header('Cache-Control','no-store'); super().end_headers()
            def do_POST(q):
                n=int(q.headers['Content-Length']); d=q.rfile.read(n); p=s.yol(q.path.strip('/')); os.makedirs(os.path.dirname(p),exist_ok=True)
                open(p+'.tmp','wb').write(d); os.replace(p+'.tmp',p); q.send_response(200); q.end_headers()
        s.yol=lambda ad:os.path.join(CACHE,*ad.split('/')); s.h=http.server.ThreadingHTTPServer(('127.0.0.1',0),H); s.port=s.h.server_address[1]; threading.Thread(target=s.h.serve_forever,daemon=True).start()
def oncelik(p):
    try: subprocess.run(['powershell','-NoProfile','-Command',f"Get-CimInstance Win32_Process -Filter \"Name='chrome.exe'\" | Where-Object {{$_.CommandLine -like '*{p}*'}} | ForEach-Object {{ (Get-Process -Id $_.ProcessId).PriorityClass='BelowNormal' }}"],creationflags=0x08000000,timeout=40,capture_output=True)
    except Exception: pass
def oturum(is_,W,H,sayfa='src/sahne.html',ek=''):
    """is_(page) : açık sayfayla iş yapar. Tarayıcı kapanınca döner."""
    from playwright.sync_api import sync_playwright
    prof=os.path.join(CACHE,'profil'); S=Sunucu()
    with sync_playwright() as p:
        b=p.chromium.launch_persistent_context(prof,channel='chrome',headless=True,viewport=dict(width=640,height=360),args=['--force_high_performance_gpu','--ignore-gpu-blocklist','--enable-gpu','--no-first-run','--disable-extensions','--disable-background-networking','--disable-component-update','--disable-sync','--js-flags=--max-old-space-size=900','--renderer-process-limit=1'])
        try:
            g=b.pages[0] if b.pages else b.new_page(); hata=[]
            g.on('console',lambda m:(m.type in('error','warning') and 'GPU stall' not in m.text) and hata.append(kis(m.text))); g.on('pageerror',lambda e:hata.append('SAYFA: '+str(e)[:1500])); g.set_default_timeout(240000)
            g.goto(f'http://127.0.0.1:{S.port}/{sayfa}?w={W}&h={H}{ek}'); 
            try: g.wait_for_function('window.HAZIR||window.HATA',timeout=180000)
            except Exception as e: yaz('acilmadi',e,hata[:6]); raise
            oncelik('filiz-evrenler')
            if g.evaluate('window.HATA||""'): yaz('HATA',g.evaluate('window.HATA'),hata[:4]); raise SystemExit(3)
            return is_(g,hata)
        finally:
            b.close(); S.h.shutdown()
if __name__=='__main__':
    ap=argparse.ArgumentParser(); A=ap.add_argument
    A('--dene'); A('--ornek',type=int); A('--olcek',type=float,default=1); A('--render',action='store_true'); A('--bas',type=int,default=0); A('--son',type=int); A('--parca',type=int,default=60); A('--durum',action='store_true'); A('--sayfa',default='src/sahne.html'); A('--js'); A('--ek',default=''); A('--hedef',default='kare'); A('--adim',type=int,default=1); a=ap.parse_args()
    W,H=int(1920*a.olcek),int(1080*a.olcek)
    if a.dene:
        ad,L=a.dene.split(':'); L=[float(x) for q in L.split(',') for x in ([q] if '-' not in q[1:] else range(int(q.split('-')[0]),int(q.split('-')[1].split('/')[0])+1,int((q.split('/')+['1'])[1])))]
        al()
        try:
            def is_(g,hata):
                yaz('kart',g.evaluate('window.KART'),f'bos RAM {ram():.2f}')
                if a.js: print(g.evaluate(a.js))
                for k in L:
                    t=time.time(); g.evaluate('([k,n,ad])=>cek(k,n,ad)',[k,a.ornek or 8,f'deneme/{ad}_{int(k):04d}.png' if k==int(k) else f'deneme/{ad}_{k}.png']); print(k,f'{time.time()-t:.2f}s',end=' ',flush=True)
                print(); yaz('bellek',gpu(),f'bos RAM {ram():.2f}')
                for h in list(dict.fromkeys(hata))[:8]: print('!',h)
            oturum(is_,W,H,a.sayfa,a.ek)
        finally: birak()
        sys.exit()
    z=json.load(open(os.path.join(SRC,'zaman.json'),encoding='utf-8')); son=a.son or z['kare']; hd=os.path.join(CACHE,a.hedef); os.makedirs(hd,exist_ok=True); P=lambda k:os.path.join(hd,f'{k:04d}.png'); eks=lambda:[k for k in range(a.bas,son,a.adim) if not saglam(P(k))]
    if a.durum: e=eks(); print('eksik',len(e),e[:20]); sys.exit()
    bos=0; e=eks(); yaz('RENDER basladi, eksik',len(e))
    while e:
        al(); alk=[]; T=time.time(); tep=[0,0,99]
        try:
            def is_(g,hata):
                for k in e[:a.parca]:
                    if len(alk)%6==5:
                        v,t=gpu(); r=ram(); tep[0]=max(tep[0],v); tep[1]=max(tep[1],t); tep[2]=min(tep[2],r)
                        if t>=79:
                            yaz(f'{t:.0f} C: serinleniyor'); 
                            while gpu()[1]>66: time.sleep(4)
                        if r<.55 or v>4500: yaz(f'parca erken bitti: RAM {r:.2f} VRAM {v:.0f}'); return
                    g.evaluate('([k,n,ad])=>cek(k,n,ad)',[k,a.ornek or z.get('ornek',48),f'{a.hedef}/{k:04d}.png']); alk.append(k)
                    if hata: yaz('! ',hata[0]); hata.clear()
            oturum(is_,W,H,a.sayfa,a.ek)
        except SystemExit: raise
        except Exception as x: yaz('hata:',str(x)[:300])
        finally: birak()
        e2=eks(); yaz(f'parca {alk[0] if alk else "-"}..{alk[-1] if alk else "-"} {len(alk)} kare {time.time()-T:.0f}s | VRAM {tep[0]:.0f} MB, {tep[1]:.0f} C, en az RAM {tep[2]:.2f} | kalan {len(e2)}')
        bos=bos+1 if len(e2)==len(e) else 0
        if bos>=3: yaz('DURDU: uc parca bos'); sys.exit(2)
        e=e2
        if e: time.sleep(32)
    yaz('HEPSI_TAMAM')
