import os, sys, subprocess, tempfile, zipfile, io, random, zlib, resource, struct
exe = sys.argv[1]; rnd = random.Random(7)
W = tempfile.mkdtemp(prefix="tz_h_"); home = W + "/home"; os.makedirs(home); lib = W + "/lib"; os.makedirs(lib)
c = {}
c["empty.pdf"] = b""
c["magic.pdf"] = b"%PDF-1.7\n"
c["trunc.pdf"] = b"%PDF-1.4\n1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n3 0 obj\n<< /Type /Page /Parent 2 0 R /Contents 4 0 R >>\nendobj\n4 0 obj\n<< /Length 99999 >>\nstream\nBT /F1 12 Tf (Hello) Tj ET"
c["loop_pages.pdf"] = b"%PDF-1.4\n1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n2 0 obj\n<< /Type /Pages /Kids [2 0 R] /Count 1 >>\nendobj\ntrailer\n<< /Root 1 0 R >>\n%%EOF\n"
c["count_lie.pdf"] = b"%PDF-1.4\n1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n2 0 obj\n<< /Type /Pages /Kids [] /Count 2000000000 >>\nendobj\ntrailer\n<< /Root 1 0 R >>\n%%EOF\n"
bomb = zlib.compress(b"A" * 400_000_000, 9)
c["flate_bomb.pdf"] = b"%PDF-1.4\n1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n3 0 obj\n<< /Type /Page /Parent 2 0 R /Contents 4 0 R >>\nendobj\n4 0 obj\n<< /Filter /FlateDecode /Length " + str(len(bomb)).encode() + b" >>\nstream\n" + bomb + b"\nendstream\nendobj\ntrailer\n<< /Root 1 0 R >>\n%%EOF\n"
c["encrypt_junk.pdf"] = b"%PDF-1.4\n1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\ntrailer\n<< /Root 1 0 R /Encrypt << /Filter /Standard /V 99 /R 99 /O (x) /U (x) /P 0 >> >>\n%%EOF\n"
c["random.pdf"] = b"%PDF-1.5\n" + bytes(rnd.getrandbits(8) for _ in range(20000))
def z(files):
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w", zipfile.ZIP_DEFLATED) as f:
        for n, d in files.items(): f.writestr(n, d)
    return b.getvalue()
c["bomb.docx"] = z({"[Content_Types].xml": "<Types/>", "word/document.xml": b"<w:document><w:body><w:p><w:r><w:t>" + b"A" * 300_000_000 + b"</w:t></w:r></w:p></w:body></w:document>"})
c["traversal.docx"] = z({"../../evil.txt": "x", "word/document.xml": "<w:document/>"})
c["xxe.docx"] = z({"word/document.xml": '<?xml version="1.0"?><!DOCTYPE d [<!ENTITY x SYSTEM "file:///etc/passwd">]><w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body><w:p><w:r><w:t>&x;</w:t></w:r></w:p></w:body></w:document>'})
c["billion_laughs.docx"] = z({"word/document.xml": '<?xml version="1.0"?><!DOCTYPE l [<!ENTITY a "aaaaaaaaaa"><!ENTITY b "&a;&a;&a;&a;&a;&a;&a;&a;&a;&a;"><!ENTITY c "&b;&b;&b;&b;&b;&b;&b;&b;&b;&b;"><!ENTITY d "&c;&c;&c;&c;&c;&c;&c;&c;&c;&c;"><!ENTITY e "&d;&d;&d;&d;&d;&d;&d;&d;&d;&d;"><!ENTITY f "&e;&e;&e;&e;&e;&e;&e;&e;&e;&e;"><!ENTITY g "&f;&f;&f;&f;&f;&f;&f;&f;&f;&f;"><!ENTITY h "&g;&g;&g;&g;&g;&g;&g;&g;&g;&g;">]><w:document><w:body><w:p><w:r><w:t>&h;</w:t></w:r></w:p></w:body></w:document>'})
c["notzip.docx"] = b"PK\x03\x04" + bytes(100)
c["bomb.epub"] = z({"mimetype": "application/epub+zip", "META-INF/container.xml": '<container><rootfiles><rootfile full-path="c.opf"/></rootfiles></container>', "c.opf": "<package/>", "a.xhtml": b"<html><body>" + b"B" * 300_000_000 + b"</body></html>"})
c["traversal.epub"] = z({"mimetype": "application/epub+zip", "../../../../tmp/tz_evil": "x", "/abs/evil": "x"})
c["deep.html"] = b"<div>" * 500000 + b"x"
c["huge_line.txt"] = b"word " * 20_000_000
c["nul.txt"] = bytes(5_000_000)
c["badutf8.md"] = bytes(rnd.getrandbits(8) for _ in range(300000))
c["rtl_bidi.txt"] = ("\u202e\u2066" * 100000 + "text").encode()
c["tex_include.tex"] = b"\\input{/etc/passwd}\\include{../../../etc/shadow}\\verbatiminput{/etc/hostname}\n" + b"\\begin{x}" * 100000
for n, d in c.items(): open(f"{lib}/{n}", "wb").write(d)
open(f"{lib}/ok.txt", "w").write("The mitochondrion is the powerhouse of the cell. " * 20)
def lim(): resource.setrlimit(resource.RLIMIT_AS, (6 << 30, 6 << 30)); resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
env = dict(os.environ, HOME=home, XDG_DATA_HOME=home + "/d", XDG_CONFIG_HOME=home + "/c", XDG_CACHE_HOME=home + "/k")
subprocess.run([exe,"add",lib],capture_output=True,env=env,cwd=W,timeout=300,preexec_fn=lim)
bad = []
for n in ["ALL"]:
    cmd = [exe, "add", lib] if False else [exe, "index"]
    import time; t = time.time()
    try:
        r = subprocess.run(cmd, capture_output=True, timeout=120, preexec_fn=lim, env=env, cwd=W)
        err = (r.stderr + r.stdout).decode("utf8", "replace")
        st = "ok" if r.returncode == 0 else f"exit {r.returncode}"
        if r.returncode < 0 or "panicked" in err or r.returncode not in (0, 1, 2): bad.append((n, st, err[-250:]))
    except subprocess.TimeoutExpired: st = "TIMEOUT"; bad.append((n, "TIMEOUT>120s", ""))
    print(f"{n:22s} {st:10s} {time.time()-t:5.1f}s", flush=True)
leaks = [p for p in ("/tmp/tz_evil", "/tmp/evil.txt") if os.path.exists(p)] + [os.path.join(dp, f) for dp, _, fs in os.walk(W) for f in fs if f in ("evil.txt", "evil", "passwd")]
r = subprocess.run([exe, "search", "mitochondrion"], capture_output=True, env=env, cwd=W, timeout=60); print("search after hostile batch:", r.returncode, r.stdout.decode()[:80].replace("\n", " "))
# did XXE/tex include leak /etc/passwd into the index?
r2 = subprocess.run([exe, "dossier", "root"], capture_output=True, env=env, cwd=W, timeout=60); leak = b"root:x" in r2.stdout
print("XXE/include leak of /etc/passwd into index:", leak, "| stray files:", leaks)
print("PROBLEMS:", bad); sys.exit(1 if bad or leak or leaks else 0)
