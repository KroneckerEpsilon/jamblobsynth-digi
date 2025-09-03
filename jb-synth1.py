import sys
import numpy as np
import sounddevice as sd
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QComboBox, QLabel, QSizePolicy, QGroupBox
)
from PyQt5.QtCore import Qt, QTimer
import pyqtgraph as pg

class SineApp(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Sine Wave Synth")
        self.resize(600, 400)

        # --- Main layout ---
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(5,5,5,5)
        self.setLayout(main_layout)

        # --- Top bar layout ---
        top_bar = QHBoxLayout()
        top_bar_widget = QWidget()
        top_bar_widget.setLayout(top_bar)
        top_bar_widget.setFixedHeight(100)
        main_layout.addWidget(top_bar_widget)

        # --- Left: Size selector ---
        size_layout = QVBoxLayout()
        size_label = QLabel("Device Size:")
        size_label.setAlignment(Qt.AlignCenter)
        self.size_selector = QComboBox()
        self.size_selector.addItems(["600x400", "1200x800", "1800x1200"])
        self.size_selector.currentTextChanged.connect(self.change_size)
        size_layout.addWidget(size_label)
        size_layout.addWidget(self.size_selector)
        size_container = QWidget()
        size_container.setLayout(size_layout)
        size_container.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        top_bar.addWidget(size_container)

        # --- Middle: Play/Stop button ---
        self.play_button = QPushButton("Play 440 Hz Sine Wave")
        self.play_button.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.play_button.setMaximumHeight(40)
        self.play_button.clicked.connect(self.toggle_playback)
        top_bar.addWidget(self.play_button)

        # --- Right: Plot ---
        self.plot_widget = pg.PlotWidget()
        self.plot_widget.showGrid(x=True, y=True)
        self.plot_widget.setMenuEnabled(False)
        self.plot_widget.setMouseEnabled(x=False, y=False)
        self.plot_widget.hideAxis('bottom')
        self.plot_widget.hideAxis('left')
        self.curve = self.plot_widget.plot(pen='y')
        self.plot_widget.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        top_bar.addWidget(self.plot_widget)

        # --- Timer for plot update ---
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_plot)

        # --- Audio and plotting ---
        self.fs = 44100
        self.buffer_size = 1024
        self.phase = 0
        self.running = False
        self.freq = 440
        self.y_buffer = np.zeros(self.buffer_size*5)
        self.stream = None

        # --- Content Box For Filters etc --- 
        content1 = QHBoxLayout()
        content1_widget = QWidget()
        content1_widget.setLayout(content1)
        main_layout.addWidget(content1_widget)
        
        wav_layout = QVBoxLayout()
        wav_label = QLabel("Waveform")
        wav_label.setMaximumHeight(40)
        wav_label.setAlignment(Qt.AlignCenter)
        wav_box = QGroupBox()
        wav_layout.addWidget(wav_label)
        wav_layout.addWidget(wav_box)
        wav_container = QWidget()
        wav_container.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        wav_container.setLayout(wav_layout)
        content1.addWidget(wav_container)
    
        env_layout = QVBoxLayout()
        env_label = QLabel("Envelope")
        env_label.setMaximumHeight(40)
        env_label.setAlignment(Qt.AlignCenter)
        env_box = QGroupBox()
        env_layout.addWidget(env_label)
        env_layout.addWidget(env_box)
        env_container = QWidget()
        env_container.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        env_container.setLayout(env_layout)
        content1.addWidget(env_container)
    
        content2 = QHBoxLayout()
        content2_widget = QWidget()
        content2_widget.setLayout(content2)
        main_layout.addWidget(content2_widget)
    
        flt_layout = QVBoxLayout()
        flt_label = QLabel("Filtering")
        flt_label.setMaximumHeight(40)
        flt_label.setAlignment(Qt.AlignCenter)
        flt_box = QGroupBox()
        flt_layout.addWidget(flt_label)
        flt_layout.addWidget(flt_box)
        flt_container = QWidget()
        flt_container.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        flt_container.setLayout(flt_layout)
        content2.addWidget(flt_container)
        
        lfo_layout = QVBoxLayout()
        lfo_label = QLabel("LFO")
        lfo_label.setMaximumHeight(40)
        lfo_label.setAlignment(Qt.AlignCenter)
        lfo_box = QGroupBox()
        lfo_layout.addWidget(lfo_label)
        lfo_layout.addWidget(lfo_box)
        lfo_container = QWidget()
        lfo_container.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        lfo_container.setLayout(lfo_layout)
        content2.addWidget(lfo_container)


    def change_size(self, text):
        w, h = map(int, text.split('x'))
        self.resize(w, h)

    def toggle_playback(self):
        if not self.running:
            self.running = True
            self.play_button.setText("Stop")
            self.stream = sd.OutputStream(channels=1, callback=self.audio_callback, samplerate=self.fs, blocksize=self.buffer_size)
            self.stream.start()
            self.timer.start(30)
        else:
            self.running = False
            self.play_button.setText("Play 440 Hz Sine Wave")
            self.timer.stop()
            if self.stream:
                self.stream.stop()
                self.stream.close()
                self.stream = None

    def audio_callback(self, outdata, frames, time, status):
        t = np.arange(frames) / self.fs
        y = np.sin(2 * np.pi * self.freq * t + self.phase)
        self.phase += 2 * np.pi * self.freq * frames / self.fs
        self.phase = self.phase % (2 * np.pi)
        outdata[:] = y.reshape(-1, 1)

        # Update ring buffer for plotting
        self.y_buffer = np.roll(self.y_buffer, -frames)
        self.y_buffer[-frames:] = y

    def update_plot(self):
        self.curve.setData(self.y_buffer)

if __name__ == '__main__':
    app = QApplication(sys.argv)
    win = SineApp()
    win.show()
    sys.exit(app.exec_())

