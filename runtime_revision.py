"""Read-only build evidence; excludes data, credentials and model artifacts."""
from functools import lru_cache
import hashlib
import platform
from importlib.metadata import version,PackageNotFoundError
from pathlib import Path
import subprocess

ROOT=Path(__file__).resolve().parent

@lru_cache(maxsize=1)
def runtime_revision():
    digest=hashlib.sha256();files=[]
    for path in sorted(ROOT.glob('*.py'),key=lambda p:p.name):
        if not path.is_file():continue
        digest.update(path.name.encode()+b'\0'+path.read_bytes()+b'\0')
        files.append(path.name)
    commit=None
    try:
        result=subprocess.run(['git','rev-parse','HEAD'],cwd=ROOT,text=True,capture_output=True,timeout=2,check=True)
        value=result.stdout.strip()
        if len(value)==40 and all(c in '0123456789abcdef' for c in value):commit=value
    except (OSError,subprocess.SubprocessError):pass
    packages={}
    for package in ('streamlit','pandas'):
        try:packages[package]=version(package)
        except PackageNotFoundError:packages[package]='unavailable'
    return {'application_source_sha256':digest.hexdigest(),'git_commit':commit,'source_files':files,
            'python':platform.python_version(),'packages':packages}
