"""Run from the repository root: python3 examples/demo.py."""

from pathlib import Path
import subprocess
import sys
import tempfile


repo = Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory(prefix="doclink-demo-") as temporary:
    root = Path(temporary)
    (root / "README.md").write_text(
        '# Demo\n\n[정상](guide.md)\n[오타](guied.md)\n', encoding="utf-8")
    (root / "guide.md").write_text("# Guide\n", encoding="utf-8")
    print("1. 오타가 있는 링크 검사 (예상 종료 코드: 1)", flush=True)
    broken = subprocess.run([sys.executable, "-m", "doclink_local", str(root), "--lang", "ko"], cwd=repo)
    (root / "README.md").write_text('# Demo\n\n[정상](guide.md)\n[수정](guide.md)\n', encoding="utf-8")
    print("\n2. 오타 수정 후 다시 검사 (예상 종료 코드: 0)", flush=True)
    fixed = subprocess.run([sys.executable, "-m", "doclink_local", str(root), "--lang", "ko"], cwd=repo)
    if (broken.returncode, fixed.returncode) != (1, 0):
        raise SystemExit("Demo did not produce the expected results")
