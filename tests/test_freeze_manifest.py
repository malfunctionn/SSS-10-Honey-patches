"""Integration coverage for a later committed freeze declaration."""
import argparse
from pathlib import Path
import subprocess

import pytest

from experiments import _common


@pytest.fixture
def frozen_repo(tmp_path, monkeypatch):
    def git(*args):
        return subprocess.check_output(['git', *args], cwd=tmp_path, text=True, stderr=subprocess.DEVNULL).strip()
    git('init', '-q')
    git('config', 'user.name', 'test')
    git('config', 'user.email', 'test@example.invalid')
    for name in ('e1_redaction.py','e2_pool.py','e3_latency.py','e4_recycle.py'):
        p=tmp_path/'experiments'/name;p.parent.mkdir(exist_ok=True);p.write_text('# fixture\n',encoding='utf-8')
    docs=tmp_path/'docs/week14';docs.mkdir(parents=True)
    (docs/'PROTOCOL.md').write_text('predeclared protocol\n',encoding='utf-8')
    (docs/'FREEZE.md').write_text('STATUS: WAITING\n',encoding='utf-8')
    git('add','.');git('commit','-qm','measurement code')
    code=git('rev-parse','HEAD')
    (docs/'FREEZE.md').write_text('STATUS: READY\nCOMMIT: '+code+'\nPROTOCOL_COMMIT: '+code+'\n',encoding='utf-8')
    git('add','.');git('commit','-qm','later freeze declaration')
    declaration=git('rev-parse','HEAD')
    git('update-ref','refs/remotes/origin/main',declaration)
    git('checkout','--detach','-q',code)
    monkeypatch.setattr(_common,'ROOT',tmp_path)
    return tmp_path, code, declaration, git


def args(path,experiment='E3'):
    return argparse.Namespace(out=str(path/'out'),phase='main',warmup=3,n=30,repeat=3)


def test_exact_code_checkout_uses_later_committed_freeze(frozen_repo):
    root,code,declaration,git=frozen_repo
    assert 'WAITING' in (root/'docs/week14/FREEZE.md').read_text(encoding='utf-8')
    output,metadata=_common.prepare('E3',args(root))
    assert metadata['commit']==code
    assert metadata['protocol_commit']==code
    assert metadata['freeze_manifest_commit']==declaration
    assert metadata['freeze_manifest_ref']=='origin/main'
    assert not metadata['dirty']


def test_modified_code_is_rejected(frozen_repo):
    root,*_=frozen_repo
    (root/'experiments/e3_latency.py').write_text('# changed\n',encoding='utf-8')
    with pytest.raises(ValueError,match='clean checkout'):
        _common.prepare('E3',args(root))


def test_wrong_code_commit_is_rejected(frozen_repo):
    root,code,declaration,git=frozen_repo
    git('checkout','--detach','-q',declaration)
    with pytest.raises(ValueError,match='exact frozen'):
        _common.prepare('E3',args(root))


def test_wrong_protocol_is_rejected(frozen_repo):
    root,code,declaration,git=frozen_repo
    git('checkout','--detach','-q',declaration)
    path=root/'docs/week14/FREEZE.md'
    path.write_text(path.read_text(encoding='utf-8').replace('PROTOCOL_COMMIT: '+code,'PROTOCOL_COMMIT: '+'b'*40),encoding='utf-8')
    git('add','.');git('commit','-qm','wrong protocol')
    git('update-ref','refs/remotes/origin/main',git('rev-parse','HEAD'))
    git('checkout','--detach','-q',code)
    with pytest.raises(ValueError,match='protocol hash'):
        _common.prepare('E3',args(root))


def test_wrong_repeat_is_rejected(frozen_repo):
    root,*_=frozen_repo
    options=args(root);options.repeat=1
    with pytest.raises(ValueError,match='repeat 3'):
        _common.prepare('E2',options)
