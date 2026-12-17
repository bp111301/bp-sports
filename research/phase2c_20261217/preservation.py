"""Read-only preservation checks and isolated regression setup for Phase 2C.

Fetch the six production refs explicitly before snapshotting. No checkout, reset,
forecast, grading, or source download occurs. Existing evidence is never replaced.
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
PARENT = '61938685bc7c41e6964d2322de85dbae380551db'
PHASE2A = '7b852356ad21043e5723dc4c62149c835c7aa8fa'
EVIDENCE = ROOT / 'reports/bp_sports_2_0_phase2c/evidence/preservation'


def digest(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def git(*args: str) -> bytes:
    return subprocess.check_output(['git', *args], cwd=ROOT)


def load_guard():
    path = ROOT / 'reports/bp_sports_2_0_implementation/deployment_evidence/preservation/verify_rollout.py'
    spec = importlib.util.spec_from_file_location('phase2c_inherited_preservation_guard', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def inherited_check() -> dict:
    """Compare all inherited paths, including unstaged edits, without touching files."""
    inherited = set(git('ls-tree', '-r', '--name-only', PARENT).decode().splitlines())
    raw = git('diff', '--name-only', '-z', PARENT, '--').decode().split('\0')
    changed = sorted(inherited.intersection(raw))
    prior2a = json.loads((ROOT / 'reports/bp_sports_2_0_phase2b/evidence/phase2a_preservation_baseline_v2.json').read_text())
    phase2b_additions = set(git('diff', '--name-only', '--diff-filter=A', PHASE2A, PARENT).decode().splitlines())
    return {'parent': PARENT, 'original_tracked_files': len(inherited),
            'phase2a_artifact_test_entries': prior2a['file_count'],
            'phase2b_added_paths': len(phase2b_additions),
            'changed_original_files': changed, 'passed': not changed,
            'policy': 'Git byte comparison against every inherited path, including current index/worktree. New Phase 2C paths permitted; inherited modifications/deletions are not.'}


def snapshot(mode: str, output: Path) -> dict:
    if output.exists():
        raise FileExistsError('choose a new evidence path; prior snapshots are immutable')
    guard = load_guard()
    current = guard.snapshot()
    phase2b = json.loads((ROOT / 'reports/bp_sports_2_0_phase2b/evidence/production_closing_preservation.json').read_text())['snapshot']
    original2a = json.loads((ROOT / 'reports/bp_sports_2_0_phase2/evidence/preservation_baseline.json').read_text())
    comparison = guard.compare(phase2b, current)
    oldest_comparison = guard.compare(original2a, current)
    local = inherited_check()
    result = {'mode': mode, 'captured_at_utc': datetime.now(timezone.utc).isoformat(),
              'fresh_remote_fetch_required': True, 'snapshot': current,
              'phase2b_comparison': comparison, 'phase2a_comparison': oldest_comparison,
              'inherited_tree': local,
              'passed': comparison['passed'] and oldest_comparison['passed'] and local['passed'],
              'limitations': 'Ref freshness requires the documented explicit fetch immediately before this invocation. Legitimate append-only forecasts and allowed grading fields are distinguished by the inherited preservation rules; historical immutable prediction fields are protected.'}
    if mode == 'closing':
        baseline = EVIDENCE / 'baseline_v1.json'
        initial = json.loads(baseline.read_text())['snapshot']
        result['phase2c_interval_comparison'] = guard.compare(initial, current)
        result['passed'] = result['passed'] and result['phase2c_interval_comparison']['passed']
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open('x') as f:
        json.dump(result, f, indent=2)
        f.write('\n')
    return result


def prepare_regression(destination: Path) -> dict:
    """Copy current source into a NEW scratch tree; restore only archived fixtures."""
    destination = destination.resolve()
    if destination == ROOT or ROOT in destination.parents or destination.exists():
        raise ValueError('regression scratch must be a new directory outside this checkout')
    shutil.copytree(ROOT, destination, ignore=shutil.ignore_patterns('.git', '__pycache__', '.pytest_cache'))
    parts = sorted((destination / 'model/v4').glob('bundle.part.*'))
    if not parts:
        raise FileNotFoundError('frozen V4 bundle parts unavailable')
    bundle = base64.b64decode(b''.join(p.read_bytes() for p in parts))
    bundle_path = destination / 'model/v4/frozen_bundle.joblib'
    if bundle_path.exists() and bundle_path.read_bytes() != bundle:
        raise ValueError('scratch bundle disagrees with inherited fragments')
    bundle_path.write_bytes(bundle)
    receipts = []
    for sport in ['cfb', 'nhl']:
        source = destination / f'research/confidence_20261028/results/{sport}/results.json'
        target = destination / f'runtime/confidence_20261028/{sport}/results.json'
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        receipts.append({'source': str(source.relative_to(destination)), 'scratch_target': str(target), 'sha256': digest(source.read_bytes())})
    python = '/tmp/bp-audit-venv/bin/python'
    return {'scratch': str(destination), 'bundle_sha256': digest(bundle), 'legacy_fixture_copies': receipts,
            'source_file_hashes': {str(p.relative_to(ROOT)): digest(p.read_bytes()) for p in sorted((ROOT / 'research/phase2c_20261217').rglob('*.py'))},
            'commands': [f'{python} -m pytest -q tests/',
                         f'{python} -m pytest -q research/confidence_20261028/test_calibration.py research/confidence_projection_20261028/test_projection.py research/confidence_projection_20261028/test_final_bundle.py research/confidence_shadow_20261029/test_events.py research/confidence_shadow_20261029/test_collector.py research/confidence_shadow_20261029/test_frozen_history.py research/confidence_shadow_20261029/test_official_counts.py research/confidence_shadow_20261029/test_nhl_stats.py'],
            'note': 'Run commands with cwd=scratch and numeric thread environment variables=1. This helper executes no tests and generates no forecasts/evaluations.'}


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
            json.dump(result, f, indent=2)
            f.write('\n')
        print(json.dumps(result, indent=2))
    else:
        output = args.output or EVIDENCE / f'{args.mode}_v1.json'
        result = snapshot(args.mode, output)
        print(json.dumps({'output': str(output), 'passed': result['passed'], 'captured_at': result['captured_at_utc'], 'refs': {b: r['ref'] for b, r in result['snapshot']['branches'].items()}, 'frozen_entries': result['phase2b_comparison']['frozen_artifacts_checked'], 'ledger_paths': len(result['phase2b_comparison']['ledger_checks']), 'inherited_tree': result['inherited_tree']}, indent=2))
        if not result['passed']:
            raise SystemExit(1)


if __name__ == '__main__':
    main()
