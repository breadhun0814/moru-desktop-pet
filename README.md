# 모루

모루를 왼쪽 버튼으로 잡아 끌고, 우클릭해서 **대화하기**를 열어요. 파일을 모루 위에 놓으면 파일 아이콘으로 놀아요. 숨긴 모루는 **Ctrl+Alt+M** 또는 작업 표시줄의 모루 아이콘으로 다시 표시할 수 있어요.

30초 동안 조작하지 않으면 좌우로 산책해요. 산책 중에는 40가지 행동을 무작위 순서로 하고, 화면 끝에서는 벽을 잠깐 올랐다가 내려와 방향을 바꿔요. 설정에서 자율 산책을 끄거나 크기를 조절할 수 있어요.

## 파일 찾기

파일명을 입력하거나 **결산 보고서.xlsx 찾아줘**라고 말해 보세요. Windows의 개인 폴더와 접근할 수 있는 로컬 드라이브에서 파일명을 찾고, 가까운 이름을 최대 10개 보여줘요. 같은 이름은 폴더 경로로 구분할 수 있어요.

파일을 선택하면 **파일 열기**, **폴더 열기**, **경로 복사**, **파일 복사**를 사용할 수 있어요. 파일 복사는 바탕화면에 사본을 만들어요. 선택한 PDF나 TXT에 **이 자료에서 핵심 내용을 알려줘**라고 물으면 관련 원문을 표시해요.

## ChatGPT 구독 계정

**설정 → AI 구독 계정 → 계정 관리 → ChatGPT로 계속하기**에서 브라우저에 열리는 공식 로그인과 구독 사용 승인을 진행하세요. 연결 후 계정에서 지원하는 모델을 선택할 수 있어요.

대화창에서 **모루야, 오늘 기분 어때?**라고 입력하고 기존 보내기 버튼을 누르면 모루가 냥체로 답해요. ChatGPT로 보내는 내용은 이 방식으로 호출한 말과 최근 ChatGPT 대화예요. 파일명 검색, 파일 열기와 복사, 선택한 문서의 원문 확인은 PC에서 처리해요. [ChatGPT 구독 연동 문서](https://developers.openai.com/siwc/token-sharing-open-source)

Gemini 구독 연동은 Google이 지정한 참여 앱에서 이용할 수 있어요. Claude의 소비자 구독 로그인은 Anthropic 공식 앱에서 제공돼요. 모루 설정에서 각 공식 경로를 열 수 있어요. [Google AI Ultra 참여 앱](https://aistudio.google.com/docs/google-ai-plan-in-other-apps) · [Claude 인증 정책](https://code.claude.com/docs/en/legal-and-compliance#authentication-and-credential-use)

## 집중 타이머

모루를 우클릭해 **집중 타이머**를 열고 시·분·초를 설정하세요. 남은 시간은 대화창과 우클릭 메뉴에서 확인할 수 있어요. 집중 중에는 자동 산책과 음성 읽기를 쉬고, 시간이 끝나면 모루가 알려줘요.

## Windows에서 개발 실행

Windows 10·11 x64에서는 GitHub Releases의 **Moru-Windows-x64.exe**를 다운로드하고 실행하면 돼요. **Moru-Windows-x64-Portable.zip**은 압축을 푼 다음 안의 **Moru.exe**를 실행하세요. [Windows 다운로드](https://github.com/breadhun0814/moru-desktop-pet/releases/latest)

소스에서 실행하려면 Python 3.12가 설치된 환경에서 Setup-Moru.ps1을 실행한 뒤 Start-Moru.cmd를 실행하세요. 음성 인식은 Vosk 한국어 모델이 설정된 환경에서 사용할 수 있어요.

배포 파일을 다시 빌드하려면 Windows x64의 Python 3.12 환경에 `packaging/requirements.txt`를 설치한 뒤 `./Build-Moru.ps1 -PythonExe .venv/Scripts/python.exe`를 실행하세요. 실행 파일과 포터블 폴더가 `.build/dist`에 생겨요.

