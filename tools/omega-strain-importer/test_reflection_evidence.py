"""Synthetic reflection evidence tests, independent of Blender and game assets."""
import unittest

from reflection_evidence import match

UV = ((0,0),(1,0),(0,1))
SHADE = ((128,128,128),)*3
RECEIVER = ('floor',0)
ABOVE = ('room',0)
BELOW = ('room',1)


def face(points):
    return points, UV, SHADE


def mirror(faces):
    return [face([(x,y,-z) for x,y,z in points]) for points,_,_ in faces]


def fixture():
    a,b,c,d = (.5,.5,0),(1.5,.5,0),(.5,.5,1),(.5,1.5,1)
    walls = [face((a,b,c)),face((a,c,d))]
    floor = face(((0,0,0),(2,0,0),(0,2,0)))
    return [(RECEIVER,'tile',0x6000000064,[floor]),(ABOVE,'wall',0x44,walls),
            (BELOW,'wall',0x44,mirror(walls))]


class ReflectionEvidenceTests(unittest.TestCase):
    def test_detects_authored_mesh_pair(self):
        result = match(fixture())[0]
        self.assertEqual(result['faces'],{BELOW:{0,1}})
        self.assertEqual(result['receivers'],{RECEIVER})

    def test_same_part_symmetry_is_not_evidence(self):
        floor,top,bottom = fixture()
        self.assertEqual(match([floor,(*top[:3],top[3]+bottom[3])]),{})

    def test_bounding_box_overlap_is_not_floor_contact(self):
        floor,top,bottom = fixture()
        elsewhere = face(((2,2,0),(2,0,0),(0,2,0)))
        self.assertEqual(match([(*floor[:3],[elsewhere]),top,bottom]),{})

    def test_different_texture_or_uv_rejects_pair(self):
        floor,top,bottom = fixture()
        self.assertEqual(match([floor,top,(BELOW,'different',0x44,bottom[3])]),{})
        altered = [(points,tuple((u+.125,v) for u,v in uv),shade) for points,uv,shade in bottom[3]]
        self.assertEqual(match([floor,top,(*bottom[:3],altered)]),{})

    def test_receivers_extend_over_shared_edge_spans_not_corners(self):
        parts = fixture()
        connected = ('adjacent',0); corner = ('corner',0)
        parts.extend([(connected,'tile',0x6000000064,[face(((1,1,0),(2,0,0),(2,2,0)))]),
                      (corner,'tile',0x6000000064,[face(((2,2,0),(3,2,0),(3,3,0)))])])
        self.assertEqual(match(parts)[0]['receivers'],{RECEIVER,connected})

    def test_detached_pair_needs_receiver_and_source_section(self):
        parts = fixture()
        floating = [face(((.2,.2,2),(.5,.2,2),(.2,.5,2)))]
        parts.extend([(('other',0),'ceiling',0x44,floating),(('other',1),'ceiling',0x44,mirror(floating))])
        self.assertEqual(match(parts)[0]['faces'],{BELOW:{0,1}})
        parts[-2:] = [(('room',2),'ceiling',0x44,floating),(('room',3),'ceiling',0x44,mirror(floating))]
        self.assertEqual(match(parts)[0]['faces'],{BELOW:{0,1},('room',3):{0}})


if __name__ == '__main__':
    unittest.main()
