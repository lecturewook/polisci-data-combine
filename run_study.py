"""연구 ZIP과 함께 받은 명세를 같은 폴더에서 수집·검증·가져오기 한다."""
import argparse
import hashlib
import os
import subprocess
import sys
import venv
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--spec", type=Path, default=ROOT / "studies/my/study.json", help="연구명세 파일")
    cli.add_argument("--serve", action="store_true", help="로컬 웹 작업공간 열기")
    args = cli.parse_args()
    if not 11 <= sys.version_info.minor <= 13 or sys.version_info.major != 3:
        cli.exit(2, "Python 3.11–3.13으로 실행하세요. Windows에서는 py -3.12 run_study.py 를 사용할 수 있습니다.\n")
    spec = args.spec.resolve()
    if not args.serve and not spec.is_file():
        cli.exit(2, f"연구 ZIP의 내용을 {spec.parent} 폴더에 풀어 주세요. 필요한 파일: {spec.name}\n")
    env = ROOT / ".venv"
    python = env / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    if not python.is_file():
        print("이 폴더에 PoliHub 전용 Python 환경을 준비합니다.", flush=True)
        venv.create(env, with_pip=True)
    marker = env / ".polihub-requirements"
    stamp = hashlib.sha256(b"".join((ROOT / f).read_bytes() for f in ("requirements.txt","requirements-journals.txt"))).hexdigest()
    if not marker.exists() or marker.read_text() != stamp:
        print("첫 실행에 필요한 패키지를 설치합니다. 인터넷 연결이 필요합니다.", flush=True)
        subprocess.run([str(python), "-m", "pip", "install", "-r", str(ROOT / "requirements.txt")], cwd=ROOT, check=True)
        marker.write_text(stamp)
    if args.serve:
        print("브라우저 주소창에 http://127.0.0.1:8765/#work 를 입력하세요.", flush=True)
        command = ["serve", "--port", "8765"]
    else:
        print(f"연구명세 {spec}로 작업을 시작합니다.", flush=True)
        command = ["pipeline", "--spec", str(spec)]
    subprocess.run([str(python), "-m", "polihub", *command], cwd=ROOT, check=True)
    if not args.serve:
        print(f"실행 보고서: {spec.parent / 'outputs/report_ko.md'}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, subprocess.CalledProcessError) as exc:
        sys.exit(f"실행을 마치지 못했습니다. 위 안내와 오류를 확인하세요. {exc}")
