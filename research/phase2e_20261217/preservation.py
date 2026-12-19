"""Read-only Phase 2E preservation and isolated regression preparation.

Fetch the six named production refs immediately before baseline/closing. No
checkout, reset, source acquisition, forecast or grading operation is performed.
"""
from __future__ import annotations
import argparse
import base64
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[2]
PARENT = '3bca589259854922d6bf570a9f0d39e2161ac3ca'
PHASE2C = '45258e61c4a172b9118dab2e58504fb17fa087f9'
PHASE2B = '61938685bc7c41e6964d2322de85dbae380551db'
PHASE2A = '7b852356ad21043e5723dc4c62149c835c7aa8fa'
EVIDENCE = ROOT / 'reports/bp_sports_2_0_phase2e/evidence/preservation'


def sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def file_sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def git(*args: str) -> bytes:
    return subprocess.check_output(['git', *args], cwd=ROOT)


def load_guard():
    path = ROOT / 'reports/bp_sports_2_0_implementation/deployment_evidence/preservation/verify_rollout.py'
    spec = importlib.util.spec_from_file_location('phase2e_inherited_preservation_guard', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def inherited_check() -> dict:
    """Check every inherited path against its exact Git tree, including unstaged edits."""
    inherited = set(git('ls-tree', '-r', '--name-only', PARENT).decode().splitlines())
    changed = sorted(inherited.intersection(git('diff', '--name-only', '-z', PARENT, '--').decode().split('\0')))
    phase2a = json.loads((ROOT / 'reports/bp_sports_2_0_phase2b/evidence/phase2a_preservation_baseline_v2.json').read_text())
    phase2b = set(git('diff', '--name-only', '--diff-filter=A', PHASE2A, PHASE2B).decode().splitlines())
    phase2c = set(git('diff', '--name-only', '--diff-filter=A', PHASE2B, PHASE2C).decode().splitlines())
    phase2d = set(git('diff', '--name-only', '--diff-filter=A', PHASE2C, PARENT).decode().splitlines())
    return {'parent': PARENT, 'original_tracked_files': len(inherited),
            'phase2a_artifact_test_entries': phase2a['file_count'],
            'phase2b_added_paths': len(phase2b), 'phase2c_added_paths': len(phase2c), 'phase2d_added_paths': len(phase2d),
            'changed_original_files': changed, 'passed': not changed,
            'policy': 'Byte comparison against every inherited tracked file. New Phase 2E paths allowed; no inherited modification/deletion.'}


def verify_inherited_artifacts() -> dict:
    """Verify the prior published packet, all cataloged artifacts and declared inputs."""
    checks = []
    errors = []
    cache = {}
    def check(path, expected, origin):
        p = Path(path)
        p = p if p.is_absolute() else ROOT / p
        try:
            key = str(p)
            if key not in cache:
                cache[key] = file_sha(p)
            if cache[key] != expected:
                raise ValueError('SHA256 mismatch')
            checks.append({'origin': origin, 'path': key, 'sha256': expected})
        except Exception as e:
            errors.append({'origin': origin, 'path': str(p), 'error': str(e)})
    base = ROOT / 'reports/bp_sports_2_0_phase2c/evidence'
    catalog = json.loads((base / 'artifact_catalog.json').read_text())
    for row in catalog['files']:
        check(row['path'], row['sha256'], 'Phase 2C published artifact catalog')
    archive = json.loads((base / 'share_archive_validation.json').read_text())
    check(archive['archive'], archive['sha256'], 'Phase 2C published review ZIP')
    candidates = json.loads((base / 'nhl/v4/candidate_specifications.json').read_text())
    for row in candidates['candidates']:
        check(row['bundle_path'], row['bundle_sha256'], row['candidate_id'])
    local = json.loads((base / 'nhl/v4/local_artifacts.json').read_text())
    for row in local['files']:
        check(row['path'], row['sha256'], 'Phase 2C NHL local model/data manifest')
    prior_integrity = json.loads((base / 'review_integrity_v1.json').read_text())
    for row in prior_integrity['checks']:
        check(row['path'], row['sha256'], 'Phase 2C declared source/feature input hash')
    dbase = ROOT / 'reports/bp_sports_2_0_phase2d/evidence'
    dcatalog = json.loads((dbase / 'artifact_catalog.json').read_text())
    for row in dcatalog['files']:
        check(row['path'], row['sha256'], 'Phase 2D published artifact catalog')
    darchive = json.loads((dbase / 'share_archive_validation.json').read_text())
    check(darchive['archive'], darchive['sha256'], 'Phase 2D published review ZIP')
    dintegrity = json.loads((dbase / 'review_integrity_v1.json').read_text())
    for row in dintegrity['checks']:
        check(row['path'], row['sha256'], 'Phase 2D declared source/input hash')
    return {'passed': not errors, 'phase2d_catalog_artifacts': len(dcatalog['files']), 'catalog_artifacts': len(catalog['files']),
            'nhl_candidate_bundles': len(candidates['candidates']),
            'explicit_references_checked': len(checks), 'unique_files_checked': len(cache),
            'checks': checks, 'errors': errors,
            'scope': 'Only explicit prior catalog/input/model hash declarations; rights, freshness and current inference eligibility are separate gates. No inherited evidence is rewritten.'}


def snapshot(mode: str, output: Path) -> dict:
    if output.exists():
        raise FileExistsError('choose a new snapshot version; evidence cannot be overwritten')
    guard = load_guard()
    current = guard.snapshot()
    old = {
        'phase2a': json.loads((ROOT / 'reports/bp_sports_2_0_phase2/evidence/preservation_baseline.json').read_text()),
        'phase2b': json.loads((ROOT / 'reports/bp_sports_2_0_phase2b/evidence/production_closing_preservation.json').read_text())['snapshot'],
        'phase2c': json.loads((ROOT / 'reports/bp_sports_2_0_phase2c/evidence/preservation/closing_v1.json').read_text())['snapshot'],
        'phase2d': json.loads((ROOT / 'reports/bp_sports_2_0_phase2d/evidence/preservation/closing_v1.json').read_text())['snapshot'],
    }
    comparisons = {name: guard.compare(value, current) for name, value in old.items()}
    tree = inherited_check()
    artifacts = verify_inherited_artifacts()
    result = {'mode': mode, 'captured_at_utc': datetime.now(timezone.utc).isoformat(),
              'snapshot': current, 'comparisons': comparisons, 'inherited_tree': tree,
              'inherited_artifact_verification': artifacts,
              'fresh_remote_fetch_required': True,
              'limitations': 'Ref freshness requires the documented explicit fetch immediately before this invocation. Existing Phase 1 preservation rules protect immutable forecast fields and byte-preserved receipt prefixes while permitting legitimate existing workflow appends and allowed grading fields.',
              'passed': all(r['passed'] for r in comparisons.values()) and tree['passed'] and artifacts['passed']}
    if mode == 'closing':
        baseline = json.loads((EVIDENCE / 'baseline_v1.json').read_text())['snapshot']
        result['phase2e_interval_comparison'] = guard.compare(baseline, current)
        result['passed'] = result['passed'] and result['phase2e_interval_comparison']['passed']
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open('x') as f:
        json.dump(result, f, indent=2, allow_nan=False)
        f.write('\n')
    return result


def prepare_regression(destination: Path) -> dict:
    """Copy into a NEW scratch directory and restore archived fixtures only there."""
    destination = destination.resolve()
    if destination == ROOT or ROOT in destination.parents or destination.exists():
        raise ValueError('scratch must be a new directory outside this checkout')
    shutil.copytree(ROOT, destination, ignore=shutil.ignore_patterns('.git', '__pycache__', '.pytest_cache'))
    parts = sorted((destination / 'model/v4').glob('bundle.part.*'))
    if not parts:
        raise FileNotFoundError('frozen V4 bundle fragments missing')
    bundle = base64.b64decode(b''.join(p.read_bytes() for p in parts))
    target = destination / 'model/v4/frozen_bundle.joblib'
    if target.exists() and target.read_bytes() != bundle:
        raise ValueError('scratch bundle differs from inherited fragments')
    target.write_bytes(bundle)
    receipts = []
    for sport in ['cfb', 'nhl']:
        source = destination / f'research/confidence_20261028/results/{sport}/results.json'
        target = destination / f'runtime/confidence_20261028/{sport}/results.json'
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        receipts.append({'source': str(source.relative_to(destination)), 'scratch_target': str(target), 'sha256': file_sha(source)})
    python = '/tmp/bp-audit-venv/bin/python'
    code = list((ROOT / 'research/phase2e_20261217').rglob('*.py')) + list((ROOT / 'tests').glob('test_phase2e*.py'))
    return {'scratch': str(destination), 'prepared_at_utc': datetime.now(timezone.utc).isoformat(),
            'bundle_sha256': sha(bundle), 'legacy_fixture_copies': receipts,
            'source_file_hashes': {str(p.relative_to(ROOT)): file_sha(p) for p in sorted(code)},
            'commands': [f'{python} -m pytest -q tests/',
                         f'{python} -m pytest -q research/confidence_20261028/test_calibration.py research/confidence_projection_20261028/test_projection.py research/confidence_projection_20261028/test_final_bundle.py research/confidence_shadow_20261029/test_events.py research/confidence_shadow_20261029/test_collector.py research/confidence_shadow_20261029/test_frozen_history.py research/confidence_shadow_20261029/test_official_counts.py research/confidence_shadow_20261029/test_nhl_stats.py'],
            'baseline_main_test_count': 619, 'baseline_legacy_test_count': 46,
            'note': 'Run from scratch with numeric thread environment variables set to one. Preparation runs no tests, models or grading and changes no original artifact.'}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', choices=['baseline', 'closing', 'prepare-regression'])
    parser.add_argument('--output', type=Path)
    parser.add_argument('--scratch', type=Path)
    args = parser.parse_args()
    if args.mode == 'prepare-regression':
        if args.scratch is None or args.output is None:
            parser.error('prepare-regression requires --scratch and --output')
        if args.output.exists():
            raise FileExistsError(args.output)
        result = prepare_regression(args.scratch)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open('x') as f:
            json.dump(result, f, indent=2, allow_nan=False)
            f.write('\n')
        print(json.dumps(result, indent=2))
    else:
        output = args.output or EVIDENCE / f'{args.mode}_v1.json'
        result = snapshot(args.mode, output)
        print(json.dumps({'output': str(output), 'passed': result['passed'], 'captured_at_utc': result['captured_at_utc'], 'refs': {b: row['ref'] for b, row in result['snapshot']['branches'].items()}, 'comparisons': {k: {'passed': v['passed'], 'frozen_entries': v['frozen_artifacts_checked'], 'ledger_paths': len(v['ledger_checks']), 'errors': v['errors']} for k,v in result['comparisons'].items()}, 'inherited_tree': result['inherited_tree'], 'inherited_artifact_verification': {k: v for k,v in result['inherited_artifact_verification'].items() if k not in ['checks']}}, indent=2))
        if not result['passed']:
            raise SystemExit(1)


if __name__ == '__main__':
    main()
