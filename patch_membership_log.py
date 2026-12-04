#!/usr/bin/env python3
"""Debug patch for OPMemberShip.apk (com.oneplus.membership): print its own (normally RSA-encrypted) log lines in plain text.

Membership's logger (com.oneplus.membership.utils.h) formats every info/debug line and passes it through
utils.n.b(String) -> RSA with a OnePlus public key -> Log.i("OPMember/<tag>", <base64>)  (the unreadable blocks in logcat).

This patch makes n.b(String) also write the plain text to logcat, tag OPDBG, before it is encrypted.
The original encrypted line is still logged exactly as before.

Usage: python3 patch_membership_log.py <decoded Membership dir>
"""
import sys, pathlib

root = pathlib.Path(sys.argv[1])
files = [p for d in root.iterdir() if d.is_dir() and d.name.startswith("smali")
         for p in [d / "com/oneplus/membership/utils/n.smali"] if p.exists()]
if len(files) != 1:
    sys.exit("expected exactly one com/oneplus/membership/utils/n.smali, found %d" % len(files))
f = files[0]
s = f.read_text()
if "OPDBG" in s:
    print("already patched")
    sys.exit(0)

head = ".method public static b(Ljava/lang/String;)Ljava/lang/String;\n    .locals 2\n"
if s.count(head) != 1:
    sys.exit("n.b(String) not found exactly once (or .locals changed) - wrong OPMemberShip.apk version?")

add = (
    "\n"
    "    const-string v0, \"OPDBG\"\n"
    "\n"
    "    invoke-static {p0}, Ljava/lang/String;->valueOf(Ljava/lang/Object;)Ljava/lang/String;\n"
    "\n"
    "    move-result-object v1\n"
    "\n"
    "    invoke-static {v0, v1}, Landroid/util/Log;->i(Ljava/lang/String;Ljava/lang/String;)I\n"
)
f.write_text(s.replace(head, head + add))
print("patched", f)
