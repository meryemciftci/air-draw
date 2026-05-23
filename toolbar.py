import cv2
import numpy as np
import time

class Toolbar:
    def __init__(self, width):
        self.width = width
        self.height = 60
        self.selected = "pen"

        self.tools = [
            ("pen",       "Kalem"),
            ("eraser",    "Silgi"),
            ("rectangle", "Kare"),
            ("circle",    "Daire"),
            ("move",      "Tasi"), 
            ("clear",     "Temizle"),
        ]

        self.colors = [
            (0,   0,   255),
            (0,   255, 0  ),
            (255, 0,   0  ),
            (0,   255, 255),
            (255, 0,   255),
            (255, 255, 255),
        ]

        self.selected_color = (0, 0, 255)

        self.tool_btn_w = 90
        self.color_btn_w = 40
        self.btn_h = 44
        self.padding = 6

        # Hover takibi
        self.hover_btn_id  = None   # Hangi butonun üzerinde
        self.hover_start   = 0.0    # Ne zaman başladı
        self.hover_duration = 1.0   # Kaç saniye tutunca seçilsin

        self._calculate_buttons()

    def _calculate_buttons(self):
        self.tool_buttons = []
        for i, (name, label) in enumerate(self.tools):
            x1 = self.padding + i * (self.tool_btn_w + self.padding)
            y1 = 8
            x2 = x1 + self.tool_btn_w
            y2 = y1 + self.btn_h
            self.tool_buttons.append({
                "id":     f"tool_{name}",
                "name":   name,
                "label":  label,
                "coords": (x1, y1, x2, y2)
            })

        tools_end_x = self.padding + len(self.tools) * (self.tool_btn_w + self.padding) + 10
        self.color_buttons = []
        for i, color in enumerate(self.colors):
            x1 = tools_end_x + i * (self.color_btn_w + self.padding)
            y1 = 10
            x2 = x1 + self.color_btn_w
            y2 = y1 + self.btn_h - 4
            self.color_buttons.append({
                "id":     f"color_{i}",
                "color":  color,
                "coords": (x1, y1, x2, y2)
            })

    def _get_hover_progress(self):
        """0.0 ile 1.0 arasında dolum ilerlemesi döndür."""
        if self.hover_btn_id is None:
            return 0.0
        elapsed = time.time() - self.hover_start
        return min(elapsed / self.hover_duration, 1.0)

    def _draw_progress_arc(self, frame, cx, cy, radius, progress, color):
        """Butonun merkezine dairesel dolum animasyonu çiz."""
        if progress <= 0:
            return
        angle = int(360 * progress)
        # Arka plan halkası
        cv2.ellipse(frame, (cx, cy), (radius, radius),
                    -90, 0, 360, (60, 60, 60), 2)
        # Dolum halkası
        cv2.ellipse(frame, (cx, cy), (radius, radius),
                    -90, 0, angle, color, 3)

    def draw(self, frame):
        # Toolbar arka planı
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (self.width, self.height),
                      (30, 30, 30), -1)
        cv2.addWeighted(overlay, 0.75, frame, 0.25, 0, frame)

        progress = self._get_hover_progress()

        # Araç butonları
        for btn in self.tool_buttons:
            x1, y1, x2, y2 = btn["coords"]
            is_selected  = (btn["name"] == self.selected)
            is_hovered   = (btn["id"]   == self.hover_btn_id)

            bg_color     = (80, 80, 80)  if is_selected else (50, 50, 50)
            border_color = (0, 255, 255) if is_selected else (120, 120, 120)
            border_thick = 2             if is_selected else 1

            cv2.rectangle(frame, (x1, y1), (x2, y2), bg_color, -1)
            cv2.rectangle(frame, (x1, y1), (x2, y2), border_color, border_thick)
            cv2.putText(frame, btn["label"],
                        (x1 + 8, y1 + 28),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.5, (255, 255, 255), 1)

            # Hover animasyonu
            if is_hovered and progress > 0:
                cx = (x1 + x2) // 2
                cy = (y1 + y2) // 2
                self._draw_progress_arc(frame, cx, cy, 18, progress, (0, 255, 255))

        # Ayırıcı
        sep_x = self.padding + len(self.tools) * (self.tool_btn_w + self.padding) + 4
        cv2.line(frame, (sep_x, 8), (sep_x, self.height - 8),
                 (100, 100, 100), 1)

        # Renk butonları
        for btn in self.color_buttons:
            x1, y1, x2, y2 = btn["coords"]
            is_selected = (btn["color"] == self.selected_color)
            is_hovered  = (btn["id"]    == self.hover_btn_id)

            cv2.rectangle(frame, (x1, y1), (x2, y2), btn["color"], -1)
            border = (255, 255, 255) if is_selected else (70, 70, 70)
            thick  = 3               if is_selected else 1
            cv2.rectangle(frame, (x1, y1), (x2, y2), border, thick)

            # Hover animasyonu
            if is_hovered and progress > 0:
                cx = (x1 + x2) // 2
                cy = (y1 + y2) // 2
                self._draw_progress_arc(frame, cx, cy, 16, progress, (255, 255, 255))

        return frame

    def update_hover(self, point, canvas):
        """
        Her frame çağrılır.
        Parmak bir butonun üzerinde yeterince durursa seçer.
        """
        if point is None:
            self.hover_btn_id = None
            return

        x, y = point
        if y > self.height:
            self.hover_btn_id = None
            return

        found_id = None

        # Araç butonlarını kontrol et
        for btn in self.tool_buttons:
            x1, y1, x2, y2 = btn["coords"]
            if x1 <= x <= x2 and y1 <= y <= y2:
                found_id = btn["id"]
                break

        # Renk butonlarını kontrol et
        if found_id is None:
            for btn in self.color_buttons:
                x1, y1, x2, y2 = btn["coords"]
                if x1 <= x <= x2 and y1 <= y <= y2:
                    found_id = btn["id"]
                    break

        # Farklı butona geçildiyse sıfırla
        if found_id != self.hover_btn_id:
            self.hover_btn_id = found_id
            self.hover_start  = time.time()
            return

        # Aynı buton — doldu mu?
        if found_id and self._get_hover_progress() >= 1.0:
            self._apply_selection(found_id, canvas)
            self.hover_btn_id = None  # Sıfırla, tekrar seçmesin

    def _apply_selection(self, btn_id, canvas):
        """Seçimi uygula."""
        for btn in self.tool_buttons:
            if btn["id"] == btn_id:
                if btn["name"] == "clear":
                    canvas.clear()
                else:
                    self.selected = btn["name"]
                    canvas.set_mode(btn["name"])
                return

        for btn in self.color_buttons:
            if btn["id"] == btn_id:
                self.selected_color = btn["color"]
                canvas.set_color(btn["color"])
                self.selected = "pen"
                return

    def is_in_toolbar(self, point):
        _, y = point
        return y <= self.height