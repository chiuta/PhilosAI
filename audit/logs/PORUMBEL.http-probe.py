import socket, subprocess, sys, time, os, tempfile, threading, signal, resource
exe, port = sys.argv[1], int(sys.argv[2])
home = tempfile.mkdtemp(prefix="pb_home_"); inbox = os.path.join(home, "inbox"); os.makedirs(inbox)
env = dict(os.environ, HOME=home, XDG_CONFIG_HOME=home+"/c", XDG_DATA_HOME=home+"/d")
p = subprocess.Popen([exe, "--inbox", inbox, "--port", str(port), "--bind", "127.0.0.1", "--token", "s3cret", "--max-upload-mb", "5", "--open", "manual", "--no-notify"],
                     env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
time.sleep(1.5)
res = []
def req(raw, timeout=5, read=True):
    s = socket.create_connection(("127.0.0.1", port), timeout=timeout)
    try:
        if isinstance(raw, bytes): s.sendall(raw)
        data = b""
        if read:
            try:
                while True:
                    c = s.recv(65536)
                    if not c: break
                    data += c
                    if len(data) > 2_000_000: break
            except Exception: pass
        return data
    except Exception as e:
        return b"ERR " + repr(e).encode()
    finally: s.close()
def code(d):
    try: return int(d.split(b" ", 2)[1])
    except Exception: return None
def alive():
    return p.poll() is None and code(req(b"GET /nope HTTP/1.1\r\nHost: x\r\nConnection: close\r\n\r\n")) is not None
def check(name, raw, ok, **kw):
    d = req(raw, **kw); c = code(d); good = (c in ok) if c is not None else (None in ok)
    a = alive()
    res.append((name, c, good and a)); print(("PASS" if good and a else "FAIL"), name, c, "alive" if a else "DEAD", flush=True)
H = b"Host: x\r\nConnection: close\r\n"
jpeg = b"\xff\xd8\xff\xe0" + b"\x00"*64
check("no token PUT", b"PUT /dav/a.jpg HTTP/1.1\r\n"+H+b"Content-Length: 68\r\n\r\n"+jpeg, {401,403})
auth = b"Authorization: Basic " + __import__("base64").b64encode(b"u:s3cret") + b"\r\n"
check("token PUT ok", b"PUT /dav/a.jpg HTTP/1.1\r\n"+H+auth+b"Content-Length: 68\r\n\r\n"+jpeg, {201,204})
for n, path in [("traversal", "/dav/../../etc/cron.d/x.jpg"), ("enc traversal", "/dav/%2e%2e/%2e%2e/x.jpg"), ("abs", "/dav//etc/passwd.jpg"), ("nul", "/dav/a%00.jpg"), ("backslash", "/dav/..\\..\\x.jpg"), ("long name", "/dav/"+"A"*5000+".jpg"), ("dotfile", "/dav/.bashrc.jpg")]:
    check(n, b"PUT "+path.encode()+b" HTTP/1.1\r\n"+H+auth+b"Content-Length: 68\r\n\r\n"+jpeg, {201,204,400,403,404,414,431,415,409})
check("oversize CL (10MB>5MB)", b"PUT /dav/big.jpg HTTP/1.1\r\n"+H+auth+b"Content-Length: 10485760\r\n\r\n"+jpeg, {413,400,408,None}, timeout=3)
check("CL 2^63", b"PUT /dav/big.jpg HTTP/1.1\r\n"+H+auth+b"Content-Length: 9223372036854775807\r\n\r\n"+jpeg, {413,400,None}, timeout=3)
check("CL negative", b"PUT /dav/x.jpg HTTP/1.1\r\n"+H+auth+b"Content-Length: -1\r\n\r\n", {400,411,None})
check("dup CL smuggling", b"PUT /dav/x.jpg HTTP/1.1\r\n"+H+auth+b"Content-Length: 4\r\nContent-Length: 68\r\n\r\n"+jpeg, {400,201,204,415,None})
check("chunked huge", b"PUT /dav/c.jpg HTTP/1.1\r\n"+H+auth+b"Transfer-Encoding: chunked\r\n\r\nFFFFFFFFFFFF\r\nxxxx", {400,411,413,501,None,408}, timeout=3)
check("huge header", b"GET / HTTP/1.1\r\n"+H+b"X: "+b"A"*2_000_000+b"\r\n\r\n", {400,431,414,None}, timeout=5)
check("10k headers", b"GET / HTTP/1.1\r\n"+H+b"".join(b"X%d: v\r\n"%i for i in range(10000))+b"\r\n", {400,431,None,200,401})
check("binary garbage", os.urandom(4096), {400,None,501})
check("bad method", b"BREW /dav/a HTTP/1.1\r\n"+H+b"\r\n", {400,405,501,401,404})
check("truncated JPEG body (CL 1000, sends 68)", b"PUT /dav/t.jpg HTTP/1.1\r\n"+H+auth+b"Content-Length: 1000\r\n\r\n"+jpeg, {400,408,None}, timeout=8)
check("script as jpg", b"PUT /dav/s.jpg HTTP/1.1\r\n"+H+auth+b"Content-Length: 19\r\n\r\n#!/bin/sh\nrm -rf ~\n", {415})
check("XSS name", b"PUT /dav/%3Cscript%3Ealert(1)%3C%2Fscript%3E.jpg HTTP/1.1\r\n"+H+auth+b"Content-Length: 68\r\n\r\n"+jpeg, {201,204,400,403,404,415})
check("GET / (panel) no token", b"GET / HTTP/1.1\r\n"+H+b"\r\n", {200,401,403})
check("PROPFIND depth inf", b"PROPFIND /dav/ HTTP/1.1\r\n"+H+auth+b"Depth: infinity\r\nContent-Length: 0\r\n\r\n", {207,200,400,403,405,501,404})
# slowloris: 200 idle connections, then a normal request must still be served
socks = []
for i in range(200):
    try:
        s = socket.create_connection(("127.0.0.1", port), timeout=2); s.sendall(b"GET / HT"); socks.append(s)
    except Exception: break
t0=time.time(); ok = alive(); print(("PASS" if ok else "FAIL"), "slowloris %d idle conns, still served in %.1fs" % (len(socks), time.time()-t0), flush=True); res.append(("slowloris", 0, ok))
for s in socks: s.close()
# parallel flood
def flood():
    for _ in range(100): req(b"GET /x HTTP/1.1\r\n"+H+b"\r\n", timeout=2)
ts=[threading.Thread(target=flood) for _ in range(16)]; [t.start() for t in ts]; [t.join() for t in ts]
ok=alive(); print(("PASS" if ok else "FAIL"), "flood 1600 requests, alive", flush=True); res.append(("flood",0,ok))
files=[os.path.join(dp,f) for dp,_,fs in os.walk(home) for f in fs]
outside=[f for f in files if not f.startswith(inbox) and "/c/" not in f and "/d/" not in f and not f.endswith(".toml")]
print("files in inbox:", [os.path.relpath(f,inbox) for f in files if f.startswith(inbox)][:10]); print("stray files outside inbox/config:", outside)
rss=0
try: rss=int(open(f"/proc/{p.pid}/status").read().split("VmRSS:")[1].split()[0])
except Exception: pass
print("server rss kB:", rss)
p.send_signal(signal.SIGTERM)
try: p.wait(5)
except Exception: p.kill()
bad=[r for r in res if not r[2]]
print("RESULT:", "ALL PASS" if not bad and not outside else "FAILURES %s" % bad)
sys.exit(1 if bad or outside else 0)
