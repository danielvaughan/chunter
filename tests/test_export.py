"""d24.pt is Chunter as it was when it finished learning. Turned into whole numbers again, does it make the same tape?"""

import hashlib
import os
import subprocess
import sys

import pytest

from chunter import build, paths


@pytest.mark.slow
def test_the_student_makes_the_same_tape(tmp_path):
    pytest.importorskip("torch", reason="it needs PyTorch")
    env = {**os.environ, "DEV": "cpu", "PYTHONPATH": str(paths.ROOT / "python")}
    numbers = tmp_path / "again.npz"
    command = [sys.executable, "-m", "chunter.training.export", str(paths.ROOT / "model" / "d24.pt"), str(numbers)]
    subprocess.run(command, check=True, env=env, cwd=tmp_path)
    assert hashlib.sha256(build.build(numbers, tmp_path).read_bytes()).hexdigest() == build.SHA256
