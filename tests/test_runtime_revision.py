import hashlib
from pathlib import Path
from unittest.mock import patch
import runtime_revision as revision


def test_fingerprint_proves_source_without_data_or_git_access(tmp_path):
    (tmp_path/'app.py').write_text('source v1')
    (tmp_path/'data.json').write_text('saved forecast')
    with patch.object(revision,'ROOT',tmp_path),patch.object(revision.subprocess,'run',side_effect=OSError('no git metadata')):
        revision.runtime_revision.cache_clear()
        result=revision.runtime_revision()
        assert result['git_commit'] is None
        assert result['application_source_sha256']==hashlib.sha256(b'app.py\0source v1\0').hexdigest()
        (tmp_path/'data.json').write_text('new legitimate final')
        revision.runtime_revision.cache_clear()
        assert revision.runtime_revision()['application_source_sha256']==result['application_source_sha256']
        (tmp_path/'app.py').write_text('source v2')
        revision.runtime_revision.cache_clear()
        assert revision.runtime_revision()['application_source_sha256']!=result['application_source_sha256']
    revision.runtime_revision.cache_clear()
