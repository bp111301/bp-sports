"""Verify exact implementation-baseline bytes without changing any artifacts."""
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
manifest=json.loads(Path(__file__).with_name('BASELINE_HASHES.json').read_text())
changed=[]
for relative,expected in manifest['files'].items():
    path=ROOT/relative
    actual=hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else None
    if actual!=expected['sha256']:changed.append(relative)
print(json.dumps({'base_commit':manifest['base_commit'],'checked_files':len(manifest['files']),
                  'changed_files':changed,'preserved':not changed},indent=2))
raise SystemExit(bool(changed))
