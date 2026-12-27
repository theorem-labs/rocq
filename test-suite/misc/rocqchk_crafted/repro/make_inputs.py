#!/usr/bin/env python3
"""Builds the crafted inputs of the five rows of README.md from the two honest sources in src/.

Run it from the test-suite/ directory of a checkout of sjawhar/rocq, base 07e45e36 or head f7a7241f: it imports
misc/vo_segments.py, and recdep.ml (beside this file) does `#use "./misc/rocqchk_forge_lib.ml"`; both files are
the same at the two commits.

  python3 <this dir>/make_inputs.py ROCQ OUT

ROCQ is the `rocq` binary of that checkout's build; OUT gets inputs/<row>/{X.vo,ClX.vo} and inputs/honest/.
A .vo is lib/objFile.ml's layout, all integers big-endian: int32 magic, int32 version, int64 position of the table
of segments, the segments (data, then its 16-byte MD5), then the table: int32 count, and per segment int32 name
length, name, int64 position, int64 length, 16-byte MD5."""
import hashlib
import os
import shutil
import struct
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.getcwd(), "misc"))
import vo_segments  # noqa: E402


def rd(p):
    with open(p, "rb") as f:
        return f.read()


def wr(p, b):
    with open(p, "wb") as f:
        f.write(b)


def table(b):
    """[(name, position, length, md5, offset of the entry's name length)] of a .vo's table of segments."""
    (sp,) = struct.unpack_from(">Q", b, 8)
    (n,) = struct.unpack_from(">I", b, sp)
    off, out = sp + 4, []
    for _ in range(n):
        (nl,) = struct.unpack_from(">I", b, off)
        name = bytes(b[off + 4:off + 4 + nl]).decode()
        pos, ln = struct.unpack_from(">qq", b, off + 4 + nl)
        out.append((name, pos, ln, bytes(b[off + 4 + nl + 16:off + 4 + nl + 32]), off))
        off += 4 + nl + 32
    return out


def entry(b, name):
    for e in table(b):
        if e[0] == name:
            return e
    raise SystemExit("no segment " + name)


def main(rocq, out):
    honest = os.path.join(out, "inputs", "honest")
    os.makedirs(honest)
    for f in ("X", "ClX"):
        shutil.copyfile(os.path.join(HERE, "src", f + ".v"), os.path.join(honest, f + ".v"))
        subprocess.run([rocq, "c", "-q", "-native-compiler", "no", "-R", honest, "T",
                        os.path.join(honest, f + ".v")], check=True)

    def row(name):
        d = os.path.join(out, "inputs", name)
        os.makedirs(d)
        for f in ("X.vo", "ClX.vo"):
            shutil.copyfile(os.path.join(honest, f), os.path.join(d, f))
        return os.path.join(d, "X.vo")

    # r1: X's table of opaque proofs is [||] (a small header: data_len 1, 0 objects, 0 words; then 0x80, the atom
    # of tag 0): it validates (an array of length 0), and X's opaque constant q names index 0 of it.
    x = row("r1-emptytable")
    ver, segs = vo_segments.parse(x)
    segs["opaques"] = struct.pack(">IIIII", 0x8495A6BE, 1, 0, 0, 0) + b"\x80"
    vo_segments.write(x, ver, segs)
    print("r1: %s: opaques := [||]" % x)

    # r2: X's summary md_deps gets one more entry, (T.ClX, Dvo_or_vi <MD5 of ClX's library segment>); ClX requires
    # X, so the two depend on each other.
    x = row("r2-recdep")
    subprocess.run(["ocaml", os.path.join(HERE, "recdep.ml"), os.path.join(honest, "X.vo"),
                    os.path.join(honest, "ClX.vo"), x], check=True)

    # r3: the table entry "opaques" (or "summary") renamed, in place, to a name of the same length: the segment the
    # loader asks for is not in the table.
    for name, old, new in (("r3-noopq", "opaques", "opaquez"), ("r3-nosum", "summary", "summarz")):
        x = row(name)
        b = bytearray(rd(x))
        _, _, _, _, off = entry(b, old)
        b[off + 4:off + 4 + len(old)] = new.encode()
        wr(x, bytes(b))
        print("r3: %s: table entry %s renamed %s" % (x, old, new))

    # r4: the first table entry's name length, in place, 0xFFFFFFFF (Int32 -1).
    x = row("r4-namelen-neg")
    b = bytearray(rd(x))
    (sp,) = struct.unpack_from(">Q", b, 8)
    struct.pack_into(">I", b, sp + 4, 0xFFFFFFFF)
    wr(x, bytes(b))
    print("r4: %s: first table entry's name length 0xFFFFFFFF" % x)

    # r5: the table entry "summary" given, in place, the position, length and MD5 of the "opaques" (or "library")
    # entry: the summary is read from another segment's bytes, which are a well-formed value of another type.
    for name, src in (("r5-sum-is-opq", "opaques"), ("r5-sum-is-lib", "library")):
        x = row(name)
        b = bytearray(rd(x))
        _, spos, sln, sh, _ = entry(b, src)
        _, _, _, _, off = entry(b, "summary")
        nl = len("summary")
        struct.pack_into(">qq", b, off + 4 + nl, spos, sln)
        b[off + 4 + nl + 16:off + 4 + nl + 32] = sh
        wr(x, bytes(b))
        print("r5: %s: summary entry := the %s entry's position, length and MD5" % (x, src))

    for root, _, files in sorted(os.walk(os.path.join(out, "inputs"))):
        for f in sorted(files):
            if f.endswith((".glob", ".aux", ".vos", ".vok")) or f.startswith("."):
                os.remove(os.path.join(root, f))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
