import sys
import numpy as np
import sounddevice as sd
from PyQt5.QtWidgets import QApplication, QWidget, QVBoxLayout, QPushButton
import pyqtgraph as pg


class ContinuousSine(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Continuous Sine Wave (Audio + Display)")
        layout = QVBoxLayout(self)

        # Start/stop button
        self.button = QPushButton("Start / Stop")
        self.button.clicked.connect(self.toggle)
        layout.addWidget(self.button)

        # Plot widget
        self.plot = pg.PlotWidget()
        self.plot.setYRange(-1, 1)
        self.curve = self.plot.plot(pen="y")
        layout.addWidget(self.plot)

        # Signal parameters
        self.fs = 44100
        self.freq = 440
        self.blocksize = 1024
        self.running = False

        # Internal state for phase continuity
        self.phase = 0
        self.buffer = np.zeros(self.blocksize)

    def toggle(self):
        if self.running:
            self.stream.stop()
            self.running = False
        else:
            self.stream = sd.OutputStream(
                samplerate=self.fs,
                channels=1,
                blocksize=self.blocksize,
                callback=self.audio_callback,
            )
            self.stream.start()
            self.running = True

    def audio_callback(self, outdata, frames, time, status):
        if status:
            print("Status:", status)

        # Generate sine wave block with phase continuity
        t = (np.arange(frames) + self.phase) / self.fs
        y = np.sin(2 * np.pi * self.freq * t)
        outdata[:] = y.reshape(-1, 1)

        # Save for plotting
        self.buffer = y.copy()

        # Update plot (in GUI thread)
        self.curve.setData(self.buffer)
        self.phase += frames
        self.phase %= self.fs  # prevent overflow


if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = ContinuousSine()
    win.show()
    sys.exit(app.exec_())

