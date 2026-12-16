"""Run explicitly requested research in a disposable copy, publishing immutable runs.

This isolates legacy scripts which write fixed results/model paths. It never copies
those writes back into the source checkout. No model is promoted by this runner.
"""
import argparse
import hashlib
import importlib.metadata
import json
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone


def hashes(root, patterns):
    return {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
            for pattern in patterns for p in sorted(root.glob(pattern)) if p.is_file()}


def run(root, output, run_id, command, model_id, train_range, eval_range):
    root, output = Path(root).resolve(), Path(output).resolve()
    if not run_id or any(c not in 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_' for c in run_id):
        raise ValueError('Run identifier must contain only letters, numbers, dash or underscore')
    if output == root or root in output.parents and (output.relative_to(root).parts[0] in {"model", "research", "data"}):
        raise ValueError("Research output must be outside protected data, model and research trees")
    destination = output / run_id
    if destination.exists():
        raise FileExistsError('Published research run already exists: ' + str(destination))
    protected = hashes(root, ['model/**/*', 'research/**/results/**/*'])
    inputs = hashes(root, ['data/**/*'])
    with tempfile.TemporaryDirectory(prefix='bp-research-') as temporary:
        scratch = Path(temporary) / 'checkout'
        shutil.copytree(root, scratch, ignore=shutil.ignore_patterns('.git', '__pycache__', '.pytest_cache', 'versioned_runs', '.venv'))
        subprocess.run(command, cwd=scratch, check=True)
        if hashes(root, ['model/**/*', 'research/**/results/**/*']) != protected:
            raise RuntimeError('Source historical outputs or models changed during run')
        results = hashes(scratch, ['research/**/results/**/*'])
        runtime = sorted({distribution.metadata['Name']: distribution.version
                          for distribution in importlib.metadata.distributions()
                          if distribution.metadata.get('Name')}.items())
        manifest = {'schema_version': 1, 'run_id': run_id, 'model_id': model_id,
                    'training_date_range': train_range, 'evaluation_date_range': eval_range,
                    'created_at_utc': datetime.now(timezone.utc).isoformat(),
                    'source_revision': subprocess.check_output(['git', '-C', str(root), 'rev-parse', 'HEAD'], text=True).strip(),
                    'source_code_sha256': hashes(root, ['pipeline/*.py', 'research/**/*.py']),
                    'command': command, 'python': platform.python_version(), 'dependencies': runtime,
                    'source_data_sha256': inputs, 'original_protected_sha256': protected,
                    'output_sha256': results}
        output.mkdir(parents=True, exist_ok=True)
        staging = Path(tempfile.mkdtemp(prefix='.unpublished-', dir=output))
        try:
            for relative in results:
                target = staging / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(scratch / relative, target)
            (staging / 'manifest.json').write_text(json.dumps(manifest, indent=2, sort_keys=True) + '\n')
            # mkdir is an exclusive reservation: concurrent identical run IDs fail.
            destination.mkdir()
            for child in staging.iterdir():
                shutil.move(str(child), destination / child.name)
        finally:
            shutil.rmtree(staging, ignore_errors=True)
    return destination


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', default='.')
    parser.add_argument('--output', default='versioned_runs')
    parser.add_argument('--run-id', required=True)
    parser.add_argument('--model-id', required=True)
    parser.add_argument('--train-range', required=True)
    parser.add_argument('--eval-range', required=True)
    parser.add_argument('command', nargs=argparse.REMAINDER)
    args = parser.parse_args()
    command = args.command[1:] if args.command[:1] == ['--'] else args.command
    if not command: parser.error('An explicit research command is required')
    print(run(args.root, args.output, args.run_id, command, args.model_id, args.train_range, args.eval_range))

if __name__ == '__main__': main()
