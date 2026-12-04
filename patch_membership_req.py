#!/usr/bin/env python3
"""Debug patch for OPMemberShip.apk: log every request body (biz_content JSON, incl. token/deviceId) Membership builds in
com/oneplus/membership/data/a/b.smali, plain text, logcat tag OPDBG, prefix "REQ:".
Uses no new registers (invoke-static/range on the register that already holds the string).
Usage: python3 patch_membership_req.py <decoded Membership dir>
"""
import re, sys, pathlib
root = pathlib.Path(sys.argv[1])
files = [p for d in root.iterdir() if d.is_dir() and d.name.startswith("smali")
         for p in [d / "com/oneplus/membership/data/a/b.smali"] if p.exists()]
if len(files) != 1:
    sys.exit("expected exactly one data/a/b.smali, found %d" % len(files))
f = files[0]; s = f.read_text()
if "Lcom/opdbg/Req;" in s:
    print("already patched"); sys.exit(0)
rx = re.compile(r'(?P<call>[ \t]*invoke-virtual \{[vp]\d+\}, Lcom/google/gson/JsonObject;->toString\(\)Ljava/lang/String;\n'
                r'(?:[ \t]*\n)*[ \t]*move-result-object (?P<reg>[vp]\d+)\n)')
n = [0]
def add(m):
    n[0] += 1
    return m.group("call") + "\n    invoke-static/range {%s .. %s}, Lcom/opdbg/Req;->log(Ljava/lang/String;)V\n\n" % (m.group("reg"), m.group("reg"))
t = rx.sub(add, s)
if not n[0]:
    sys.exit("no JsonObject.toString site found in data/a/b.smali")
f.write_text(t)
cls = '''.class public Lcom/opdbg/Req;
.super Ljava/lang/Object;
.source "Req.java"


.method public static log(Ljava/lang/String;)V
    .locals 2

    const-string v0, "OPDBG"

    invoke-static {p0}, Ljava/lang/String;->valueOf(Ljava/lang/Object;)Ljava/lang/String;

    move-result-object v1

    new-instance p0, Ljava/lang/StringBuilder;

    const-string v0, "REQ:"

    invoke-direct {p0, v0}, Ljava/lang/StringBuilder;-><init>(Ljava/lang/String;)V

    invoke-virtual {p0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    invoke-virtual {p0}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v1

    const-string v0, "OPDBG"

    invoke-static {v0, v1}, Landroid/util/Log;->i(Ljava/lang/String;Ljava/lang/String;)I

    return-void
.end method
'''
out = f.parent.parent.parent.parent.parent / "opdbg/Req.smali"
out.parent.mkdir(parents=True, exist_ok=True); out.write_text(cls)
print("hooks:", n[0], "->", out)
