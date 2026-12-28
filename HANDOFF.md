# 모루 개발 인수인계서

## v0.1.19 · 다국어 화면과 일본어 글꼴

- 일본어에서 장음 기호 ー(U+30FC)가 또렷하게 보이도록 i18n.ui_family와 Controller.apply_ui_font가 시작 및 언어 변경 시 Meiryo 등 설치된 일본어 글꼴을 선택한다. 글꼴 확인 시 Windows 기본 Qt 플랫폼을 사용한다.
- 대화, 알람, 음악, 계정 연결, 문서 근거 등에서 번역 누락을 보완했다. 10분 알람 예시는 각 언어 README를 참고한다. 사용자 데이터는 번역 대상에서 제외한다.
- 네 언어 README의 메뉴, 대화, 일정 예시 12개는 art-source/screens에 있다. 포터블 ZIP에도 이 폴더를 포함한다. 화면을 갱신할 때는 가상 파일과 일정만 사용한다.
- 테스트 65개 통과. Windows에서 언어 전환과 일본어 재시작을 확인했다. 실제 구독 계정과 외부 서비스는 이번 확인 범위에서 제외했다.

## v0.1.17 · 다섯 캐릭터와 다국어 UI

- Python 3.12에서 Setup-Moru.ps1로 준비하고 Start-Moru.cmd로 실행한다.
- 캐릭터 키는 moru, maltese, penguin, seal, fennec이다. moru/maltese.py가 네 친구의 시트, 소품과 재생 시간을 읽고 moru/pet.py가 공통 동작을 처리한다. 캐릭터별 assets 폴더의 index.json, 동작 00~83, walk.png, yard, music을 함께 유지한다.
- moru/i18n.py와 moru/assets/languages.tsv가 화면 문구를 담당한다. UTF-8 한 줄에 한국어, 영어, 일본어, 중국어 간체를 세로줄 문자로 구분한다. settings.json의 language 값은 ko, en, ja, zh다. 설정 키와 파일명, 사용자 내용은 번역하지 않는다.
- 배포 전 네 언어에서 설정 저장과 취소, 각 캐릭터의 놀이터 드래그, 음악 설정과 일정 편집기를 확인한다. 로컬 명령 전체의 다국어 이해와 다국어 음성 합성은 제공하지 않는다.
- README.md와 README.en.md, README.ja.md, README.zh-CN.md 및 art-source/friends.gif를 포터블 폴더에도 복사한다. 배포 모델은 Git에 넣지 않는다.

## v0.1.16 · 텍스트 입력과 답변 읽기

- 마이크 입력과 음성 인식 모델, 관련 단축키와 설정을 제거했다. 기존 설정의 관련 키는 무시하며 다음 저장 때 제외한다. 사용자가 예전에 내려받은 인식 팩은 삭제하지 않는다.
- 답변 읽기는 Supertonic 또는 Windows 음성을 사용한다. sounddevice는 스피커 출력에 필요하다. 음악 감상은 기존 Windows 재생 감지와 출력 분석을 사용한다.
- 소스에서 한국어 읽기 기능을 테스트하려면 Setup-Moru.ps1 -Voice로 출력 의존성을 설치한다. 자동 테스트 48개가 통과했다. 별도 프로필에서 설정 저장, P 키 입력, 점프와 알람 명령을 확인했다. 한국어 음성을 합성했으며 실제 스피커 청취와 별도 PC 검증은 남아 있다.

다른 PC에서 이어서 개발할 때는 공개 저장소의 `main`을 사용한다. **Windows v0.1.16** 배포 기준은 `v0.1.16` 태그로 확인할 수 있다. [저장소](https://github.com/breadhun0814/moru-desktop-pet) · [Windows v0.1.16 릴리스](https://github.com/breadhun0814/moru-desktop-pet/releases/tag/v0.1.16)

## v0.1.15 · 바탕화면 자동 정렬 안내

- 최신 작업은 main에서 이어간다. 배포 당시 소스는 v0.1.15 태그를 사용한다. 새 PC 설치 및 음악 감상 관련 절차는 아래에 있다.
- 다른 PC에서 Windows 자동 정렬을 끄면 두 모드가 정상 동작하는 것을 사용자가 확인했다. 자동 정렬은 사용자 설정 그대로 유지한다. 모루 옆 말풍선이 해제 경로와 재시도 방법을 알려 준다.
- moru/main.py의 Jobs는 desktop-layout과 desktop-drop을 단일 전용 작업 스레드에서 처리한다. 다른 작업의 COM 초기화와 충돌을 피한다. 이동 전에 산책과 놀이를 정리하고 집중 중 장난 요청, 빈 화면, 빈자리 부족, 배치 실패 사유를 표시한다.
- moru/desktop_layout.py는 현재 간격 조회 실패 시 Windows의 기본 간격을 조회한다. 휴지통 제외, 폴더 우선 이름순, 모니터별 이동 규칙은 유지한다.
- 자동 테스트 47개 통과. 개발 PC에서 실제 아이콘 목록과 이동 계획, 오류를 모의한 말풍선을 확인했다. 이 과정에서 실제 바탕화면 아이콘 배치는 변경하지 않았다. 다른 PC에서 새 빌드의 실제 이동과 안내를 함께 확인하는 검증은 남아 있다.
- 재검증 시 별도 테스트 계정에서 자동 정렬을 켠 상태로 두 메뉴의 안내를 확인한다. 자동 정렬을 끈 다음 각 모드를 다시 켜서 파일과 폴더가 도착 시점에 이동하는지, 휴지통이 고정되는지 확인한다.

## v0.1.14 · 음악 감상 모드

**다른 PC에서는 main을 복제하고 [새 Windows PC에서 개발 시작](#새-windows-pc에서-개발-시작) 절차를 실행한다.** v0.1.14 릴리스의 EXE와 ZIP에 음악 기능이 포함됐다. 동일한 소스는 `git switch --detach v0.1.14`로 확인한다. [개발용 소스 ZIP](https://github.com/breadhun0814/moru-desktop-pet/archive/refs/heads/main.zip)을 받았다면 전부 압축 해제하고 Setup-Moru.ps1이 있는 폴더에서 아래 설치 명령부터 시작한다. ZIP에는 Git 이력이 없으므로 다음 작업을 푸시할 계획이면 복제를 권장한다.

이미 저장소와 가상 환경이 있는 PC에서는 먼저 `git status`로 로컬 변경을 확인하고 작업을 보존한 뒤 main에서 다음을 실행한다.

```powershell
git pull --ff-only origin main
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt -r requirements-voice.txt
& .\.venv\Scripts\python.exe -m unittest discover -s tests -v
& .\.venv\Scripts\python.exe -m moru
```

### 재현과 설정

1. **우클릭 → 음악 감상 → 음악 감상 시작**으로 음악 없이 확인한다. **음악 모션 보기**에서 24개 중 개별 동작을 켜거나 끄고 저장한다. 리듬 동작 19개 중 하나 이상이 필요하다. 나머지 5개는 착용, 정리, 곡 변경, 일시정지 등의 전환이다. 음악 동작은 평소 70개 행동의 무작위 목록과 분리한다.
2. **음악 감상 설정**의 자동 시작은 새 PC에서 기본으로 꺼져 있다. Chrome에서 유튜브를 시험할 때는 자동 시작과 **Chrome**을 체크하고 저장한다. 자동 시작을 체크하면 음악 모션도 켜진다. 상위 스위치를 끄면 자동 시작도 해제된다. 앱별 허용 목록은 이 PC의 설정에만 저장된다.
3. 모루를 가구에서 내려놓고 재생을 5초 이상 유지한다. 재생 상태는 Windows 미디어 세션에서 받는다. 브라우저가 사이트를 구분하지 않으면 일반 영상에도 반응할 수 있다. 일시정지하면 갸웃한 뒤 기본 10초를 기다렸다가 헤드폰을 정리한다. 직접 중지한 경우 재생을 멈췄다가 다시 시작하거나 수동 시작한다.
4. 감상 중 왼쪽 클릭으로 미니 플레이어를 연다. **기본**은 설정값이며 **감지**는 기본 출력에서 추정한 BPM이다. 마이크 입력을 쓰지 않는다. 앱 선택은 재생 감지에 적용되며 출력 분석에는 다른 앱 소리가 섞일 수 있다. 곡 정보와 재생 제어는 세션에서 지원해야 한다.

### 파일과 검증

- [music.py](moru/music.py)는 설정, 동작 선택, 미니 플레이어와 프레임 타이밍을 담당한다. [music_audio.py](moru/music_audio.py)는 Windows 미디어 세션 및 SoundCard 출력 분석을 담당한다. [main.py](moru/main.py)는 메뉴와 산책을 연결하고 [pet.py](moru/pet.py)는 현재 프레임을 그린다. 모니터 스레드에서 SoundCard를 WinRT 초기화보다 먼저 불러오는 순서를 유지한다.
- [도트 제작 코드](art-source/music/draw_music.py)로 [앱 리소스](moru/assets/music)를 재생성한다. 71~94번 각각 128×112 픽셀, 4열×8행, 32프레임이다. 팔레트 PNG 24장과 음표 PNG 19장이 있다. [GIF](art-source/music/all.gif)와 [오프라인 미리보기](art-source/music/index.html)는 해당 시안의 기록이다. HTML은 내려받은 후 로컬 브라우저에서 연다.
- 도트를 편집할 때만 가상 환경에 Pillow를 설치한다. 아래 검사는 파일을 변경하지 않는다. 다시 그릴 때는 마지막 명령에서 `--check`를 뺀다. 미리보기 GIF와 HTML은 자동 갱신되지 않는다.

```powershell
& .\.venv\Scripts\python.exe -m pip install Pillow==13.0.0
& .\.venv\Scripts\python.exe .\art-source\music\draw_music.py --check
```

- [음악 테스트](tests/test_music.py)를 포함한 자동 테스트 44개 통과. 합성 신호 75·100·120·150 BPM 및 약한 신호에서 기본값 복귀를 시험했다. 개발 PC의 실제 Chrome 세션에서는 재생, 5초 후 착용, 리듬 동작, 일시정지, 재개를 확인했다. Windows 테스트 플레이어에서는 종료 후 정리까지 확인했다.
- **v0.1.14 배포 검증**은 같은 Windows PC에서 단일 EXE와 새로 압축을 푼 포터블 앱을 각각 별도 사용자 설정으로 실행했다. 두 앱의 버전과 내장 Python·Qt, 대화창을 확인했다. `--music-preview` 옵션으로 음악 감상 설정 창을 열어 세 프레임이 서로 다른 것을 확인했다. 기본 행동 70장과 음악 시트 43장은 두 패키지 모두 저장소 원본과 일치했다. 배포판에서 실제 스트리밍 서비스 연동은 별도 검증이 필요하다.
- **다음 확인 사항**은 다른 물리 PC에서의 새 설치, 실제 곡의 박자 정확도, Spotify·Edge의 앱별 제어다. 이전 실기 테스트에서 출력이 작을 때 잡음을 박자로 읽던 문제를 줄이기 위해 약한 신호는 기본 BPM을 쓰도록 했다. 실시간 감지 테스트에서는 미니 플레이어가 기본값을 보여주는지 꼭 구분한다.

## v0.1.13 배포 기록

- 새 PC에서 아래 개발 환경 설치 절차를 따른다. 배포본과 같은 상태를 재현하려면 복제 후 `git switch --detach v0.1.13`을 실행한다. 추가 개발은 최신 main에서 새 브랜치를 만들어 시작한다.
- **우클릭 → 행동**에는 5개씩 14개 그룹이 있다. 30초 대기 후 자동 산책을 확인할 때는 대화창과 메뉴를 닫고 가구에서 내려놓는다. `Controller.choose_roaming_action`은 전체 번호를 섞어 하나씩 꺼내며 새 순환의 첫 동작이 직전 동작과 같지 않게 한다. 포탈과 수동 실행은 별도다.
- [41~70번 편집 원본](art-source/classic-41-70)과 [GIF](art-source/classic-41-70/preview.gif)를 함께 보관한다. Aseprite의 3개 레이어를 합쳐 투명 PNG로 내보낼 때 프레임 128×112, 4열×6행, 간격 0, 24프레임 순서로 저장한다. 앱은 `moru/assets/actions/41.png`부터 `70.png`까지 사용한다. 편집용 6열 미리보기 시트와 열 수가 다르다.
- 번호는 `moru/dialogue.py`의 ACTIONS 순서와 일치한다. 새 행동은 끝에 추가하고 `moru/pet.py`의 프레임 수와 시간을 함께 지정한다. 기존 번호는 특수 동작과 연결되어 있다. 반쯤 감긴 눈, 짙은 오른쪽 귀, 낮은 꼬리, 앞발 중복과 착지 후 발 고정을 확인한다.
- **내 PC**에서 21개 이상 일치하는 파일명으로 검색하고 다음 두 페이지와 이전 페이지를 확인한다. 이름·수정 날짜·용량 정렬 변경 후 항목 선택과 실제 경로를 대조한다. 대화창의 **창 설정**에서 위에 표시, 불투명도, 크기를 바꾼 뒤 재실행해 확인한다. 체크 표시 리소스는 `moru/assets/ui`에 있다.
- 자동 테스트 40개가 통과했다. 동일 Windows PC에서 단일 EXE와 포터블 ZIP을 각각 격리된 새 프로필로 실행해 모루 창과 내장 Python·Qt, 버전 0.1.13을 확인했다. 소스에서 격리된 Qt 환경으로 140회 무작위 선택, 신규 메뉴 30개 실행, 검토본 대비 720프레임 일치를 확인했다. 실제 별도 PC의 화면 배율, 구독 로그인과 알림 권한은 해당 PC에서 확인한다. 기존 PC의 계정 토큰이나 설정 폴더는 복사하지 않는다.

## v0.1.12에서 바뀐 점

- **내 PC** 파일 검색은 파일명 일치 결과를 먼저 표시한다. 10개보다 적으면 기본 색인에서 최근 수정된 파일 최대 512개의 이름을 E5 임베딩으로 비교한다. 확장자 조건을 적용하고 문서 본문은 읽지 않는다. 모델과 토크나이저가 약 135 MB이며, EXE와 포터블 ZIP에 포함한다. 소스 실행에서는 `./Get-FilenameSearchModel.ps1`로 설치한다.
- **모루 알람**, **앱 알림**, **다운로드 마중**이 둥근 말풍선을 공유한다. 알람은 확인할 때까지 남고 다운로드 마중은 약 9.5초 후 닫힌다. 동시에 표시될 때는 다른 쪽이나 위아래에 배치한다.
- 우클릭 메뉴의 **작업 관리자**가 Windows 작업 관리자를 연다. **행동 → 랜덤 이동 / 포탈 링**은 자율 산책이 꺼져 있어도 한 번 실행한다. 포탈 링은 모루가 중심으로 작아졌다가 출구에서 다시 나타난다. **놀이터 → 흔들 해먹**은 모루를 올려 놓고 천을 밀면 함께 흔들린다.
- 자동 테스트 38개를 통과했다. Windows에서 테스트 파일로 다운로드 완료 말풍선, 알람과 동시 배치, 작업 관리자 실행을 확인했다. 실제 E5 모델로 `슬라이드.txt`를 먼저, `발표자료 최종.txt`를 의미 후보로 추천하고 선택하는 흐름을 확인했다. 다른 물리 PC에서의 확인은 남아 있다.

## v0.1.11의 사용 흐름

- **우클릭 → 일정 관리**에서 오늘 날짜, 다음 일정의 D-Day와 선택한 날짜를 확인한다. **새 일정**에서 **여러 날짜 → 기간 선택**을 고르면 시작일부터 종료일까지 양 끝을 포함해 한 번에 저장한다. 날짜별로 따로 저장되므로 각 날짜를 개별 수정하거나 삭제할 수 있다. 한 번에 최대 3,660일을 선택할 수 있다. 매년 반복하는 2월 29일 일정은 평년에 2월 28일에 표시한다.
- 일정 알림은 선택한 날과 시각이 되면 모루 옆에 뜬다. 그날 예정 시각 이후에 모루를 켜도 한 번 표시한다. 대화창에서 “모루야, 결혼기념일까지 며칠 남았어?”를 물을 수 있다. 기본 일정·알람·터널 기능은 구독 연결이나 추가 구성 요소 없이 동작한다.
- **설정 → 기타 → 알림 마중 · 모루 알람**에서 Windows 알림을 보낼 앱을 고른다. 말풍선은 확인하거나 닫을 때까지 남아 있고 뒤따르는 알림은 차례로 뜬다. Windows 앱 알림을 받으려면 해당 PC에서 별도 MSIX 구성 요소를 설치하고 Windows 알림 접근을 허용해야 한다. 공개 릴리스의 EXE와 ZIP에는 테스트용 MSIX나 인증서가 들어 있지 않다. [구성 요소 빌드·설치 안내](packaging/notification_bridge/README.md)
- **모루 알람**은 “모루야, 10분 뒤에 빨래 꺼내라고 알려줘”처럼 설정한다. 평일·매일 반복과 5분 뒤 다시 울리기를 지원한다.
- 일정 관리와 새 일정 창은 모루가 직접 그리는 보라색 제목 표시줄을 사용한다. 운영체제가 다크 모드일 때 입력란과 날짜 달력도 모루의 밝은 배경에 맞춘 글자 팔레트를 사용한다.
- **놀이터 → 터널 놀이**는 가까운 입구에서 킁킁거리기, 들어가기, 반대편 빼꼼, 나오는 순서로 재생한다. 터널을 클릭하면 다시 놀고 끌면 옮길 수 있다. 캣타워에서는 잠들었을 때만 **낮잠 종**이 나타난다. 누르면 귀를 움직이고 한쪽 눈을 뜬 뒤 빈 쪽으로 내려온다.
- **정리하기**는 연결된 모니터마다 왼쪽 위부터 폴더를 이름순으로 먼저 배치하고, 뒤에 파일을 이름순으로 놓는다. **장난꾸러기 모드**는 시작한 모니터의 파일·폴더 아이콘을 빈 칸으로 옮긴다. 휴지통은 두 모드에서 제외한다. 탐색기 아이콘 좌표만 바꾸며 **보기 → 아이콘 자동 정렬**은 꺼져 있어야 한다.
- **눈물 닦기**는 양쪽 눈꺼풀과 눈물이 사라지는 시점에 맞춰 15번 행동 시트를 다시 그렸다.

## 기존 사용 흐름

- **다운로드 마중**은 기본으로 켜진다. Windows 다운로드 폴더의 새 파일이 안정된 뒤 모루 옆과 대화창에 **파일 열기**와 **폴더 열기**가 나온다. `.crdownload`, `.part` 같은 브라우저 임시 파일을 건너뛴다. **설정 → 기타 → 다운로드 마중**에서 끌 수 있다.
- **우클릭 → 놀이터**에 **캣타워**, **캣휠**, **깃털 장난감**, **공 장난감**이 있다. 깃털을 잡아 끌면 모루가 따라와 몸을 낮춘 뒤 뛰어서 앞발로 잡고 웃는다. 공을 밀고 놓으면 화면 가장자리에서 튕기고, 모루가 앞발로 한 번 더 밀어 준다. 캣타워에서는 쉬다가 잠들고 캣휠에서는 달린다.
- 우클릭 메뉴에서 **돌보기 · 일일 미션** 버튼을 제거했다.
- **설정 → 캐릭터 → 모루 크기**는 5단계다. 모루 크기와 놀이터 물건의 마지막 드래그 위치는 앱 설정에 저장된다.
- 대화창에서는 키보드로 명령을 입력한다. P 키는 일반 문자로 동작하며 Ctrl+Alt+M으로 모루를 다시 표시할 수 있다.
- 파일명 검색은 페이지당 최대 10개를 번호와 가로 구분선이 있는 한 줄 목록으로 보여준다. 각 줄 오른쪽의 작은 **선택**으로 대상을 고르면 전체 경로와 파일 작업 버튼이 나온다. 파일명이 길 때는 가운데가 줄임표로 표시되며, 이름 위에 마우스를 올리면 전체 파일명을 볼 수 있다.
- 내장 한국어 목소리는 문단 사이의 쉼을 두고, 링크와 강조 표시는 읽을 문장으로 정리한다. 코드 블록은 답변에 표시하며 음성으로 읽지 않는다.

## 새 Windows PC에서 개발 시작

Windows 10 또는 11 x64, Git, Python 3.12 x64를 준비한다. PowerShell에서 다음을 실행한다.

```powershell
git clone https://github.com/breadhun0814/moru-desktop-pet.git
Set-Location .\moru-desktop-pet
git status --short --branch
py -3.12 --version
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\Setup-Moru.ps1 -Voice
& .\Get-FilenameSearchModel.ps1
& .\.venv\Scripts\python.exe -m unittest discover -s tests -v
& .\.venv\Scripts\python.exe -m moru --chat
```

`--chat`을 빼면 바탕화면에 캐릭터만 띄운다. 개발 중에는 콘솔에서 실행하면 시작 오류를 바로 볼 수 있다. `Start-Moru.cmd`로도 실행할 수 있다. 이전 버전이 떠 있으면 트레이 메뉴의 **종료**를 눌러 단축키 충돌과 캐릭터 중복을 피한다.

실행만 필요한 경우에는 v0.1.14 릴리스의 EXE를 열거나 포터블 ZIP을 압축 해제한 다음 `Moru.exe`를 실행한다. 포터블의 `_internal` 폴더를 실행 파일과 함께 유지한다.

## 주요 소스

| 파일 | 역할 |
| --- | --- |
| [moru/main.py](moru/main.py) | 앱 시작, 우클릭·트레이 메뉴, 말풍선 대화창과 설정, 답변 읽기, 캡처 도구 열기 |
| [moru/pet.py](moru/pet.py) · [moru/assets/](moru/assets/) | 캐릭터 표시, 70가지 행동, 산책, 드래그와 착지, 파일·아이콘 장난 |
| [moru/cat_tower.py](moru/cat_tower.py) · [moru/ball_motion.py](moru/ball_motion.py) | 놀이터 도트 그림, 창 드래그, 캣휠 회전, 공의 감속과 반사 |
| [moru/desktop_layout.py](moru/desktop_layout.py) | Windows 탐색기 아이콘 조회와 배치, 모니터 범위, 점유 확인 |
| [moru/downloads.py](moru/downloads.py) | 다운로드 폴더 스냅샷, 임시 파일 구분, 새 파일의 안정 여부 판단 |
| [moru/reminder_dialog.py](moru/reminder_dialog.py) · [moru/reminders.py](moru/reminders.py) | 일정 창, 기간 선택, 매년 반복, D-Day와 일정 리마인더 |
| [moru/alarms.py](moru/alarms.py) · [moru/notifications.py](moru/notifications.py) · [packaging/notification_bridge/](packaging/notification_bridge/) | 한국어 알람 명령, 앱 알림 연결과 Windows 권한 |
| [moru/dialogue.py](moru/dialogue.py) · [moru/library.py](moru/library.py) | 명령 분류, 파일명 검색, 현재 자료 참조, 문서 근거, 바탕화면 복사 |
| [moru/natural_speech.py](moru/natural_speech.py) | 한국어 답변 합성과 스피커 출력 |
| [moru/chatgpt.py](moru/chatgpt.py) | ChatGPT 구독 승인, 연결 테스트, 구독 모델 답변 |
| [packaging/](packaging/) · [Build-Moru.ps1](Build-Moru.ps1) | Windows 실행 파일, 버전 정보, 배포 라이선스 |
| [tests/](tests/) | 파일·대화 명령, ChatGPT, 낭독, 아이콘 배치, 공의 움직임, 다운로드 감지 단위 테스트 |

## 음성 및 계정 환경

- **파일명 검색과 행동**은 **내 PC** 모드에서 실행된다. 구독 연결이나 로컬 LLM 설치 없이 쓸 수 있다.
- **답변 읽기**는 **설정 → 답변 읽기**에서 켠다. v0.1.14 EXE와 ZIP에는 Supertonic 3의 한국어 읽기에 사용하는 음성 팩이 들어 있다. 소스 실행에서도 아래의 다운로드를 완료한 뒤 PowerShell에 `$env:MORU_NATURAL_VOICE_PATH = (Resolve-Path .\.models\supertonic-3-ko).Path`를 설정하면 해당 콘솔에서 읽을 수 있다. **음성 미리 듣기**로 확인한다.
- **설정과 계정**은 기본적으로 `%LOCALAPPDATA%\Moru`에 있다. ChatGPT 연결 정보는 Windows 사용자 범위 DPAPI를 사용하므로 새 PC에서는 브라우저 승인을 다시 진행한다. `settings.json`을 옮기더라도 기존 PC의 읽기 음성 팩 경로는 새 PC에서 다시 고른다. 공개 저장소에 사용자 설정, 로그인 정보, 개인 파일은 커밋하지 않는다.
- 일정, 알람 예약, 앱별 알림 선택은 `settings.json`에 보관한다. 다른 PC로 옮길 때 이 파일을 백업해 복사할 수 있다. Windows가 부여한 알림 접근 권한은 새 PC에서 다시 설정한다.

## 음성을 포함한 Windows 배포본 만들기

저장소 루트의 PowerShell에서 실행한다. 모델 설치 함수는 공식 저장소의 고정 리비전과 파일별 SHA-256을 사용한다. 모델은 약 400 MB이며, 빌드·압축·실행 검증을 위해 작업 드라이브와 임시 폴더에 여유 공간을 확보한다. [Supertonic 3 모델과 라이선스](https://huggingface.co/Supertone/supertonic-3/tree/3cadd1ee6394adea1bd021217a0e650ede09a323)

```powershell
& .\.venv\Scripts\python.exe -m pip install -r packaging/requirements.txt
& .\Get-FilenameSearchModel.ps1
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

- **v0.1.11 소스 검증** — 윤년 계산을 포함한 자동 테스트 34개를 통과했다. 실제 Windows 모루에서 일정 추가·수정·삭제, 해를 넘긴 35일 일괄 저장, 다크 모드 날짜 선택, 터널 애니메이션, 낮잠 종과 착지를 확인했다. 일정 알림의 정해진 시각과 중복 방지는 테스트 시계를 사용했다.
- **Windows 앱 알림 검증** — 개발 PC에 테스트 서명된 구성 요소를 설치한 뒤 서로 다른 두 테스트 앱이 실제 Windows 알림을 보냈다. 체크한 앱만 말풍선을 띄웠고, 체크를 바꾸면 표시되는 앱도 바뀌었다. 확인 전까지 말풍선 유지와 대기 알림 순서도 시험했다. 다른 물리 PC에서 구성 요소 설치와 권한 동의 검증은 남아 있다.
- **폴더 우선 정리 검증** — 실제 Windows 탐색기의 임시 파일·폴더로 테스트했다. 이름이 뒤인 폴더도 이름이 앞인 파일보다 먼저 배치됐으며, 각 내려놓기에서 지정한 아이콘만 이동하고 휴지통 같은 가상 아이콘의 위치는 유지됐다.
- **v0.1.10 배포 전 확인** — Windows에서 공을 밀어 놓기, 가장자리 반사, 앞발로 다시 밀기, 깃털 준비·점프·잡기·웃기, 검색 결과 10개와 선택 후 경로를 확인했다. 단위 테스트 26개가 통과했다.
- **두 모니터 배치 검증** — 실제 Windows 탐색기의 테스트 파일로 아이콘이 내려놓을 때 하나씩 바뀌고 체크를 해제하면 보류 중인 아이콘이 제자리에 남는 것을 확인했다. 빈 화면에서 켠 장난이 다른 화면을 건드리지 않고, 빈 화면에서 시작한 정리가 파일이 있는 화면에 도달하는 것도 확인했다.
- **다운로드 마중 검증** — Windows에서 임시 파일을 완성 파일로 바꾸는 테스트로 완료 알림과 파일·폴더 버튼을 확인했다. 새 PC에서는 브라우저에서 샘플 파일을 기본 다운로드 폴더에 내려받는 흐름도 확인한다.
- **파일 작업 확인** — 새 PC에서 개인 정보가 없는 테스트 PDF나 TXT를 파일명으로 찾는다. 후보 선택 → 실제 바탕화면 복사 → 같은 파일의 후속 문서 질문을 한 흐름으로 확인한다.
- **답변 읽기 확인** — 설정에서 미리 듣기를 실행한다. 대화 입력란에 P를 길게 눌러도 녹음이 시작되지 않아야 한다.
- **남은 개선 후보** — 사람의 대화처럼 들리는 문장별 억양과 쉼을 비교한다. 배포에는 당분간 Supertonic 3가 포함되며, 다른 음성 엔진을 적용할 때는 실제 한국어 대사, 설치 크기, CPU에서 답변을 읽기 시작하는 시간을 같은 조건에서 비교한다.
