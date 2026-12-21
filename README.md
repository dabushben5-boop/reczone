# RECZONE

A Windows desktop screen recorder built with Python, PySide6 and FFmpeg.

## Features

- Record the full Windows desktop to MP4.
- Select 30 or 60 FPS.
- Choose High, Very High or Maximum video quality.
- Optional microphone capture through DirectShow.
- Choose the output folder.
- Dark interface with purple accents.
- FFmpeg is supplied by the `imageio-ffmpeg` Python package and bundled in the PyInstaller build.

## Requirements

- Windows 10 or Windows 11 (64-bit).
- Python 3.11 or newer for local builds.
- A working desktop session. This first version does not capture UAC-secure desktops.

## Run from source

1. Install Python 3.11+.
2. Open Command Prompt in this folder.
3. Run:

```bat
py -3 -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python main.py
```

## Build the Windows application locally

Double-click `build_windows.bat`. The portable app is created in `dist\RECZONE\RECZONE.exe`.

## Download the Windows installer

Every push to `main` starts the GitHub Actions Windows build. When it succeeds:

1. Open the repository's **Actions** tab.
2. Open the latest **Build RECZONE for Windows** run.
3. Under **Artifacts**, download **RECZONE-Windows-Installer**.
4. Extract the artifact and run `RECZONE-Setup.exe`.

## Audio note

This version supports an optional microphone selected from Windows DirectShow audio devices. It does not yet capture desktop/system audio. Leave the microphone set to "No microphone audio" for silent video capture.

## Troubleshooting

- If no microphone appears, click **Detect devices** and check that Windows grants microphone access to desktop apps.
- If FFmpeg cannot start, try launching RECZONE again and check Windows security software.
- Recordings are saved as timestamped MP4 files in the selected folder.
