import math
import random
from PyQt6.QtWidgets import QWidget
from PyQt6.QtGui import QPainter, QColor, QRadialGradient, QPen, QBrush
from PyQt6.QtCore import QTimer, Qt, pyqtProperty
from utils.logger import get_logger

logger = get_logger("ui_orb")

class AnimatedOrb(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(180, 180)
        
        # State: idle, listening, processing, speaking
        self.state = "idle"
        self.phase = 0.0
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_animation)
        self.timer.start(30) # ~33 FPS for smooth animations
        
        # Cache speaking wave heights
        self.wave_heights = [0.0] * 5

    def set_state(self, state: str):
        """Sets the active animation state."""
        state_clean = state.lower().strip()
        if state_clean in ["idle", "listening", "processing", "speaking"]:
            if self.state != state_clean:
                self.state = state_clean
                logger.debug(f"Orb visual state set to: {self.state}")
                self.update()

    def update_animation(self):
        """Updates animation frame counters and parameters."""
        self.phase += 0.05
        if self.phase > 2 * math.pi:
            self.phase -= 2 * math.pi
            
        if self.state == "speaking":
            # Randomize wave patterns slightly
            for i in range(len(self.wave_heights)):
                self.wave_heights[i] = random.uniform(5.0, 30.0)
                
        self.update() # Triggers paintEvent

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        width = self.width()
        height = self.height()
        center_x = width // 2
        center_y = height // 2
        
        # Max radius that fits safely
        max_radius = min(center_x, center_y) - 15

        if self.state == "idle":
            # Gentle pulsing breath
            pulse = math.sin(self.phase * 2) * 6
            radius = max_radius * 0.45 + pulse
            
            # Draw outer faint halo
            halo_grad = QRadialGradient(center_x, center_y, radius * 1.5)
            halo_grad.setColorAt(0.0, QColor(0, 240, 255, 30))
            halo_grad.setColorAt(0.8, QColor(0, 240, 255, 5))
            halo_grad.setColorAt(1.0, QColor(0, 240, 255, 0))
            painter.setBrush(QBrush(halo_grad))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawEllipse(center_x - int(radius * 1.5), center_y - int(radius * 1.5), int(radius * 3), int(radius * 3))

            # Draw core
            core_grad = QRadialGradient(center_x, center_y, radius)
            core_grad.setColorAt(0.0, QColor(0, 240, 255, 200))
            core_grad.setColorAt(0.6, QColor(0, 150, 255, 120))
            core_grad.setColorAt(1.0, QColor(0, 50, 150, 0))
            painter.setBrush(QBrush(core_grad))
            painter.drawEllipse(center_x - int(radius), center_y - int(radius), int(radius * 2), int(radius * 2))

        elif self.state == "listening":
            # Rapid heart pulse + expanding ripple rings
            pulse = math.sin(self.phase * 4) * 8
            radius = max_radius * 0.5 + pulse
            
            # Ripple rings
            for i in range(3):
                ripple_phase = self.phase * 2 + (i * (math.pi / 3))
                ripple_radius = radius + (ripple_phase % 1.0) * (max_radius - radius)
                alpha = int(255 * (1.0 - (ripple_phase % 1.0)))
                
                pen = QPen(QColor(0, 240, 255, max(0, alpha)), 2)
                painter.setPen(pen)
                painter.setBrush(Qt.BrushStyle.NoBrush)
                painter.drawEllipse(
                    center_x - int(ripple_radius), 
                    center_y - int(ripple_radius), 
                    int(ripple_radius * 2), 
                    int(ripple_radius * 2)
                )

            # Core
            core_grad = QRadialGradient(center_x, center_y, radius)
            # Use cyan/magenta warning style
            core_grad.setColorAt(0.0, QColor(0, 240, 255, 230))
            core_grad.setColorAt(0.7, QColor(255, 0, 127, 100))
            core_grad.setColorAt(1.0, QColor(0, 0, 0, 0))
            painter.setBrush(QBrush(core_grad))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawEllipse(center_x - int(radius), center_y - int(radius), int(radius * 2), int(radius * 2))

        elif self.state == "processing":
            # Spinning orbits
            radius = max_radius * 0.5
            
            # Spinning arc rings
            pen = QPen(QColor(0, 240, 255, 180), 3)
            painter.setPen(pen)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            
            angle = int(math.degrees(self.phase * 2))
            painter.drawArc(
                center_x - int(radius * 1.2), 
                center_y - int(radius * 1.2), 
                int(radius * 2.4), 
                int(radius * 2.4), 
                angle * 16, 
                60 * 16
            )
            
            pen2 = QPen(QColor(255, 0, 127, 180), 3)
            painter.setPen(pen2)
            painter.drawArc(
                center_x - int(radius * 1.3), 
                center_y - int(radius * 1.3), 
                int(radius * 2.6), 
                int(radius * 2.6), 
                (angle + 180) * 16, 
                80 * 16
            )

            # Core (soft rotating breath)
            core_grad = QRadialGradient(center_x, center_y, radius)
            core_grad.setColorAt(0.0, QColor(0, 240, 255, 180))
            core_grad.setColorAt(0.8, QColor(0, 80, 180, 50))
            core_grad.setColorAt(1.0, QColor(0, 0, 0, 0))
            painter.setBrush(QBrush(core_grad))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawEllipse(center_x - int(radius), center_y - int(radius), int(radius * 2), int(radius * 2))

        elif self.state == "speaking":
            # Oscillating waves inside the circle + pulsing core
            radius = max_radius * 0.5
            
            # Pulse core with speech waves
            avg_wave = sum(self.wave_heights) / len(self.wave_heights)
            dynamic_radius = radius + (avg_wave / 2.0)
            
            core_grad = QRadialGradient(center_x, center_y, dynamic_radius)
            core_grad.setColorAt(0.0, QColor(255, 0, 127, 200)) # Glowing pink
            core_grad.setColorAt(0.7, QColor(0, 240, 255, 100))
            core_grad.setColorAt(1.0, QColor(0, 0, 0, 0))
            painter.setBrush(QBrush(core_grad))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawEllipse(
                center_x - int(dynamic_radius), 
                center_y - int(dynamic_radius), 
                int(dynamic_radius * 2), 
                int(dynamic_radius * 2)
            )

            # Oscillating vertical lines centered in the orb
            bars_count = len(self.wave_heights)
            spacing = 15
            start_x = center_x - ((bars_count - 1) * spacing) // 2
            
            pen = QPen(QColor(255, 255, 255, 220), 4, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap)
            painter.setPen(pen)
            
            for i in range(bars_count):
                x = start_x + (i * spacing)
                h_offset = self.wave_heights[i]
                painter.drawLine(x, int(center_y - h_offset), x, int(center_y + h_offset))
