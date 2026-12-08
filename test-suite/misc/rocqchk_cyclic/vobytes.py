"""Byte-level edits of .vo files for misc/rocqchk_cyclic.sh. run.py imports it; every edit raises ForgeError when
its read-back fails, and returns a "verified ..." line otherwise.

A .vo file (lib/objFile.ml), all integers big-endian: int32 magic 0x436F7121 | int32 vo version | int64 position
of the segment table | segments | table. A segment: its data, then the 16-byte MD5 of the data (the trailing
digest). The table: int32 count, then per segment int32 name length, name, int64 position, int64 length (without
the digest), the data's MD5. misc/vo_segments.py reads and writes a whole file (segments in name order, a fresh MD5
in the table and after each segment's data), so the only thing wrong with a file this module rewrites is what the
edit changes; the edits that change one field in place (length, position, digest) say so.

The OCaml 4.14 marshal format (runtime/caml/intext.h; checker/marshalScan.ml reads the same): a small header, 20
bytes (magic 0x8495A6BE, data_len, num_objects, size_32, size_64, each u32), or a big one, 32 bytes (magic
0x8495A6BF, a reserved u32, then data_len, num_objects, size_64, each u64); then the items. On 64 bits the
reader's heap size is size_64.
"""
import hashlib
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import vo_segments  # noqa: E402  (misc/vo_segments.py: parse and write a whole .vo)

SMALL = 0x8495A6BE
BIG = 0x8495A6BF
SHARED_WIDTH = {0x04: 1, 0x05: 2, 0x06: 4, 0x14: 8}  # CODE_SHARED8/16/32/64: the bytes of the offset


class ForgeError(Exception):
    pass


def small_header(data_len, num_objects, size_32, size_64):
    return struct.pack(">IIIII", SMALL, data_len, num_objects, size_32, size_64)


def big_header(data_len, num_objects, size_64):
    return struct.pack(">IIQQQ", BIG, 0, data_len, num_objects, size_64)


# [1; 2; 3] as OCaml 4.14 writes it: three cons cells (small block, tag 0, size 2 = 0xA0), the ints 1, 2, 3
# (0x41..0x43) and [] (0x40). 7 bytes, 3 objects, 3 blocks of 3 words: size_32 = size_64 = 9.
LIST123 = bytes([0xA0, 0x41, 0xA0, 0x42, 0xA0, 0x43, 0x40])
FEW = bytes([0x41, 0x42, 0x43, 0x44])  # four small ints: the "few bytes after"
DBL1 = bytes([0x0C]) + struct.pack("<d", 1.0)  # CODE_DOUBLE_LITTLE 1.0

# Hand-built streams, as replacement segment data. Every header field but the one a case is about is right for
# the bytes after it (data_len = the bytes after the header, num_objects = the objects they make, sizes = the heap
# words they make); the comment says what is wrong.
STREAMS = {
    # no bytes at all: the 16-byte digest after the segment is where the header would be (M2-empty)
    "empty": b"",
    # magic "BAD!" (0x42414421), then a right small header's other fields and [1;2;3] (M2-magic, M2-chal-frame)
    "badmagic": struct.pack(">I", 0x42414421) + struct.pack(">IIII", len(LIST123), 3, 9, 9) + LIST123,
    # data_len 0x7FFFFFFF on the 7 bytes of [1;2;3], a small header (M2-datalen)
    "datalen-small": small_header(0x7FFFFFFF, 3, 9, 9) + LIST123,
    # data_len 2^40 on the 7 bytes of [1;2;3], a big header (M2-datalen)
    "datalen-big": big_header(2 ** 40, 3, 9) + LIST123,
    # [1;2;3] whose header declares 6 data bytes: its last item, [], is past data_len (M2-past)
    "past": small_header(6, 3, 9, 9) + LIST123,
    # num_objects 0xFFFFFFFF on the 7 bytes of [1;2;3] (M2-nobj)
    "nobj": small_header(len(LIST123), 0xFFFFFFFF, 9, 9) + LIST123,
    # num_objects 4 on [1;2;3], which holds 3 (M2-nobj1)
    "nobj1": small_header(len(LIST123), 4, 9, 9) + LIST123,
    # CODE_BLOCK32, tag 0, size 2^22 - 1 (the largest a 32-bit header holds), then four small ints: data_len 9,
    # 1 object, sizes 5 (a header and the four fields present) (M2-arity32)
    "block32": small_header(9, 1, 5, 5) + bytes([0x08]) + struct.pack(">I", ((2 ** 22 - 1) << 10) | 0) + FEW,
    # CODE_BLOCK64, tag 0, size 2^40, then four small ints: data_len 13, 1 object, sizes 5 (M2-arity64)
    "block64": small_header(13, 1, 5, 5) + bytes([0x13]) + struct.pack(">Q", (2 ** 40 << 10) | 0) + FEW,
    # CODE_STRING32 of length 2^31, then the 4 bytes "abcd": data_len 9, 1 object, sizes 2 (M2-str)
    "string32": small_header(9, 1, 2, 2) + bytes([0x0A]) + struct.pack(">I", 2 ** 31) + b"abcd",
    # CODE_DOUBLE_ARRAY8_LITTLE of length 1, the double 1.0: right for the Marshal grammar (data_len 10, 1 object,
    # size_32 3, size_64 2), a code the Analyze grammar has no case for (M2-code-rec)
    "dblarr8": small_header(10, 1, 3, 2) + bytes([0x0E, 0x01]) + struct.pack("<d", 1.0),
    # the code 0x1A, which no OCaml writes: data_len 1, no object (M2-code-dep)
    "code1a": small_header(1, 0, 0, 0) + bytes([0x1A]),
    # a small block (tag 0, size 1: 0x90) whose field is CODE_SHARED8 offset 0, which names the object not read
    # yet: data_len 3, 1 object, sizes 2 (M3-ref0)
    "shared8-zero": small_header(3, 1, 2, 2) + bytes([0x90, 0x04, 0x00]),
    # the same block, its field CODE_SHARED8 offset 5 when 1 object has been read (M3-refbig)
    "shared8-far": small_header(3, 1, 2, 2) + bytes([0x90, 0x04, 0x05]),
    # a top-level CODE_SHARED8 offset 1 in a stream that declares num_objects 0 (M3-noobj)
    "noobj": small_header(2, 0, 0, 0) + bytes([0x04, 0x01]),
}


def table(b):
    """[(name, pos, len, md5, offset of the entry's (pos, len) pair)] of the bytes of a .vo; pos and len signed."""
    (sp,) = struct.unpack_from(">Q", b, 8)
    off = sp
    (n,) = struct.unpack_from(">I", b, off)
    off += 4
    out = []
    for _ in range(n):
        (nl,) = struct.unpack_from(">I", b, off)
        off += 4
        name = bytes(b[off:off + nl]).decode()
        off += nl
        pos, ln = struct.unpack_from(">qq", b, off)
        out.append((name, pos, ln, bytes(b[off + 16:off + 32]), off))
        off += 32
    return out


def entry(b, name):
    for e in table(b):
        if e[0] == name:
            return e
    raise ForgeError("no segment " + name)


def read(p):
    with open(p, "rb") as f:
        return f.read()


def write_bytes(p, b):
    with open(p, "wb") as f:
        f.write(b)


def segment_range(p, name):
    """(position, length) of segment `name` of the .vo at p, from its table."""
    _, pos, ln, _, _ = entry(read(p), name)
    return pos, ln


def check_file(p, skip_md5=(), skip_digest=()):
    """Every segment's table MD5 and trailing digest are right, except where told otherwise."""
    b = read(p)
    for name, pos, ln, h, _ in table(b):
        data = b[pos:pos + ln]
        if name not in skip_md5 and hashlib.md5(data).digest() != h:
            raise ForgeError("%s: %s: the table's MD5 does not match the data" % (p, name))
        if name not in skip_digest and name not in skip_md5 and b[pos + ln:pos + ln + 16] != h:
            raise ForgeError("%s: %s: the trailing digest does not match" % (p, name))
    return b


def header_fields(data):
    """The marshal header at the start of data, as a dict, or a reason it is not one."""
    if len(data) < 4:
        return {"header": "absent (%d bytes)" % len(data)}
    (m,) = struct.unpack_from(">I", data, 0)
    if m == SMALL and len(data) >= 20:
        _, dl, no, s32, s64 = struct.unpack_from(">IIIII", data, 0)
        return {"header": "small", "data_len": dl, "num_objects": no, "size_32": s32, "size_64": s64, "hlen": 20}
    if m == BIG and len(data) >= 32:
        _, _, dl, no, s64 = struct.unpack_from(">IIQQQ", data, 0)
        return {"header": "big", "data_len": dl, "num_objects": no, "size_64": s64, "hlen": 32}
    return {"header": "not a marshal header (magic 0x%08X, %d bytes)" % (m, len(data))}


def describe(data):
    h = header_fields(data)
    return h["header"] + "".join(" %s=%d" % (k, h[k]) for k in ("data_len", "num_objects", "size_32", "size_64")
                                 if k in h)


def segments(p):
    try:
        return vo_segments.parse(p)
    except AssertionError as e:
        raise ForgeError("%s: %s (before the edit)" % (p, e))


# --- The walk: what runtime/intern.c of OCaml 4.14 reads, for the honest streams the placements start from (no
# custom block, no code pointer: the census found neither in any honest segment). Counted objects are intern.c's:
# every block of size > 0, string, double and double array; heap words: a block 1 + size (an atom none), a string
# 1 + (len + 8) / 8, a double 2, a double array 1 + n.

def walk(seg, trace=None):
    """(objects, words, consumed data bytes) of the small-header stream seg; with a list `trace`, appends (offset
    of each item's code in seg, objects read before it). Raises ForgeError on anything it does not read."""
    h = header_fields(seg)
    if h["header"] != "small":
        raise ForgeError("not a small marshal header: " + h["header"])
    b = seg[:20 + h["data_len"]]
    p, n = 20, len(b)
    count = words = 0
    left = [1]  # fields left of each open block; the bottom one reads the one top-level value

    def skip(k):
        nonlocal p
        if p + k > n:
            raise ForgeError("the stream runs past its data_len at offset %d" % (p - 20))
        p += k
        return b[p - k:p]

    def take(k):
        return int.from_bytes(skip(k), "big")

    while left:
        if left[-1] == 0:
            left.pop()
            continue
        left[-1] -= 1
        if trace is not None:
            trace.append((p, count))
        code = take(1)
        if code >= 0x80:
            tag, size = code & 0xF, (code >> 4) & 0x7
        elif code >= 0x40:
            continue
        elif code >= 0x20:
            skip(code & 0x1F)
            count += 1
            words += 1 + ((code & 0x1F) + 8) // 8
            continue
        elif code <= 0x03:
            take((1, 2, 4, 8)[code])
            continue
        elif code in SHARED_WIDTH:
            o = take(SHARED_WIDTH[code])
            if not 0 < o <= count:
                raise ForgeError("an invalid shared reference at offset %d" % (p - 20))
            continue
        elif code in (0x08, 0x13):
            hd = take(4 if code == 0x08 else 8)
            tag, size = hd & 0xFF, hd >> 10
        elif code in (0x09, 0x0A, 0x15):
            ln = take({0x09: 1, 0x0A: 4, 0x15: 8}[code])
            skip(ln)
            count += 1
            words += 1 + (ln + 8) // 8
            continue
        elif code in (0x0B, 0x0C):
            take(8)
            count += 1
            words += 2
            continue
        elif code in (0x0D, 0x0E, 0x07, 0x0F, 0x16, 0x17):
            ln = take(1 if code in (0x0D, 0x0E) else 4 if code in (0x07, 0x0F) else 8)
            skip(8 * ln)
            count += 1
            words += 1 + ln
            continue
        else:
            raise ForgeError("code 0x%02X at offset %d, which an honest stream does not hold" % (code, p - 21))
        if size == 0:
            continue
        count += 1
        words += 1 + size
        left.append(size)
    return count, words, p - 20


def honest_header(p, seg, name):
    """The header of an honest stream, checked against the walk (objects, words and data bytes all equal)."""
    h = header_fields(seg)
    objects, words, consumed = walk(seg)
    if h["header"] != "small" or (objects, words, consumed) != (h["num_objects"], h["size_64"], h["data_len"]):
        raise ForgeError("%s: %s: the header (%s) is not what the walk counts (%d objects, %d words, %d bytes)"
                         % (p, name, describe(seg), objects, words, consumed))
    return h


# --- Edits.

def write_segment(p, ver, segs, name, new, what):
    """Segment `name` of p becomes new, every table MD5 and trailing digest rewritten, then read back; its
    length."""
    segs[name] = new
    vo_segments.write(p, ver, segs)
    b = check_file(p)
    _, pos, ln, _, _ = entry(b, name)
    if b[pos:pos + ln] != new:
        raise ForgeError("%s: %s: the data is not the %s" % (p, name, what))
    return ln


def replace(p, name, newdata, what):
    """Segment `name` of p becomes newdata; every table MD5 and trailing digest rewritten."""
    ver, segs = segments(p)
    if name not in segs:
        raise ForgeError("%s: no segment %s" % (p, name))
    ln = write_segment(p, ver, segs, name, newdata, what)
    return "verified %s: %s: %s is %d bytes, marshal %s" % (what, p, name, ln, describe(newdata))


def stream(p, name, sname):
    return replace(p, name, STREAMS[sname], "stream " + sname)


def wrongtype(p, name, other):
    """Segment `name` holds segment `other`'s data: a valid marshalled value of the wrong type (M4)."""
    _, segs = segments(p)
    return replace(p, name, segs[other], "wrongtype")


def corrupt(p, name):
    """Segment `name`'s data replaced by 0x7f bytes of its length (lazyopaque's corrupt; S16)."""
    _, segs = segments(p)
    if name not in segs:
        raise ForgeError("%s: no segment %s" % (p, name))
    return replace(p, name, b"\x7f" * len(segs[name]), "corrupt")


def poke(p, name, off, blob):
    """Bytes of segment `name`'s data at off replaced by blob, every hash rewritten (lazyopaque's poke; its (u))."""
    _, segs = segments(p)
    data = bytearray(segs[name])
    if off + len(blob) > len(data):
        raise ForgeError("%s: %s: %d bytes, too short to poke at %d" % (p, name, len(data), off))
    data[off:off + len(blob)] = blob
    return replace(p, name, bytes(data), "poke")


def whsize(p, name, kind):
    """The 64-bit word size of segment `name`'s small header raised: plus1 (computed + 1, M2b-whsize1) or big (a
    big header over the same data with size_64 2^40, M2b-whsize-huge); data_len, num_objects and data kept."""
    _, segs = segments(p)
    seg = segs[name]
    h = honest_header(p, seg, name)
    body = seg[20:]
    if kind == "plus1":
        new = small_header(h["data_len"], h["num_objects"], h["size_32"], h["size_64"] + 1) + body
    elif kind == "big":
        new = big_header(h["data_len"], h["num_objects"], 2 ** 40) + body
    else:
        raise ForgeError("whsize: plus1 or big, not " + kind)
    return replace(p, name, new, "whsize " + kind)


def set_length(p, name, v):
    """Segment `name`'s length in the table set to v, in place; data, position and both digests intact (M1)."""
    data = bytearray(read(p))
    _, pos, ln, h, off = entry(data, name)
    struct.pack_into(">q", data, off + 8, v)
    write_bytes(p, data)
    b = check_file(p, skip_md5=(name,))
    _, pos2, ln2, h2, _ = entry(b, name)
    if ln2 != v or pos2 != pos or h2 != h or hashlib.md5(b[pos:pos + ln]).digest() != h \
            or b[pos + ln:pos + ln + 16] != h:
        raise ForgeError("%s: %s: the length is not %d, or the data, position or digests moved" % (p, name, v))
    return "verified length: %s: %s declares length %d (was %d)" % (p, name, v, ln)


def set_position_from_end(p, name, k):
    """Segment `name`'s position in the table set to the file size minus k, in place (M2-short)."""
    data = bytearray(read(p))
    v = len(data) - k
    _, pos, ln, h, off = entry(data, name)
    struct.pack_into(">q", data, off, v)
    write_bytes(p, data)
    _, pos2, ln2, h2, _ = entry(read(p), name)
    if pos2 != v or ln2 != ln or h2 != h:
        raise ForgeError("%s: %s: the position is not %d" % (p, name, v))
    return "verified position: %s: %s at the file size minus %d (was %d)" % (p, name, k, pos)


def zero_digest(p, name):
    """The 16 bytes after segment `name`'s data become zeros, in place (lazyopaque's digest; M1b-digest)."""
    data = bytearray(read(p))
    _, pos, ln, h, _ = entry(data, name)
    data[pos + ln:pos + ln + 16] = b"\x00" * 16
    write_bytes(p, data)
    b = check_file(p, skip_digest=(name,))
    if b[pos + ln:pos + ln + 16] != b"\x00" * 16 or hashlib.md5(b[pos:pos + ln]).digest() != h:
        raise ForgeError("%s: %s: the trailing digest is not zeros, or the data changed" % (p, name))
    return "verified digest: %s: the 16 bytes after %s's data are zeros" % (p, name)


def remove_digest(p, name):
    """The file rewritten with no trailing digest after segment `name`'s data (M1b-nodigest). vo_segments.write
    always writes it, so the digest is cut out here and the later positions and the table's moved back by 16."""
    ver, segs = segments(p)
    vo_segments.write(p, ver, segs)
    b = bytearray(read(p))
    _, cut_pos, cut_len, _, _ = entry(b, name)
    cut = cut_pos + cut_len
    (sp,) = struct.unpack_from(">Q", b, 8)
    for n, pos, ln, h, off in table(b):
        if pos > cut:
            struct.pack_into(">q", b, off, pos - 16)
    struct.pack_into(">Q", b, 8, sp - 16)
    out = b[:cut] + b[cut + 16:]
    write_bytes(p, out)
    b2 = check_file(p, skip_digest=(name,))
    _, pos, ln, h, _ = entry(b2, name)
    if b2[pos + ln:pos + ln + 16] == h:
        raise ForgeError("%s: %s: the bytes after the data are still its digest" % (p, name))
    return "verified nodigest: %s: %s's data (%d bytes) is followed by no digest" % (p, name, ln)


def redigest(client, old_x, new_x):
    """Record new_x's library-segment MD5 where client's summary and library segments hold old_x's (md_deps and
    the compiled library's dependency array), every hash rewritten."""
    old, new = entry(read(old_x), "library")[3], entry(read(new_x), "library")[3]
    if old == new:
        return "verified redigest: %s: the library hash is unchanged" % client
    ver, segs = segments(client)
    for s in ("summary", "library"):
        if segs[s].count(old) == 0:
            raise ForgeError("%s: %s holds no copy of the library hash %s" % (client, s, old.hex()))
        segs[s] = segs[s].replace(old, new)
    vo_segments.write(client, ver, segs)
    check_file(client)
    return "verified redigest: %s: %s -> %s" % (client, old.hex(), new.hex())


# --- The U1-U3 and U5 items: one Marshal item put where forge.ml left the placeholder int PH (CODE_INT64
# 0x00005AFE5AFE5AFE), data_len, num_objects and size_64 set to what the items need, so that the
# item is the only defect. Each: (item bytes, objects, heap words) as runtime/intern.c of OCaml 4.14 counts them (a
# custom block of deserialized size s: one object and 2 + (s + 7) / 8 words; a code pointer: none).
PH9 = bytes([0x03]) + struct.pack(">Q", 0x5AFE5AFE5AFE)


def blk32(tag, fields, size):
    return bytes([0x08]) + struct.pack(">I", (size << 10) | tag) + fields


UITEMS = {
    # U1: block tags, CODE_BLOCK32, fields small ints (0x41 = 1, 0x42 = 2) unless said
    "U1-tag-246": (blk32(246, b"\x41", 1), 1, 2),
    "U1-tag-247": (blk32(247, b"\x41\x42", 2), 1, 3),
    "U1-tag-248s1": (blk32(248, b"\x41", 1), 1, 2),
    "U1-tag-248s2": (blk32(248, b"\x22ab\x41", 2), 2, 3 + 2),       # a small string "ab", then the int 1
    "U1-tag-249": (blk32(249, b"\x41", 1), 1, 2),
    "U1-tag-250s2": (blk32(250, b"\x41\x42", 2), 1, 3),
    "U1-tag-251": (blk32(251, b"\x41", 1), 1, 2),
    "U1-tag-252": (blk32(252, b"\x41", 1), 1, 2),
    "U1-tag-253": (blk32(253, b"\x41", 1), 1, 2),
    "U1-tag-254": (blk32(254, b"\x41", 1), 1, 2),
    "U1-tag-255": (blk32(255, b"\x41\x42", 2), 1, 3),
    "U1-fwd-int": (blk32(250, b"\x47", 1), 1, 2),                    # Forward_tag, its field the int 7
    "U1-fwd-block": (blk32(250, b"\x90\x41", 1), 2, 2 + 2),          # its field a tag-0 block of size 1 (int 1)
    # U1's accepted controls
    "U1-fwd-double": (blk32(250, DBL1, 1), 2, 2 + 2),
    "U1-fwd-fwd-double": (blk32(250, blk32(250, DBL1, 1), 1), 3, 2 + 2 + 2),
    # the edge of the tag rule: a Forward_tag atom (size 0: no object, no word)
    "U1-fwd0": (bytes([0x08]) + struct.pack(">I", 250), 0, 0),
    # U2: code and infix pointers
    "U2-codeptr": (bytes([0x10]) + struct.pack(">I", 0) + bytes(16), 0, 0),
    "U2-infix": (bytes([0x11]) + struct.pack(">I", 16) + b"\x90\x41", 1, 2),
    # U3: custom items (FIXED: no size in the stream; LEN: size_32 u32, size_64 u64)
    "U3-custom-_i": (bytes([0x19]) + b"_i\0" + struct.pack(">i", 5), 1, 3),
    "U3-custom-_j": (bytes([0x19]) + b"_j\0" + struct.pack(">q", 5), 1, 3),
    "U3-custom-_j-old": (bytes([0x12]) + b"_j\0" + struct.pack(">q", 5), 1, 3),   # pre-4.08 CODE_CUSTOM
    "U3-custom-_n": (bytes([0x19]) + b"_n\0" + bytes([2]) + struct.pack(">q", 5), 1, 3),
    # a 1-dimension int8 (SINT8 = 2, C layout) bigarray: num_dims 1, flags 2, dim 0xFFFF then u64 2^40, 4 data
    # bytes; caml_ba_deserialize returns 32 + 8 * 1 = 40 = size_64
    "U3-custom-_bigarr02": (bytes([0x18]) + b"_bigarr02\0" + struct.pack(">IQ", 20, 40) + struct.pack(">II", 1, 2)
                            + b"\xff\xff" + struct.pack(">Q", 2 ** 40) + b"\x01\x02\x03\x04", 1, 2 + 5),
    "U3-custom-_zz": (bytes([0x18]) + b"_zz\0" + struct.pack(">IQ", 8, 8) + bytes(8), 1, 3),
    # U5: float arrays of length 0, each code and byte order
    "U5-dblarr8-big": (bytes([0x0D, 0]), 1, 1),
    "U5-dblarr8-little": (bytes([0x0E, 0]), 1, 1),
    "U5-dblarr32-big": (bytes([0x0F]) + bytes(4), 1, 1),
    "U5-dblarr32-little": (bytes([0x07]) + bytes(4), 1, 1),
    "U5-dblarr64-big": (bytes([0x16]) + bytes(8), 1, 1),
    "U5-dblarr64-little": (bytes([0x17]) + bytes(8), 1, 1),
}
# U4: one header field of an honest segment; only the header changes (datalen-above also appends one 0 byte)
U4KINDS = ("U4-wsize-below", "U4-wsize-major", "U4-wsize-max", "U4-nobj-below", "U4-wsize-zero", "U4-datalen-above")


def tag_item(tag):
    """A block of size 1 holding the int 1, with the given tag (U1-tag-limit, and the tags OCaml 5 adds)."""
    return (blk32(tag, b"\x41", 1), 1, 2)


def enc_shared(o):
    """CODE_SHARED8/16/32/64 for the offset o, at the width extern.c picks."""
    if o < 0x100:
        return bytes([0x04, o])
    if o < 0x10000:
        return bytes([0x05]) + struct.pack(">H", o)
    if o < 1 << 32:
        return bytes([0x06]) + struct.pack(">I", o)
    return bytes([0x14]) + struct.pack(">Q", o)


def place(p, name, label, item):
    """Put item = (bytes, objects, words) where the placeholder PH is in segment `name` of p. Every shared
    reference after it that names an object read before it gets its offset raised by the item's objects
    (re-encoded at the width extern.c would pick); data_len, num_objects and size_64 are set to what the new stream
    needs (size_32 is left as it was)."""
    ibytes, iobj, iwords = item
    ver, segs = segments(p)
    seg = segs[name]
    h = honest_header(p, seg, name)
    tr = []
    walk(seg, tr)
    phs = [(pos, cnt) for pos, cnt in tr if seg[pos:pos + 9] == PH9]
    if len(phs) != 1:
        raise ForgeError("%s: %s: %d placeholder items, not one" % (p, name, len(phs)))
    ph_pos, ph_cnt = phs[0]
    out, last = bytearray(), 20
    for pos, cnt in tr:
        if pos < ph_pos:
            continue
        if pos == ph_pos:
            out += seg[last:pos] + ibytes
            last = pos + 9
            continue
        code = seg[pos]
        if code in SHARED_WIDTH:
            k = SHARED_WIDTH[code]
            o = int.from_bytes(seg[pos + 1:pos + 1 + k], "big")
            if cnt - o < ph_cnt:
                out += seg[last:pos] + enc_shared(o + iobj)
                last = pos + 1 + k
    body = bytes(out) + bytes(seg[last:20 + h["data_len"]])
    new = small_header(len(body), h["num_objects"] + iobj, h["size_32"], h["size_64"] + iwords) + body
    write_segment(p, ver, segs, name, new, "placed stream")
    return "verified place: %s: %s: item %s (%s) in place of the placeholder; header %s" % (
        p, name, label, ibytes.hex(), describe(new))


def uheader(p, name, kind):
    """U4: one header field of the honest segment `name` (whose header must equal the walk) changed."""
    ver, segs = segments(p)
    seg = segs[name]
    h = honest_header(p, seg, name)
    dl, no, s32, s64, body = h["data_len"], h["num_objects"], h["size_32"], h["size_64"], seg[20:]
    if kind == "U4-wsize-below":
        new = small_header(dl, no, s32, s64 - 1) + body
    elif kind == "U4-wsize-major":
        new = small_header(dl, no, s32, max(257, s64 + 1)) + body
    elif kind == "U4-wsize-max":
        new = big_header(dl, no, 2 ** 54 - 1) + body
    elif kind == "U4-nobj-below":
        new = small_header(dl, no - 1, s32, s64) + body
    elif kind == "U4-wsize-zero":
        new = small_header(dl, no, s32, 0) + body
    elif kind == "U4-datalen-above":
        new = small_header(dl + 1, no, s32, s64) + body + b"\x00"
    else:
        raise ForgeError("no U4 kind " + kind)
    write_segment(p, ver, segs, name, new, "new stream")
    return "verified uheader: %s: %s: %s: header %s, was %s" % (p, name, kind, describe(new), describe(seg))
