[한국어](README.md) · [English](README.en.md) · [日本語](README.ja.md) · [简体中文](README.zh-CN.md)

# Moru · A Windows desktop companion

**Windows 10 / 11 · x64 · v0.1.19**　[EXE](https://github.com/breadhun0814/moru-desktop-pet/releases/download/v0.1.19/Moru-Windows-x64.exe) · [Portable ZIP](https://github.com/breadhun0814/moru-desktop-pet/releases/download/v0.1.19/Moru-Windows-x64-Portable.zip) · [SHA-256](https://github.com/breadhun0814/moru-desktop-pet/releases/download/v0.1.19/SHA256SUMS.txt)

Moru gives you a little company during long sessions at the computer. Your pixel pet can also find files, keep track of dates and take care of small desktop tasks.

![Moru, Dubu, Seolgi, Podongi, Bori](art-source/friends.gif)

## Moru in action

Right-click Moru, open **Chat** and enter “Trip”. Choose a result to see its path and file actions. To set an alarm, try “Alarm in 10 minutes”.

| Right-click menu | Filename search |
|:---:|:---:|
| <img src="art-source/screens/en-menu.png" width="180" alt="Right-click menu"> | <img src="art-source/screens/en-chat.png" width="370" alt="Filename search"> |

### Calendar and countdowns

![Calendar and countdowns](art-source/screens/en-calendar.png)

## Start here

1. Download the EXE above and run it. For the portable edition, extract the entire ZIP and run `Moru.exe`. Quit older versions first.
2. Right-click the pet and choose **설정 → 표시 언어 → English → 저장**. Your choice is saved on this PC. Open **Settings → Choose a pet** to switch characters.
3. Drag the pet to move it. Right-click **Playground**, pick a prop and drop your pet onto it. Drag the pet away to stop. Restore a hidden pet with **Ctrl+Alt+M** or the tray icon.

| Pet | Try this |
|---|---|
| Moru · cat | Nap in the cat tree, run on the wheel or follow a feather wand. |
| Dubu · Maltese | Jump a hurdle, tug a rope or sniff out treats. |
| Seolgi · baby penguin | Slide down the ice, fish or visit the hot spring. |
| Podongi · seal pup | Surf, balance a ball or nap in a shell. |
| Bori · fennec fox | Ride a flying carpet, hunt fireflies or rest in a moonlit tent. |

## What Moru does

- **Actions and music.** Each pet has 70 actions and 24 music animations. After 30 idle seconds, pets can roam, climb and play. In Music settings, select your player or browser and enable automatic detection. Audio is analyzed locally. Ordinary videos may trigger it too.
- **Find files.** Open Chat → This PC and enter a filename or `find report`. Browse ten results at a time, sorted by name, modification date or size. Select a file to open it, open its folder, copy its path or make a desktop copy. An optional multilingual E5 model compares filename meanings locally. This step does not read file contents.
- **ChatGPT.** Under Settings → AI subscription → Manage accounts, sign in, authorize access and test the connection. Choose ChatGPT in chat to send messages to the service. Local filename search works without an account. In local mode, try an exact action name such as `Jump`. Advanced alarm and document commands still use Korean. The bundled voice reads Korean.
- **Plan your day.** Use Calendar for anniversaries, countdowns, date ranges and yearly reminders. Set a focus timer in hours, minutes and seconds. Download alerts monitor the Downloads folder. Other app alerts need the separate Windows notification component and permission.
- **Desktop controls.** Mischief mode moves file and folder icons on the current monitor. Arrange desktop icons sorts folders first, then files by name. Both preserve paths and skip the Recycle Bin. If blocked, right-click the desktop → View → clear **Auto arrange icons**. Screen capture and Task Manager open the Windows tools.

## Develop

Use Windows x64 with Python 3.12. Run `./Setup-Moru.ps1` in PowerShell, then `Start-Moru.cmd`. Run `./Get-FilenameSearchModel.ps1` to add semantic filename search. See [developer notes in Korean](HANDOFF.md) for builds and testing.
