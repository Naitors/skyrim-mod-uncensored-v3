"""Give every compiled script a plain header: file name only, no user, no machine, no clock. Same source, same bytes, on any computer."""
import glob, os, struct, sys
def fix(p):
    b = open(p, 'rb').read(); assert b[:8] == b'\xfaW\xc0\xde\x03\x02\x00\x01', p; at = 16; S = []
    for _ in range(3): n = struct.unpack_from('>H', b, at)[0]; S.append(b[at + 2:at + 2 + n]); at += 2 + n
    name = os.path.basename(S[0].decode()).encode(); assert name.lower() == os.path.basename(p)[:-4].lower().encode() + b'.psc', (p, S)
    n = struct.unpack_from('>H', b, at)[0]; assert 0 < n < 20000 and all(32 <= c < 127 for c in b[at + 4:at + 8]), p  # what follows is the string table
    s = lambda x: struct.pack('>H', len(x)) + x; open(p, 'wb').write(b[:8] + struct.pack('>Q', 1798329600) + s(name) + s(b'build') + s(b'build') + b[at:])
for p in glob.glob(sys.argv[1] + '/*.pex'): fix(p)
