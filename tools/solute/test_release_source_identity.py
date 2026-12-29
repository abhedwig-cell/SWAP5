import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'app/hybrid_water'))
from source_identity import source_commit


class SourceIdentity(unittest.TestCase):
    def test_exact_package_and_tamper(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);(root/'source.f90').write_bytes(b'original')
            r=dict(source_commit='a'*40,files={'source.f90':hashlib.sha256(b'original').hexdigest()})
            (root/'RELEASE_MANIFEST.json').write_text(json.dumps(r))
            self.assertEqual(source_commit(root),'a'*40)
            (root/'source.f90').write_bytes(b'changed')
            with self.assertRaises(ValueError):source_commit(root)

    def test_escape_and_missing_identity(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            for name in ('../outside','C:/outside','/outside','folder\\outside'):
                (root/'RELEASE_MANIFEST.json').write_text(json.dumps(dict(source_commit='a'*40,files={name:'0'*64})))
                with self.assertRaises(ValueError):source_commit(root)
            (root/'RELEASE_MANIFEST.json').write_text(json.dumps(dict(source_commit='UNKNOWN',files={})))
            with self.assertRaises(ValueError):source_commit(root)

    def test_checkout_identity(self):
        import subprocess
        root=Path(__file__).resolve().parents[2]
        self.assertEqual(source_commit(root),subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip())


if __name__=='__main__':unittest.main()
