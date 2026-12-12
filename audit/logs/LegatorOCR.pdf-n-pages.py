import sys
n=int(sys.argv[1])
many=b"".join(b"%d 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] >>\nendobj\n"%(i+3) for i in range(n))
d=(b"%PDF-1.7\n1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n2 0 obj\n<< /Type /Pages /Kids ["+b" ".join(b"%d 0 R"%(i+3) for i in range(n))+b"] /Count %d >>\nendobj\n"%n+many+b"trailer\n<< /Root 1 0 R /Size %d >>\n%%%%EOF\n"%(n+3))
open(sys.argv[2],"wb").write(d)
