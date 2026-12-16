import json
import subprocess
import sys
from pathlib import Path
import pytest
from pipeline.versioned_research import run


def test_rerun_preserves_original_outputs(tmp_path):
    source = tmp_path / 'source'
    source.mkdir()
    subprocess.run(['git', 'init', str(source)], check=True, capture_output=True)
    subprocess.run(['git', '-C', str(source), '-c', 'user.name=Test', '-c', 'user.email=test@example.invalid', 'commit', '--allow-empty', '-m', 'fixture'], check=True, capture_output=True)
    result = source / 'research/nhl/results/evaluation.json'
    result.parent.mkdir(parents=True)
    result.write_text('{"accuracy":0.61}')
    output = tmp_path / 'runs'
    command = [sys.executable, '-c', "from pathlib import Path; Path('research/nhl/results/evaluation.json').write_text('new experiment')"]
    for run_id in ['first', 'second']:
        published = run(source, output, run_id, command, 'fixture-v1', '2018/2024', '2025/2026')
        assert result.read_text() == '{"accuracy":0.61}'
        assert (published / 'research/nhl/results/evaluation.json').read_text() == 'new experiment'
        manifest = json.loads((published / 'manifest.json').read_text())
        assert manifest['model_id'] == 'fixture-v1'
        assert manifest['original_protected_sha256']
    before = (output / 'first/manifest.json').read_bytes()
    with pytest.raises(FileExistsError):
        run(source, output, 'first', command, 'fixture-v1', '2018/2024', '2025/2026')
    assert (output / 'first/manifest.json').read_bytes() == before


def test_invalid_run_id(tmp_path):
    with pytest.raises(ValueError):
        run(tmp_path, tmp_path/'runs', '../old', ['false'], 'v1', 'x', 'y')


def test_rejects_protected_output(tmp_path):
    with pytest.raises(ValueError):
        run(tmp_path, tmp_path/'research/nhl/results', 'new', ['false'], 'v1', 'x', 'y')


def test_publishing_guard_rejects_existing_run_edits(tmp_path):
    script = Path(__file__).resolve().parents[1] / 'pipeline/verify_preservation.py'
    subprocess.run(['git', 'init', str(tmp_path)], check=True, capture_output=True)
    output = tmp_path / 'versioned_runs/first/manifest.json'
    output.parent.mkdir(parents=True)
    output.write_text('{}')
    subprocess.run(['git', '-C', str(tmp_path), 'add', '.'], check=True)
    subprocess.run(['git', '-C', str(tmp_path), '-c', 'user.name=Test', '-c', 'user.email=test@example.invalid', 'commit', '-m', 'published'], check=True, capture_output=True)
    output.write_text('{"changed":true}')
    result = subprocess.run([sys.executable, str(script)], cwd=tmp_path, capture_output=True, text=True)
    assert result.returncode != 0
    assert 'Published versioned research output changed' in result.stderr
