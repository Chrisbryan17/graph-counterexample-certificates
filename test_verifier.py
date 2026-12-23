import unittest,json,tempfile
from pathlib import Path
from unittest.mock import patch
import verify
class CertificateTests(unittest.TestCase):
    def test_exact_original_certificates(self):
        verify.verify_independent_domination();verify.verify_zombie_damage()
    def test_complete_graph_capture(self):
        adj=[set(range(3))-{i} for i in range(3)]
        self.assertEqual(verify.start_wins(adj,1,False),[False]*3)
        self.assertEqual(verify.start_wins(adj,1,True),[False]*3)
    def test_cycle_zombie_visits_all(self):
        adj=[{(i-1)%5,(i+1)%5} for i in range(5)]
        self.assertEqual(verify.start_wins(adj,5,True),[True]*5)
    def test_bad_edges_rejected(self):
        d=json.loads((verify.DATA/'theo-conjecture-22.json').read_text())
        for edges in [d['edges']+[d['edges'][0]],[[0,9]],[[1,0]],[]]:
            with tempfile.TemporaryDirectory() as tmp:
                (Path(tmp)/'bad.json').write_text(json.dumps({'vertices':9,'edges':edges}))
                with patch.object(verify,'DATA',Path(tmp)):
                    with self.assertRaises(AssertionError):verify.load_graph('bad.json')
    def test_certificate_mutation_rejected(self):
        a=json.loads((verify.DATA/'txgraffiti-42.json').read_text())
        a['matching']=a['matching'][:-1]
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp)/'txgraffiti-42.json').write_text(json.dumps(a))
            with patch.object(verify,'DATA',Path(tmp)):
                with self.assertRaises(AssertionError):verify.verify_independent_domination()
if __name__=='__main__':unittest.main()
