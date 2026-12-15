# 모루 알림 마중 구성 요소

모루의 EXE나 포터블 앱에서 Windows 알림 센터의 알림을 받으려면 이 구성 요소를 같은 Windows 사용자 계정에 설치합니다. Windows 패키지에 선언한 `userNotificationListener` 권한을 사용하며, 권한 동의는 모루 설정에서 시작합니다. [Windows 알림 수신기 문서](https://learn.microsoft.com/en-us/windows/apps/develop/notifications/app-notifications/notification-listener)

저장소 루트에서 Windows PowerShell로 실행합니다.

```powershell
.\packaging\notification_bridge\Build-NotificationBridge.ps1 -BuildRoot .\.build\notifications
```

개발자 모드가 켜진 테스트 PC에서는 아래 명령으로 현재 계정에 등록합니다. 이후 모루 설정에서 Windows 알림 접근을 허용하고 테스트 앱 알림을 한 번 보내 목록에 표시되는지 확인하세요. 앱을 선택한 뒤 새 알림을 한 번 더 보내 말풍선을 확인합니다.

```powershell
Add-AppxPackage -Register .\.build\notifications\stage\AppxManifest.xml
```

배포하는 경우 빌드에 Windows SDK `makeappx.exe` 경로를 `-MakeAppxExe`로 전달합니다. 출력된 `Moru-NotificationBridge-x64.msix`를 배포용 코드 서명 인증서로 서명하고 배포하세요. 패키지 매니페스트의 `Identity Publisher`는 서명 인증서의 Subject와 일치해야 합니다. [MSIX 서명 문서](https://learn.microsoft.com/en-us/windows/msix/package/sign-msix-package-guide)

구성 요소는 Windows에 남아 있는 알림에서 앱을 찾아 목록에 추가합니다. 시작 당시 알림은 말풍선을 띄우지 않습니다. 모루는 선택한 앱의 새 알림 문구만 받고 앱 선택과 모루 알람 예약을 로컬 설정에 보관합니다.
