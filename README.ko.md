# doclink-local

README와 Markdown 문서의 **끊어진 로컬 파일 링크**를 찾아주는 작은 Python 도구입니다.
잘못된 링크의 파일명, 줄 번호, 수정 힌트를 한국어로 보여줍니다.

[English](README.md) · [학습 안내](docs/learning.ko.md) · [지원하는 문법](docs/syntax.md)

## 이런 상황에 사용하세요

문서나 이미지를 옮긴 뒤 README 링크를 고치지 않았을 때, GitHub에 올리기 전에
잘못된 경로를 찾습니다. 한국어 안내가 필요한 오픈소스 입문자를 첫 사용자로 생각하고 만들었습니다.
아직 초기 버전이며, 더 폭넓은 검사는 [lychee](https://github.com/lycheeverse/lychee)를 참고하세요.

## 바로 실행하기

저장소를 다운로드하거나 복제한 뒤, 터미널에서 이 프로젝트 폴더로 이동하세요.
Python 3.9 이상이 필요합니다. 초기 버전은 macOS의 Python 3.9.6으로 확인했습니다.
새로 설치할 때는 유지보수 중인 Python 버전을 사용하세요. 다른 환경은 아직 검증하지 않았습니다.
별도 패키지 설치나 API 키는 필요하지 않습니다.

```sh
python3 -m doclink_local examples/valid --lang ko
python3 examples/demo.py
python3 -m doclink_local . --lang ko
```

두 번째 명령은 임시 폴더에서 링크 오타를 발견하고 수정하는 과정을 보여줍니다.
검사 도구 자체는 문서를 수정하지 않습니다.

다른 프로젝트를 검사하려면 이 도구 폴더에서 실행하세요.

```sh
python3 -m doclink_local /검사할/프로젝트/경로 --lang ko
python3 -m doclink_local /프로젝트/경로/docs --root /프로젝트/경로 --lang ko
python3 -m doclink_local . --exclude drafts --json
```

## 결과 읽기

```text
'README.md':4 [missing] 'guied.md'
  파일이나 폴더가 없습니다. 철자와 문서 기준 상대 경로를 확인하세요.
문서 2개 · 로컬 링크 2개 · 건너뜀 0개 · 문제 1개
```

README의 4번째 줄에서 `guied.md`를 찾지 못했다는 뜻입니다.
실제 파일명이나 문서가 있는 폴더 기준의 상대 경로를 확인하고 다시 실행하세요.

종료 코드는 `0`이면 지원 범위 내 문제 없음, `1`이면 없는 경로 발견,
`2`이면 읽기 실패나 검사 범위 밖의 경로 등 검사 오류입니다.

## 검사 범위

- 일반 링크, 이미지, 한 줄의 참조 링크와 정의를 검사합니다.
- 한글 파일명, 공백을 포함한 `<파일 이름.md>`, URL 인코딩을 처리합니다.
- 코드 블록, 인라인 코드, HTML 주석 속 예시 링크는 건너뜁니다.
- 웹 주소의 접속 가능 여부와 제목 앵커(`#제목`)는 검사하지 않습니다.
- `.git`, `.venv`, `venv`, `node_modules`, `__pycache__` 폴더는 기본 제외합니다.
- `--root` 바깥으로 나가는 링크는 오류로 표시합니다. 검사 대상이 파일이면
  기본 루트가 그 파일의 폴더이므로, 필요할 때 저장소 전체를 `--root`로 지정하세요.

HTML, MDX, 복잡한 중첩 문법 등은 지원하지 않습니다.
전체 제한 사항은 [문법 안내](docs/syntax.md)를 확인하세요.
이 프로그램의 실행 중에는 네트워크 요청이 없으며 파일 내용을 서버에 보내지 않습니다.

## 개발과 참여

```sh
python3 -m unittest discover -s tests -v
```

[기여 안내](CONTRIBUTING.md)에 따라 재현 가능한 버그를 알려주세요.
[실제 문서 검증과 첫 버그 수정 기록](docs/validation.md)도 확인할 수 있습니다.
이 첫 버전은 Codex의 도움으로 로컬 컴퓨터에서 작성하고 테스트했습니다.
라이선스는 [MIT](LICENSE)입니다.
