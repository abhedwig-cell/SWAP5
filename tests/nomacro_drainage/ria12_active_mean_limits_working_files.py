"""Read genuine current working-file metadata once per actual directory.

No filesystem project, Git namespace, attributes or EOL statistics is supplied
by this reader. The owning source guard still hashes every observed regular
file against its actual index and checks the real Git attributes separately.
Only actual skip-worktree entries may inherit an observed absent file.
"""
import os,stat
from pathlib import Path,PurePosixPath


def observe(root,tracked):
    root=Path(root);tree=dict(children={},path=None);result={};scans=0;observations=0
    for path in tracked:
        parts=PurePosixPath(path);assert not parts.is_absolute() and '..' not in parts.parts
        node=tree
        for part in parts.parts:
            assert node['path'] is None
            node=node['children'].setdefault(part,dict(children={},path=None))
        assert node['path'] is None and not node['children'];node['path']=path
    def absent(node):
        if node['path'] is not None:
            path=node['path'];assert tracked[path][0]=='S','Missing materialized scientific dependency: '+path
            assert path not in result;result[path]=False
        else:
            for child in node['children'].values():absent(child)
    def walk(directory,node):
        nonlocal scans,observations
        wanted={os.path.normcase(name):name for name in node['children']}
        assert len(wanted)==len(node['children']),'Ambiguous actual filesystem spelling'
        actual={}
        with os.scandir(directory) as entries:
            scans+=1
            for entry in entries:
                key=os.path.normcase(entry.name)
                if key not in wanted:continue
                assert key not in actual,'Ambiguous observed directory entry'
                info=entry.stat(follow_symlinks=False);observations+=1
                assert not stat.S_ISLNK(info.st_mode) and not getattr(info,'st_file_attributes',0)&0x400,'Reparse scientific dependency: '+entry.path
                actual[key]=(entry.path,info.st_mode)
        for key,name in wanted.items():
            child=node['children'][name]
            if key not in actual:absent(child);continue
            path,mode=actual[key]
            if child['path'] is None:
                assert stat.S_ISDIR(mode),'Non-directory scientific dependency: '+path
                walk(path,child)
            else:
                assert stat.S_ISREG(mode),'Nonregular scientific dependency: '+path
                assert child['path'] not in result;result[child['path']]=True
    info=root.stat(follow_symlinks=False)
    assert stat.S_ISDIR(info.st_mode) and not stat.S_ISLNK(info.st_mode) and not getattr(info,'st_file_attributes',0)&0x400
    walk(root,tree);assert set(result)==set(tracked)
    return result,dict(actual_directory_scans=scans,actual_cached_metadata_entries=observations,materialized_regular_files=sum(result.values()),observed_absent_skip_worktree_files=len(result)-sum(result.values()),actual_metadata_read_from_current_filesystem=True,filesystem_or_source_namespace_projected=False)
