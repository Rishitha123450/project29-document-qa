import unittest
import numpy as np
from app import create
from inference import decode

class Checks(unittest.TestCase):
    def setUp(self):
        self.client=create(lambda t,q: self.fail("unexpected prediction")).test_client()
    def test_form(self):
        self.assertIn(b'Find answer',self.client.get('/').data)
    def test_blank(self):
        for t,q in [(' ','when'),('abc',''),('','')]:
            r=self.client.post('/',data=dict(document=t,question=q))
            self.assertEqual(r.status_code,400)
            self.assertIn(b'Enter both a document and a question.',r.data)
    def test_limits(self):
        for t,q in [('x'*12001,'who'),('x','?'*501)]:
            self.assertEqual(self.client.post('/',data=dict(document=t,question=q)).status_code,400)
    def test_escape(self):
        r=self.client.post('/',data=dict(document='<script>'))
        self.assertIn(b'&lt;script&gt;',r.data)
    def test_decode(self):
        off=np.array([[-1,-1],[-1,-1],[0,3],[4,8]])
        v=np.array([1,88,2,4])
        w=(v,v,off)
        self.assertEqual(decode('red blue',[w],-6)['answer'],'blue')
        self.assertEqual(decode('red blue',[w],-7)['answer'],'')
        self.assertEqual(decode('red blue',[w],-6)['confidence'],.5)
        self.assertIsNone(decode('red blue',[(v,v,np.full_like(off,-1))],0)['confidence'])
    def test_merge(self):
        v=np.array([4,5])
        w=np.array([0,1])
        a=(v,v,np.array([[-1,-1],[4,8]]))
        b=(w,w,np.array([[-1,-1],[0,3]]))
        r=decode('red blue',[b,a],-3)
        self.assertEqual((r['answer'],r['margin']),('blue',-10))
        c=create(lambda t,q:r.copy()).test_client()
        self.assertIn(b'<mark>blue</mark>',c.post('/',data=dict(document='red blue',question='colour?')).data)
if __name__=='__main__':
    unittest.main()