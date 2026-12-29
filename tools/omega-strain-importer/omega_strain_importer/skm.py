"""Read bind-pose portrait geometry from PS2 SKM vertex and strip packets."""
import re
from struct import iter_unpack, unpack_from

VERTICES = re.compile(rb"\x04\xc0(.)\x6d", re.DOTALL)


def triangles(data):
    """Return positions, UVs, and neutral vertex colors for static portraits.

    This reads the stored bind-pose positions. It does not apply skin weights,
    morphs, or animation. Skipped strip indices still advance strip parity.
    """
    slots = {}
    faces = set()
    packets = [match for match in VERTICES.finditer(data)
               if match.start() >= 20 and match.start() % 4 == 0
               and match[1][0] and match[1][0] % 2 == 0]
    for packet, following in zip(packets, [*packets[1:], None]):
        start = packet.end()
        end = start + 8 * packet[1][0]
        limit = following.start() if following else len(data)
        if end > limit:
            continue
        # Weighted packets may put a float UNPACK between vertices and indices.
        strip = next((i for i in range(end + 4, limit - 3, 4)
                      if data[i + 1] == 0x80 and data[i + 3] == 0x6e
                      and 0 < data[i] <= limit - i - 4), None)
        if strip is None:
            continue
        base, = unpack_from("<H", data, packet.start() - 20)
        if base + packet[1][0] // 2 > 128:
            continue
        for index, vertex in enumerate(iter_unpack("<8H", data[start:end]), base):
            x, y, z, _, u, v, _, _ = ((value - 32768) / 256 for value in vertex)
            slots[index] = (x, y, z), (u, 1 - v)
        # Use the VIF count: the adjacent descriptor count is not the size of
        # this UNPACK, and cutting at it drops visible strips on some faces.
        indices = data[strip + 4:strip + 4 + data[strip]]
        for i in range(2, len(indices)):
            if indices[i] & 128:
                continue
            a, b, c = (n & 127 for n in indices[i - 2:i + 1])
            if i & 1:
                a, b = b, a
            if not all(n in slots for n in (a, b, c)):
                continue
            points, uv = zip(*(slots[n] for n in (a, b, c)))
            key = tuple(sorted(points))
            if len(set(points)) != 3 or key in faces:
                continue
            faces.add(key)
            yield points, uv, ((128, 128, 128),) * 3
