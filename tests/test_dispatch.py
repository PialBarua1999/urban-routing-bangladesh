import json
import unittest
from pathlib import Path
from routing.engine import simulate
from routing.world import Roads,make_world
from verify_results import check

C=json.loads((Path(__file__).resolve().parents[1]/"configs/study.json").read_text())


class DispatchTests(unittest.TestCase):
    def test_networks_connected_and_reproducible(self):
        for k in C["topologies"]:
            w=make_world(k,"mixed",101,"reference")
            self.assertEqual(w, make_world(k,"mixed",101,"reference"))
            self.assertEqual(len(Roads(w).paths(w["depot"],0,False)),len(w["xy"])-1)

    def test_later_arrivals_cannot_change_departed_manifest(self):
        w=make_world("radial","dense",107,"reference")
        _,tours=simulate(w,"rolling",C)
        w["orders"]=[o for o in w["orders"] if o["release"]==0]
        _,early=simulate(w,"rolling",C)
        self.assertEqual([r for r in tours if r["depart"]==0],[r for r in early if r["depart"]==0])

    def test_missing_observation_preserves_physical_closure(self):
        w=make_world("grid","mixed",101,"reference")
        w["states"][0][0]=[1,True,True]
        w["states"][1][0]=[1,False,False]
        roads=Roads(w)
        self.assertAlmostEqual(roads.traverse(0,0)-roads.estimate(0,0),12)

    def test_overweight_order_stays_unserved(self):
        w=make_world("grid","mixed",100,"reference")
        w["orders"][0]["demand"]=1000
        m,tours=simulate(w,"rolling",C)
        self.assertGreaterEqual(m["unserved"],1)
        self.assertFalse(any(s[0]==0 for t in tours for s in t["stops"]))
        check(w,tours)
