import struct, os, sys, subprocess, random, tempfile, json, resource, signal
exe = sys.argv[1]; W = tempfile.mkdtemp(prefix="cc_h_"); rnd = random.Random(int(sys.argv[2]) if len(sys.argv) > 2 else 1)
def s(b): return struct.pack("<Q", len(b)) + b
def gguf(ver=3, nt=0, nkv=0, body=b""): return b"GGUF" + struct.pack("<IQQ", ver, nt, nkv) + body
M = 2**64 - 1
cases = {}
cases["gguf_empty.gguf"] = b""
cases["gguf_magic_only.gguf"] = b"GGUF"
cases["gguf_ntensors_max.gguf"] = gguf(nt=M)
cases["gguf_nkv_max.gguf"] = gguf(nkv=M)
cases["gguf_nkv_2e9.gguf"] = gguf(nkv=2_000_000_000)
cases["gguf_ver0.gguf"] = gguf(ver=0)
cases["gguf_ver_max.gguf"] = gguf(ver=0xFFFFFFFF)
cases["gguf_str_len_max.gguf"] = gguf(nkv=1, body=struct.pack("<Q", M) + b"x")
cases["gguf_str_len_4g.gguf"] = gguf(nkv=1, body=struct.pack("<Q", 4_000_000_000) + b"x")
cases["gguf_array_len_max.gguf"] = gguf(nkv=1, body=s(b"k") + struct.pack("<I", 9) + struct.pack("<IQ", 4, M))
cases["gguf_array_nested.gguf"] = gguf(nkv=1, body=s(b"k") + struct.pack("<I", 9) + (struct.pack("<IQ", 9, 1) * 50000))
cases["gguf_bad_type.gguf"] = gguf(nkv=1, body=s(b"k") + struct.pack("<I", 9999) + b"\0"*8)
def tensor(name, dims, ttype, off): return s(name) + struct.pack("<I", len(dims)) + b"".join(struct.pack("<Q", d) for d in dims) + struct.pack("<IQ", ttype, off)
kv_arch = s(b"general.architecture") + struct.pack("<I", 8) + s(b"llama")
cases["gguf_dims_overflow.gguf"] = gguf(nt=1, nkv=1, body=kv_arch + tensor(b"t", [M, M], 0, 0))
cases["gguf_dims_huge.gguf"] = gguf(nt=1, nkv=1, body=kv_arch + tensor(b"t", [2**40, 2**20], 0, 0)) + b"\0"*64
cases["gguf_ndims_huge.gguf"] = gguf(nt=1, nkv=1, body=kv_arch + s(b"t") + struct.pack("<I", 0xFFFFFFFF))
cases["gguf_offset_oob.gguf"] = gguf(nt=1, nkv=1, body=kv_arch + tensor(b"t", [8], 0, M)) + b"\0"*64
cases["gguf_type_bad_tensor.gguf"] = gguf(nt=1, nkv=1, body=kv_arch + tensor(b"t", [8], 0xFFFF, 0)) + b"\0"*64
cases["gguf_dup_tensor_names.gguf"] = gguf(nt=2, nkv=1, body=kv_arch + tensor(b"t", [8], 0, 0) + tensor(b"t", [8], 0, 0)) + b"\0"*64
def kvn(k, t, v): return s(k) + struct.pack("<I", t) + v
cases["gguf_ctx_zero_heads0.gguf"] = gguf(nkv=4, body=kv_arch + kvn(b"llama.context_length", 4, struct.pack("<I", 0)) + kvn(b"llama.attention.head_count", 4, struct.pack("<I", 0)) + kvn(b"llama.embedding_length", 4, struct.pack("<I", 0)))
cases["gguf_ctx_max.gguf"] = gguf(nkv=4, body=kv_arch + kvn(b"llama.context_length", 10, struct.pack("<Q", M)) + kvn(b"llama.block_count", 10, struct.pack("<Q", M)) + kvn(b"llama.embedding_length", 10, struct.pack("<Q", M)))
for n in (0, 1, 8, 7, 2**63, M):
    hdr = struct.pack("<Q", n)
    cases[f"st_hdrlen_{n}.safetensors"] = hdr + b"{}"
cases["st_json_deep.safetensors"] = struct.pack("<Q", 200000) + b"[" * 200000
cases["st_offsets_neg.safetensors"] = (lambda j: struct.pack("<Q", len(j)) + j)(json.dumps({"w": {"dtype": "F32", "shape": [2**62, 4], "data_offsets": [0, 8]}}).encode())
cases["st_offsets_oob.safetensors"] = (lambda j: struct.pack("<Q", len(j)) + j)(json.dumps({"w": {"dtype": "F32", "shape": [2], "data_offsets": [0, 2**63]}}).encode())
cases["st_bad_dtype.safetensors"] = (lambda j: struct.pack("<Q", len(j)) + j + b"\0" * 8)(json.dumps({"w": {"dtype": "ZZ", "shape": [2], "data_offsets": [0, 8]}}).encode())
cases["st_overlap.safetensors"] = (lambda j: struct.pack("<Q", len(j)) + j + b"\0" * 8)(json.dumps({"a": {"dtype": "F32", "shape": [2], "data_offsets": [0, 8]}, "b": {"dtype": "F32", "shape": [2], "data_offsets": [0, 8]}}).encode())
cases["random.gguf"] = b"GGUF" + bytes(rnd.getrandbits(8) for _ in range(8192))
cases["random.safetensors"] = bytes(rnd.getrandbits(8) for _ in range(8192))
valid = gguf(nt=1, nkv=1, body=kv_arch + tensor(b"t", [4], 0, 0)) ; valid += b"\0" * (32 - len(valid) % 32) + b"\0"*16
for i in range(60):
    b = bytearray(valid)
    for _ in range(rnd.randrange(1, 6)):
        b[rnd.randrange(len(b))] = rnd.getrandbits(8)
    cases[f"mut_{i:02d}.gguf"] = bytes(b)
    cases[f"trunc_{i:02d}.gguf"] = valid[:rnd.randrange(len(valid))]
d = os.path.join(W, "models"); os.makedirs(d)
for n, b in cases.items(): open(os.path.join(d, n), "wb").write(b)
def lim():
    resource.setrlimit(resource.RLIMIT_AS, (4 << 30, 4 << 30)); resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
bad = []; total = 0
cmds = [["inspect", "{f}"], ["plan", "{f}"], ["scan", "{d}"]]
for n in cases:
    f = os.path.join(d, n)
    for c in cmds:
        if c[0] == "scan" and n != next(iter(cases)): continue
        args = [x.format(f=f, d=d) for x in c]; total += 1
        try:
            r = subprocess.run([exe] + args, capture_output=True, timeout=30, preexec_fn=lim, cwd=W)
            err = r.stderr.decode("utf8", "replace")
            if r.returncode < 0: bad.append((n, c[0], f"signal {-r.returncode}", err[-200:]))
            elif "panicked" in err or "RUST_BACKTRACE" in err or "overflow" in err.lower() and "panick" in err.lower(): bad.append((n, c[0], f"panic exit {r.returncode}", err[-300:]))
            elif r.returncode not in (0, 1, 2): bad.append((n, c[0], f"exit {r.returncode}", err[-200:]))
        except subprocess.TimeoutExpired: bad.append((n, c[0], "TIMEOUT>30s", ""))
print(f"{total} runs over {len(cases)} hostile model files, {len(bad)} problems")
for b in bad: print("  PROBLEM:", b)
sys.exit(1 if bad else 0)
