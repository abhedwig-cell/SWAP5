"""Regression for distinct actual Windows and Linux controller source bytes."""
import hashlib,unittest
from implicit_tabular_verify import controller_payload_identity


class SourceBytes(unittest.TestCase):
    def setUp(self):
        self.git=b'first\nsecond\n'
        self.windows=self.git.replace(b'\n',b'\r\n')
        self.blob=hashlib.sha1(b'blob '+str(len(self.git)).encode()+b'\0'+self.git).hexdigest()

    def test_original_raw_digest_survives_both_declared_checkout_endings(self):
        for current in (self.git,self.windows):
            q=controller_payload_identity(self.windows,self.blob,self.git,current)
            self.assertEqual(q['original_raw_sha256'],hashlib.sha256(self.windows).hexdigest())
            self.assertEqual(q['current_working_sha256'],hashlib.sha256(current).hexdigest())
            self.assertFalse(q['original_raw_bytes_normalized_or_relabelled'])

    def test_changed_original_git_or_checkout_body_is_refused(self):
        cases=[(self.windows+b'foreign',self.git,self.git),
               (self.windows,self.git+b'foreign',self.git),
               (self.windows,self.git,self.git+b'foreign'),
               (self.windows,self.git,b'first\r\nsecond\n'),
               (self.windows,self.git,b'first\rsecond\n')]
        for original,git,working in cases:
            with self.subTest(working=working),self.assertRaises(AssertionError):
                controller_payload_identity(original,self.blob,git,working)


if __name__=='__main__':unittest.main()
