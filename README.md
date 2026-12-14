# 모루

모루를 왼쪽 버튼으로 잡아 끌고, 우클릭해서 **대화하기**를 열어요. 파일을 모루 위에 놓으면 파일 아이콘으로 놀아요. 숨긴 모루는 **Ctrl+Alt+M** 또는 작업 표시줄의 모루 아이콘으로 다시 표시할 수 있어요.

30초 동안 조작하지 않으면 좌우로 산책해요. 산책 중에는 40가지 행동을 무작위 순서로 하고, 화면 끝에서는 벽을 잠깐 올랐다가 내려와 방향을 바꿔요. 설정에서 자율 산책을 끄거나 크기를 조절할 수 있어요.

## 파일 찾기

파일명을 입력하거나 **결산 보고서.xlsx 찾아줘**라고 말해 보세요. Windows의 개인 폴더와 접근할 수 있는 로컬 드라이브에서 파일명을 찾고, 가까운 이름을 최대 10개 보여줘요. 같은 이름은 폴더 경로로 구분할 수 있어요.

파일을 선택하면 **파일 열기**, **폴더 열기**, **경로 복사**, **파일 복사**를 사용할 수 있어요. 파일 복사는 바탕화면에 사본을 만들어요. 선택한 PDF나 TXT에 **이 자료에서 핵심 내용을 알려줘**라고 물으면 관련 원문을 표시해요.

## ChatGPT 구독 계정

**설정 → AI 구독 계정 → 계정 관리 → ChatGPT로 계속하기**에서 브라우저에 열리는 공식 로그인과 구독 사용 승인을 진행하세요. 연결 후 계정에서 지원하는 모델을 선택할 수 있어요.

계정 관리의 **연결 테스트**에서 선택한 모델이 실제로 답하는지 확인하세요. 대화창 상단에서 **ChatGPT 대화**를 선택한 뒤 말이나 글을 보내면 모루가 냥체로 답해요. **내 PC** 모드에서는 파일 검색과 모루 행동을 처리해요. ChatGPT에는 보낸 대화 문장만 전달돼요. [ChatGPT 구독 연동 문서](https://developers.openai.com/siwc/token-sharing-open-source)

긴 질문은 입력란에서 여러 줄로 읽을 수 있어요. **Shift+Enter**로 줄을 바꾸고 **Enter**로 보내세요. 답변 생성이 중간에 멈추면 모루가 받은 부분과 중단 안내를 함께 표시해요.

Gemini 구독 연동은 Google이 지정한 참여 앱에서 이용할 수 있어요. Claude의 소비자 구독 로그인은 Anthropic 공식 앱에서 제공돼요. 모루 설정에서 각 공식 경로를 열 수 있어요. [Google AI Ultra 참여 앱](https://aistudio.google.com/docs/google-ai-plan-in-other-apps) · [Claude 인증 정책](https://code.claude.com/docs/en/legal-and-compliance#authentication-and-credential-use)

## 집중 타이머

모루를 우클릭해 **집중 타이머**를 열고 시·분·초를 설정하세요. 남은 시간은 대화창과 우클릭 메뉴에서 확인할 수 있어요. 집중 중에는 자동 산책과 음성 읽기를 쉬고, 시간이 끝나면 모루가 알려줘요.

## 말로 대화하기

대화창의 **음성 설정**에서 인식 방식을 고르고 음성 팩을 한 번 설치하세요. **정확하게 · Whisper**(약 200 MB)는 높이와 속도가 다른 발화와 한국어·영어가 섞인 말을 인식하는 데 적합해요. 인식 언어는 한국어, 영어, 여러 언어 자동 감지 중에서 고를 수 있어요. 다운로드 용량이 적은 **가볍게 · Vosk** 한국어 팩(약 87 MB)도 사용할 수 있어요. [Whisper 공개 모델](https://huggingface.co/ggerganov/whisper.cpp) · [Vosk 한국어 음성 팩](https://alphacephei.com/vosk/models)

마이크와 음성 팩을 준비한 뒤 **설정 → 대화와 소리 → 말하기 방식**에서 고르세요.

- **눌러서 말하기**에서는 대화창 왼쪽 아래 **마이크**를 누른 채 말하고, 다 말하면 버튼을 놓으세요.
- **계속 말하기**에서는 **듣기 시작**을 한 번 누르세요. 잠시 말을 멈추면 한 문장으로 인식해요. 모루가 요청을 처리하거나 답변을 읽는 동안에는 듣기를 잠시 멈춰요. **듣기 중지**를 누르거나 대화창을 닫으면 종료돼요.

인식된 문장은 입력란에서 확인하고 고칠 수 있어요. **마이크 설정 → 인식한 문장을 바로 보내기**를 켜면 인식이 끝날 때 자동으로 보내요. 녹음은 Windows PC에서 글자로 변환돼요.

**설정 → 대화와 소리**에서 Windows 한국어 음성으로 답변을 읽도록 켤 수 있어요. 기본 목소리는 **귀엽게**이며, **기본** 또는 **차분하게**로 바꿀 수 있어요. **음성 미리 듣기**로 골라 보고 볼륨과 읽기 속도를 조절하세요. 이 기능은 Windows에 설치된 한국어 읽기 음성을 사용해요. [Windows 한국어 음성 설치 안내](https://support.microsoft.com/en-gb/accessibility/windows/narrator/appendix-a-supported-languages-and-voices)

## Windows에서 개발 실행

Windows 10·11 x64에서는 GitHub Releases의 **Moru-Windows-x64.exe**를 다운로드하고 실행하면 돼요. **Moru-Windows-x64-Portable.zip**은 압축을 푼 다음 안의 **Moru.exe**를 실행하세요. [Windows 다운로드](https://github.com/breadhun0814/moru-desktop-pet/releases/latest)

소스에서 실행하려면 Python 3.12가 설치된 환경에서 Setup-Moru.ps1을 실행한 뒤 Start-Moru.cmd를 실행하세요. 음성 인식은 Vosk 한국어 모델이 설정된 환경에서 사용할 수 있어요.

배포 파일을 다시 빌드하려면 Windows x64의 Python 3.12 환경에 `packaging/requirements.txt`를 설치한 뒤 `./Build-Moru.ps1 -PythonExe .venv/Scripts/python.exe`를 실행하세요. 실행 파일과 포터블 폴더가 `.build/dist`에 생겨요.

