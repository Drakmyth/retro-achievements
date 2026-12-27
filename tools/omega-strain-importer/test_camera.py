import struct
import unittest

import numpy as np
from scipy.spatial.transform import Rotation

from fit_camera import fit, project
from gs_vertices import vertices


class CameraTests(unittest.TestCase):
    def setUp(self):
        self.shot = dict(camera=dict(matrix=np.eye(4).tolist(),lens=36))
        self.intrinsics = [256,256,128,128]
        rng = np.random.default_rng(50)
        xyz = rng.uniform([-3,-3,-14], [3,3,-5], (25,3))
        target,_ = project([.12,.1,-.035], Rotation.from_rotvec([.02,-.026,.008]), 1.04, xyz, self.intrinsics)
        self.rows = [dict(world=p,pixel=uv,holdout=i%4==0,label=str(i)) for i,(p,uv) in enumerate(zip(xyz,target))]

    def test_recovers_pose_from_independent_landmarks(self):
        result = fit(self.shot,self.intrinsics,self.rows,1)
        self.assertTrue(result['accepted'])
        self.assertLess(result['after']['holdout']['p90'], .001)
        self.assertAlmostEqual(self.shot['camera']['lens'], 37.44, places=4)

    def test_rejects_incompatible_holdouts_without_changing_recipe(self):
        for row in self.rows:
            if row['holdout']: row['pixel'] += [90,22]
        result = fit(self.shot,self.intrinsics,self.rows,1)
        self.assertFalse(result['accepted']); self.assertEqual(self.shot['camera']['lens'],36)

    def test_packed_xyzf_across_transfers(self):
        header = struct.pack('<4I', 0xffffffff,8,1,0) + bytes(8192)
        transfer = lambda block: struct.pack('<BBI',0,1,len(block))+block
        tag = struct.pack('<QQ',1 | (3<<60),0x412)
        st = struct.pack('<4f',.01,.02,.1,0)
        xyz = struct.pack('<4I',32,48,0,0)
        dump = header+transfer(tag+st)+transfer(bytes(16)+xyz)+b'\x01\x00'
        np.testing.assert_allclose(list(vertices(dump)), [[2,3,10,.1,.8]], rtol=1e-6)


if __name__ == '__main__': unittest.main()
