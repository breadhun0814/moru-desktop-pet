# 모루 개발 인수인계서

다른 PC에서 이어서 개발할 때는 공개 저장소의 `main`을 사용한다. **Windows v0.1.9** 배포 기준은 `v0.1.9` 태그로 확인할 수 있다. [저장소](https://github.com/breadhun0814/moru-desktop-pet) · [Windows v0.1.9 릴리스](https://github.com/breadhun0814/moru-desktop-pet/releases/tag/v0.1.9)

## v0.1.9의 사용 흐름

- **우클릭 → 놀이터**에 **캣타워**, **캣휠**, **깃털 장난감**이 있다. 캣타워에 모루를 놓으면 쉬다가 잠들고, 캣타워를 끌면 자는 모루도 함께 이동한다. 캣휠로 옮기면 달리며, 밖으로 꺼내면 정지한다. 깃털 장난감은 왼쪽 버튼으로 잡아 끄는 동안 모루가 따라온다.
- **설정 → 캐릭터 → 모루 크기**는 5단계다. 모루 크기와 놀이터 물건의 마지막 드래그 위치는 앱 설정에 저장된다.
- **설정 → 대화와 소리**에서 **계속 말하기**를 고르면 **듣기 시작/중지**가 있다. 모루 우클릭 메뉴에서 음성 바로가기를 뺐고, 대화창의 마이크와 트레이 음성 메뉴는 사용할 수 있다. 모루 일기 메뉴와 저장 설정은 앱 화면에서 제거했다.
- 파일명 검색은 최대 10개를 번호와 가로 구분선이 있는 한 줄 목록으로 보여준다. 각 줄 오른쪽의 작은 **선택**으로 대상을 고르면 전체 경로와 파일 작업 버튼이 나온다. 파일명이 길 때는 가운데가 줄임표로 표시되며, 이름 위에 마우스를 올리면 전체 파일명을 볼 수 있다.
- 내장 한국어 목소리는 문단 사이의 쉼을 두고, 링크와 강조 표시는 읽을 문장으로 정리한다. 코드 블록은 답변에 표시하며 음성으로 읽지 않는다.

## 새 Windows PC에서 개발 시작

Windows 10 또는 11 x64, Git, Python 3.12 x64를 준비한다. PowerShell에서 다음을 실행한다.

```powershell
git clone https://github.com/breadhun0814/moru-desktop-pet.git
Set-Location .\moru-desktop-pet
git status --short --branch
py -3.12 --version
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\Setup-Moru.ps1 -Voice
& .\.venv\Scripts\python.exe -m unittest discover -s tests -v
& .\.venv\Scripts\python.exe -m moru --chat
```

`--chat`을 빼면 바탕화면에 캐릭터만 띄운다. 개발 중에는 콘솔에서 실행하면 시작 오류를 바로 볼 수 있다. `Start-Moru.cmd`로도 실행할 수 있다. 이전 버전이 떠 있으면 트레이 메뉴의 **종료**를 눌러 단축키 충돌과 캐릭터 중복을 피한다.

실행만 필요한 경우에는 릴리스의 EXE를 열거나 포터블 ZIP을 압축 해제한 다음 `Moru.exe`를 실행한다. 포터블의 `_internal` 폴더를 실행 파일과 함께 유지한다.

## 주요 소스

| 파일 | 역할 |
| --- | --- |
| [moru/main.py](moru/main.py) | 앱 시작, 우클릭·트레이 메뉴, 말풍선 대화창과 설정, 음성 세션, 캡처 도구 열기 |
| [moru/pet.py](moru/pet.py) · [moru/assets/](moru/assets/) | 캐릭터 표시, 40가지 행동, 산책, 드래그와 착지, 파일·아이콘 장난 |
| [moru/cat_tower.py](moru/cat_tower.py) | 놀이터 세 가지의 도트 그림, 창 드래그, 캣휠 회전 |
| [moru/dialogue.py](moru/dialogue.py) · [moru/library.py](moru/library.py) | 명령 분류, 파일명 검색, 현재 자료 참조, 문서 근거, 바탕화면 복사 |
| [moru/voice.py](moru/voice.py) · [moru/natural_speech.py](moru/natural_speech.py) | 마이크 입력, Whisper·Vosk 인식, 내장 Supertonic 한국어 음성 |
| [moru/chatgpt.py](moru/chatgpt.py) | ChatGPT 구독 승인, 연결 테스트, 구독 모델 답변 |
| [packaging/](packaging/) · [Build-Moru.ps1](Build-Moru.ps1) | Windows 실행 파일, 버전 정보, 배포 라이선스 |
| [tests/](tests/) | 파일·대화 명령, ChatGPT 처리, 낭독할 문장 정리 단위 테스트 |

## 음성 및 계정 환경

- **파일명 검색과 행동**은 **내 PC** 모드에서 실행된다. 구독 연결이나 로컬 LLM 설치 없이 쓸 수 있다.
- **마이크 인식**은 모루의 **마이크 설정**에서 Whisper 또는 Vosk 팩을 설치한 다음 입력 장치를 고른다. Windows의 데스크톱 앱 마이크 접근도 켜져 있어야 한다.
- **답변 읽기**는 **설정 → 대화와 소리**에서 켠다. 공식 v0.1.9 EXE와 ZIP에는 Supertonic 3의 한국어 읽기에 사용하는 음성 팩이 들어 있다. 소스 실행에서도 아래의 다운로드를 완료한 뒤 PowerShell에 `$env:MORU_NATURAL_VOICE_PATH = (Resolve-Path .\.models\supertonic-3-ko).Path`를 설정하면 해당 콘솔에서 읽을 수 있다. **음성 미리 듣기**로 확인한다.
- **설정과 계정**은 기본적으로 `%LOCALAPPDATA%\Moru`에 있다. ChatGPT 연결 정보는 Windows 사용자 범위 DPAPI를 사용하므로 새 PC에서는 브라우저 승인을 다시 진행한다. `settings.json`을 옮기더라도 기존 PC의 마이크 장치명과 음성 팩 경로는 새 PC에서 다시 고른다. 공개 저장소에 사용자 설정, 로그인 정보, 개인 파일은 커밋하지 않는다.

## 음성을 포함한 Windows 배포본 만들기

저장소 루트의 PowerShell에서 실행한다. 모델 설치 함수는 공식 저장소의 고정 리비전과 파일별 SHA-256을 사용한다. 모델은 약 400 MB이며, 빌드·압축·실행 검증을 위해 작업 드라이브와 임시 폴더에 여유 공간을 확보한다. [Supertonic 3 모델과 라이선스](https://huggingface.co/Supertone/supertonic-3/tree/3cadd1ee6394adea1bd021217a0e650ede09a323)

```powershell
& .\.venv\Scripts\python.exe -m pip install -r packaging/requirements.txt
@'
from pathlib import Path
from threading import Event
from moru.natural_speech import install_pack

model = install_pack(
    Path(".models/supertonic-3-ko").resolve(),
    Event(),
    lambda percent: print(f"Voice pack: {percent}%", flush=True),
)
print(model)
'@ | & .\.venv\Scripts\python.exe -

powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\Build-Moru.ps1 `
    -PythonExe .\.venv\Scripts\python.exe `
    -NaturalVoiceModel .\.models\supertonic-3-ko
```

`.build/dist`에 단일 `Moru-Windows-x64.exe`와 `Moru-Windows-x64-Portable` 폴더가 생긴다. 모델은 포터블의 `_internal/moru/assets/voice/supertonic-3-ko`에 있다. 다른 드라이브에서 빌드하려면 스크립트의 `-BuildRoot`에 해당 경로를 지정한다.

새 버전을 배포할 때는 [버전 정보](packaging/version_info.txt)의 숫자·문자열 버전을 함께 갱신한다. 아래 명령은 기본 빌드 경로를 사용하며, 포터블 폴더에 README와 라이선스 안내를 넣고 EXE·ZIP의 체크섬을 만든다.

```powershell
$dist = '.\.build\dist'
$portable = Join-Path $dist 'Moru-Windows-x64-Portable'
$zip = Join-Path $dist 'Moru-Windows-x64-Portable.zip'
Copy-Item -LiteralPath .\README.md -Destination $portable -Force
Copy-Item -LiteralPath .\packaging\notices -Destination $portable -Recurse -Force
Compress-Archive -LiteralPath $portable -DestinationPath $zip -Force
$releaseFiles = 'Moru-Windows-x64.exe', 'Moru-Windows-x64-Portable.zip'
$checksums = foreach ($name in $releaseFiles) {
    $hash = (Get-FileHash -Algorithm SHA256 -LiteralPath (Join-Path $dist $name)).Hash.ToLowerInvariant()
    "$hash  $name"
}
$checksums | Set-Content -Encoding ascii (Join-Path $dist 'SHA256SUMS.txt')
```

GitHub Releases에서 빌드에 사용한 소스 커밋에 새 버전 태그를 붙이고 EXE, 포터블 ZIP, `SHA256SUMS.txt`를 게시한다. 게시 후 일반 브라우저에서 세 파일에 접근할 수 있고, 태그가 의도한 소스 커밋을 가리키는지 확인한다.

## 검증 기록과 다음 작업

- **v0.1.9 배포 전 확인** — Windows에서 놀이터 하위 메뉴, 캣타워 이동과 수면, 캣휠 달리기와 정지, 깃털을 좌우로 쫓고 놓을 때 멈추는 동작, 5단계 크기 설정을 확인했다. 기본 대화창에 검색 결과 10개가 한 번에 표시되고 파일을 고른 뒤 경로가 표시되는 것을 확인했다. 단위 테스트 17개가 통과했다.
- **파일 작업 확인** — 새 PC에서 개인 정보가 없는 테스트 PDF나 TXT를 파일명으로 찾는다. 후보 선택 → 실제 바탕화면 복사 → 같은 파일의 후속 문서 질문을 한 흐름으로 확인한다.
- **음성 확인** — 설정의 **듣기 시작/중지**는 모의 마이크로 확인했다. 새 PC에서는 실제 마이크로 `P`를 누른 채 말하고, **계속 말하기**를 켠 다음 대화창을 닫고 “모루야, 점프해줘”라고 말해 본다. **음성 미리 듣기**에서 스피커 출력과 음색을 확인한다.
- **남은 개선 후보** — 사람의 대화처럼 들리는 문장별 억양과 쉼을 비교한다. 배포에는 당분간 Supertonic 3가 포함되며, 다른 음성 엔진을 적용할 때는 실제 한국어 대사, 설치 크기, CPU에서 답변을 읽기 시작하는 시간을 같은 조건에서 비교한다.
