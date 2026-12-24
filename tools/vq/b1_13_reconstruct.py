#!/usr/bin/env python3
"""Reconstruct B1.13 via the qualified B1.12 predecessor, retaining historical pins."""
from pathlib import Path
import argparse, importlib.util, json
ROOT = Path(__file__).resolve().parents[2]

def helper():
    p = ROOT/'reference/swap-4.3.1/patches/SWAP-020/apply_and_verify.py'
    s = importlib.util.spec_from_file_location('swap020_apply',p)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m

def prior():
    p = ROOT/'tools/vq/b1_12_reconstruct.py'
    s = importlib.util.spec_from_file_location('b112_reconstruct',p)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m

def finish(output_dir, result):
    h = helper()
    h.require(result['qualified_reconstruction'] and result['source_tree']['manifest_sha256'] == h.PREDECESSOR_MANIFEST, 'B1.12 reconstruction rejected')
    targets = h.apply_tree(output_dir)
    return {'snapshot':'B1.13','qualified_reconstruction':True,'route':result['route'],'predecessor':'B1.12','patch':'SWAP-020','targets':targets,'source_tree':{'member_count':63,'bytes':1887091,'manifest_sha256':h.SOURCE_MANIFEST},'B0_full_archive_replay_this_run':result['B0_full_archive_replay_this_run']}

def reconstruct(archive, output_dir):
    helper().verify_b0(archive)
    return finish(output_dir,prior().reconstruct(Path(archive),Path(output_dir)))

def from_authority(output_dir):
    return finish(output_dir,prior().from_authority(Path(output_dir)))

def main():
    p = argparse.ArgumentParser()
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument('--archive',type=Path)
    g.add_argument('--qualified-b111-authority',action='store_true')
    p.add_argument('--output-dir',type=Path,required=True)
    a = p.parse_args()
    print(json.dumps(reconstruct(a.archive,a.output_dir) if a.archive else from_authority(a.output_dir),indent=2))

if __name__ == '__main__':
    main()
