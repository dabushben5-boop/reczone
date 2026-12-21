import os
import sys
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

from PySide6.QtCore import Qt, QProcess, QTimer
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QApplication, QComboBox, QFileDialog, QFrame, QHBoxLayout, QLabel,
    QMainWindow, QMessageBox, QPushButton, QSpinBox, QVBoxLayout, QWidget
)

APP_NAME = "RECZONE"
DARK = "#101014"
PANEL = "#191920"
PURPLE = "#9B5CFF"
MUTED = "#A7A2B3"


def find_ffmpeg():
    try:
        import imageio_ffmpeg
        path = imageio_ffmpeg.get_ffmpeg_exe()
        if path and Path(path).exists():
            return path
    except Exception:
        pass
    return shutil.which("ffmpeg")


class RecorderWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("RECZONE")
        self.setMinimumSize(760, 570)
        self.process = None
        self.started_at = None
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_elapsed)
        self.ffmpeg = find_ffmpeg()
        self.build_ui()
        self.refresh_status()

    def build_ui(self):
        self.setStyleSheet(f"""
            QMainWindow, QWidget {{ background: {DARK}; color: #F5F2FA; }}
            QFrame#panel {{ background: {PANEL}; border: 1px solid #30283D; border-radius: 16px; }}
            QLabel#muted {{ color: {MUTED}; }}
            QLabel#brand {{ color: white; font-size: 30px; font-weight: 900; letter-spacing: 2px; }}
            QLabel#accent {{ color: {PURPLE}; }}
            QComboBox, QSpinBox {{ background: #24232D; border: 1px solid #40364F; border-radius: 8px; padding: 9px; min-height: 22px; }}
            QPushButton {{ background: #292632; border: 1px solid #514263; border-radius: 10px; padding: 11px 16px; font-weight: 700; }}
            QPushButton:hover {{ border: 1px solid {PURPLE}; }}
            QPushButton#record {{ background: {PURPLE}; color: white; border: none; font-size: 15px; padding: 14px; }}
            QPushButton#record:disabled {{ background: #514763; color: #B7AEC5; }}
            QPushButton#stop {{ background: #3B202B; border: 1px solid #8D3D59; }}
        """)
        root = QWidget()
        layout = QVBoxLayout(root)
        layout.setContentsMargins(30, 26, 30, 26)
        layout.setSpacing(18)

        header = QHBoxLayout()
        brand = QLabel("RECZONE")
        brand.setObjectName("brand")
        sub = QLabel("SCREEN RECORDER")
        sub.setObjectName("accent")
        sub.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        header.addWidget(brand)
        header.addStretch()
        header.addWidget(sub)
        layout.addLayout(header)

        intro = QLabel("Capture your best moments.")
        intro.setStyleSheet("font-size: 17px; color: #C9C3D2;")
        layout.addWidget(intro)

        status_panel = QFrame()
        status_panel.setObjectName("panel")
        status_layout = QVBoxLayout(status_panel)
        status_layout.setContentsMargins(22, 18, 22, 18)
        status_top = QHBoxLayout()
        self.dot = QLabel("●")
        self.dot.setStyleSheet(f"color: {PURPLE}; font-size: 20px;")
        self.status_label = QLabel("READY TO RECORD")
        self.status_label.setStyleSheet("font-weight: 800; letter-spacing: 1px;")
        status_top.addWidget(self.dot)
        status_top.addWidget(self.status_label)
        status_top.addStretch()
        self.elapsed_label = QLabel("00:00:00")
        self.elapsed_label.setStyleSheet("font-size: 20px; font-weight: 800;")
        status_top.addWidget(self.elapsed_label)
        status_layout.addLayout(status_top)
        self.detail_label = QLabel("Your recording will be saved as an MP4 video.")
        self.detail_label.setObjectName("muted")
        status_layout.addWidget(self.detail_label)
        layout.addWidget(status_panel)

        settings = QFrame()
        settings.setObjectName("panel")
        form = QVBoxLayout(settings)
        form.setContentsMargins(22, 18, 22, 18)
        title = QLabel("RECORDING SETTINGS")
        title.setStyleSheet("font-size: 13px; font-weight: 900; color: #C9B2FF;")
        form.addWidget(title)

        row1 = QHBoxLayout()
        row1.addWidget(QLabel("Frame rate"))
        self.fps = QComboBox()
        self.fps.addItems(["30 FPS", "60 FPS"])
        row1.addWidget(self.fps)
        row1.addSpacing(20)
        row1.addWidget(QLabel("Quality"))
        self.quality = QComboBox()
        self.quality.addItems(["High", "Very High", "Maximum"])
        row1.addWidget(self.quality)
        form.addLayout(row1)

        row2 = QHBoxLayout()
        row2.addWidget(QLabel("Microphone"))
        self.mic = QComboBox()
        self.mic.addItem("No microphone audio")
        row2.addWidget(self.mic, 1)
        self.scan_button = QPushButton("Detect devices")
        self.scan_button.clicked.connect(self.detect_microphones)
        row2.addWidget(self.scan_button)
        form.addLayout(row2)

        self.output_label = QLabel(str(Path.home() / "Videos" / "RECZONE"))
        self.output_label.setObjectName("muted")
        self.output_label.setWordWrap(True)
        output_row = QHBoxLayout()
        output_row.addWidget(QLabel("Save folder"))
        output_row.addWidget(self.output_label, 1)
        self.folder_button = QPushButton("Choose folder")
        self.folder_button.clicked.connect(self.choose_folder)
        output_row.addWidget(self.folder_button)
        form.addLayout(output_row)
        layout.addWidget(settings)

        controls = QHBoxLayout()
        self.record_button = QPushButton("●   START RECORDING")
        self.record_button.setObjectName("record")
        self.record_button.clicked.connect(self.start_recording)
        self.stop_button = QPushButton("■   STOP")
        self.stop_button.setObjectName("stop")
        self.stop_button.clicked.connect(self.stop_recording)
        self.stop_button.setEnabled(False)
        controls.addWidget(self.record_button, 2)
        controls.addWidget(self.stop_button, 1)
        layout.addLayout(controls)

        self.footer = QLabel("FFmpeg engine: checking…")
        self.footer.setObjectName("muted")
        self.footer.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.footer)
        self.setCentralWidget(root)

    def refresh_status(self):
        if self.ffmpeg:
            self.footer.setText("FFmpeg engine: ready")
            self.detect_microphones()
        else:
            self.footer.setText("FFmpeg not found. Install FFmpeg or reinstall RECZONE.")
            self.record_button.setEnabled(False)

    def choose_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Choose recording folder", self.output_label.text())
        if folder:
            self.output_label.setText(folder)

    def detect_microphones(self):
        if not self.ffmpeg:
            return
        self.mic.clear()
        self.mic.addItem("No microphone audio")
        try:
            flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
            result = subprocess.run(
                [self.ffmpeg, "-hide_banner", "-list_devices", "true", "-f", "dshow", "-i", "dummy"],
                capture_output=True, text=True, timeout=8, creationflags=flags
            )
            output = (result.stderr or "") + (result.stdout or "")
            import re
            devices = re.findall(r'"([^"]+)"\s+\(audio\)', output, re.IGNORECASE)
            for device in dict.fromkeys(devices):
                self.mic.addItem(device)
            if len(devices) == 0:
                self.detail_label.setText("No microphone detected. Screen recording still works.")
        except Exception:
            self.detail_label.setText("Could not list microphones. Screen recording still works.")

    def start_recording(self):
        if not self.ffmpeg:
            QMessageBox.critical(self, "FFmpeg missing", "RECZONE could not find FFmpeg.")
            return
        folder = Path(self.output_label.text())
        try:
            folder.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            QMessageBox.critical(self, "Folder error", str(exc))
            return

        stamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        output = folder / f"RECZONE_{stamp}.mp4"
        fps = "60" if self.fps.currentIndex() == 1 else "30"
        crf = ["23", "19", "16"][self.quality.currentIndex()]
        args = [
            "-y", "-hide_banner", "-loglevel", "warning",
            "-f", "gdigrab", "-framerate", fps, "-draw_mouse", "1",
            "-i", "desktop"
        ]
        mic_name = self.mic.currentText()
        if self.mic.currentIndex() > 0:
            args += ["-f", "dshow", "-i", f"audio={mic_name}"]
            args += ["-map", "0:v:0", "-map", "1:a:0", "-c:a", "aac", "-b:a", "192k"]
        else:
            args += ["-map", "0:v:0", "-an"]
        args += ["-c:v", "libx264", "-preset", "veryfast", "-crf", crf, "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(output)]

        self.process = QProcess(self)
        self.process.setProgram(self.ffmpeg)
        self.process.setArguments(args)
        self.process.readyReadStandardError.connect(self.read_process_error)
        self.process.finished.connect(self.recording_finished)
        self.process.start()
        if not self.process.waitForStarted(3000):
            QMessageBox.critical(self, "Could not start", "FFmpeg could not start. Check your Windows permissions and FFmpeg installation.")
            self.process = None
            return

        self.started_at = datetime.now()
        self.timer.start(500)
        self.record_button.setEnabled(False)
        self.stop_button.setEnabled(True)
        self.status_label.setText("RECORDING")
        self.dot.setStyleSheet("color: #FF4D79; font-size: 20px;")
        self.detail_label.setText(f"Saving to: {output}")
        self.folder_button.setEnabled(False)
        self.scan_button.setEnabled(False)

    def read_process_error(self):
        if self.process:
            self.process.readAllStandardError()

    def update_elapsed(self):
        if self.started_at:
            seconds = int((datetime.now() - self.started_at).total_seconds())
            h, rem = divmod(seconds, 3600)
            m, s = divmod(rem, 60)
            self.elapsed_label.setText(f"{h:02}:{m:02}:{s:02}")

    def stop_recording(self):
        if self.process and self.process.state() != QProcess.NotRunning:
            self.process.terminate()
            if not self.process.waitForFinished(4000):
                self.process.kill()

    def recording_finished(self, exit_code, exit_status):
        was_recording = self.started_at is not None
        self.timer.stop()
        self.started_at = None
        self.process = None
        self.record_button.setEnabled(bool(self.ffmpeg))
        self.stop_button.setEnabled(False)
        self.folder_button.setEnabled(True)
        self.scan_button.setEnabled(True)
        self.status_label.setText("RECORDING SAVED" if exit_code == 0 else "RECORDING STOPPED")
        self.dot.setStyleSheet(f"color: {PURPLE}; font-size: 20px;")
        self.detail_label.setText("Your video is saved in the selected folder.")
        if was_recording and exit_code == 0:
            QMessageBox.information(self, "RECZONE", "Recording saved successfully.")

    def closeEvent(self, event):
        if self.process and self.process.state() != QProcess.NotRunning:
            answer = QMessageBox.question(self, "Recording in progress", "Stop the recording and exit RECZONE?")
            if answer != QMessageBox.Yes:
                event.ignore()
                return
            self.stop_recording()
        event.accept()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setFont(QFont("Segoe UI", 10))
    window = RecorderWindow()
    window.show()
    sys.exit(app.exec())
