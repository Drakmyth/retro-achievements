"""Read XYZ and reciprocal depth from packed PCSX2 GS dump vertices."""
from collections import defaultdict
import ctypes
from struct import unpack_from


def read(path, zstd_library):
    data = path.read_bytes()
    if data[:4] != b'\x28\xb5\x2f\xfd': return data
    if not zstd_library: raise ValueError('Supply --zstd-library (PCSX2 zstd.dll or libzstd), or an uncompressed dump')
    library = ctypes.CDLL(str(zstd_library))
    size = library.ZSTD_getFrameContentSize
    size.argtypes = [ctypes.c_void_p, ctypes.c_size_t]; size.restype = ctypes.c_ulonglong
    limit = 128*1024*1024
    length = size(data, len(data))
    if length > limit: length = limit  # PCSX2 may omit the size in the frame header.
    out = ctypes.create_string_buffer(length)
    decompress = library.ZSTD_decompress
    decompress.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_void_p, ctypes.c_size_t]
    decompress.restype = ctypes.c_size_t
    length = decompress(out, len(out), data, len(data))
    if not 0 < length <= len(out): raise ValueError('GS dump decompression failed or exceeds 128 MiB')
    return out.raw[:length]


def vertices(data, frame=0):
    magic, header = unpack_from('<II', data)
    if magic != 0xffffffff: raise ValueError('Expected a PCSX2 GS dump with an extended header')
    _, state_length = unpack_from('<II', data, 8)
    i = 8+header+state_length+8192
    current = 0; pending = {}; stq = defaultdict(lambda: (0,0,0))
    while i < len(data) and current <= frame:
        packet = data[i]; i += 1
        if packet == 1: current += 1; i += 1; continue
        if packet == 2: i += 4; continue
        if packet == 3: i += 8192; continue
        if packet != 0: raise ValueError(f'Unknown GS dump packet: {packet}')
        path, n = unpack_from('<BI', data, i); i += 5; end = i+n
        if end > len(data) or n % 16: raise ValueError('Truncated GIF transfer')
        while i < end:
            if path not in pending:
                tag, regs = unpack_from('<QQ', data, i); i += 16
                loop, mode, count = tag&0x7fff, tag>>58&3, (tag>>60) or 16
                if not loop: continue
                pending[path] = [mode, tuple(regs>>(4*j)&15 for j in range(count)), loop*count if mode<2 else loop, 0]
            state = pending[path]; mode, regs, left, start = state
            stride = 8 if mode == 1 else 16
            take = min(left, (end-i)//stride)
            if mode == 0 and current == frame and len(regs) % 3 == 0 and regs == (2,1,4)*(len(regs)//3):
                for j in range(take):
                    offset = i+16*j; reg = regs[(start+j)%len(regs)]
                    if reg == 2: stq[path] = unpack_from('<3f', data, offset)
                    if reg == 4:
                        s,t,q = stq[path]
                        if 0 < q < 100:
                            x,y = unpack_from('<2I', data, offset)
                            yield (x&65535)/16, (y&65535)/16, 1/q, s/q, 1-t/q
            i += take*stride
            if take == left:
                if mode == 1 and (start+take)%2: i += 8
                del pending[path]
            else: state[2:] = left-take, start+take
