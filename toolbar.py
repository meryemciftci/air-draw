import cv2
import numpy as np

class Toolbar:
    def __init__(self, width):
        self.width = width
        self.height = 60  # Tek satır yeterli artık
        self.selected = "pen"

        self.tools = [
            ("pen",       "Kalem"),
            ("eraser",    "Silgi"),
            ("rectangle", "Kare"),
            ("circle",    "Daire"),
            ("clear",     "Temizle"),
        ]

        self.colors = [
            (0,   0,   255),  # Kırmızı
            (0,   255, 0  ),  # Yeşil
            (255, 0,   0  ),  # Mavi
            (0,   255, 255),  # Sarı
            (255, 0,   255),  # Mor
            (255, 255, 255),  # Beyaz
        ]

        self.selected_color = (0, 0, 255)

        self.tool_btn_w = 90
        self.color_btn_w = 40
        self.btn_h = 44
        self.padding = 6

        self._calculate_buttons()

    def _calculate_buttons(self):
        # Araç butonları solda
        self.tool_buttons = []
        for i, (name, label) in enumerate(self.tools):
            x1 = self.padding + i * (self.tool_btn_w + self.padding)
            y1 = 8
            x2 = x1 + self.tool_btn_w
            y2 = y1 + self.btn_h
            self.tool_buttons.append({
                "name": name,
                "label": label,
                "coords": (x1, y1, x2, y2)
            })

        # Renk butonları araçların hemen sağında
        tools_end_x = self.padding + len(self.tools) * (self.tool_btn_w + self.padding) + 10

        self.color_buttons = []
        for i, color in enumerate(self.colors):
            x1 = tools_end_x + i * (self.color_btn_w + self.padding)
            y1 = 10
            x2 = x1 + self.color_btn_w
            y2 = y1 + self.btn_h - 4
            self.color_buttons.append({
                "color": color,
                "coords": (x1, y1, x2, y2)
            })

    def draw(self, frame):
        # Toolbar arka planı
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (self.width, self.height),
                      (30, 30, 30), -1)
        cv2.addWeighted(overlay, 0.75, frame, 0.25, 0, frame)

        # Araç butonları
        for btn in self.tool_buttons:
            x1, y1, x2, y2 = btn["coords"]
            is_selected = (btn["name"] == self.selected)

            bg_color     = (80, 80, 80)    if is_selected else (50, 50, 50)
            border_color = (0, 255, 255)   if is_selected else (120, 120, 120)
            border_thick = 2               if is_selected else 1

            cv2.rectangle(frame, (x1, y1), (x2, y2), bg_color, -1)
            cv2.rectangle(frame, (x1, y1), (x2, y2), border_color, border_thick)
            cv2.putText(frame, btn["label"],
                        (x1 + 8, y1 + 28),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.5, (255, 255, 255), 1)

        # Ayırıcı çizgi
        sep_x = self.padding + len(self.tools) * (self.tool_btn_w + self.padding) + 4
        cv2.line(frame, (sep_x, 8), (sep_x, self.height - 8),
                 (100, 100, 100), 1)

        # Renk butonları
        for btn in self.color_buttons:
            x1, y1, x2, y2 = btn["coords"]
            is_selected = (btn["color"] == self.selected_color)

            cv2.rectangle(frame, (x1, y1), (x2, y2), btn["color"], -1)
            border = (255, 255, 255) if is_selected else (70, 70, 70)
            thick  = 3               if is_selected else 1
            cv2.rectangle(frame, (x1, y1), (x2, y2), border, thick)

        return frame

    def check_click(self, point, canvas):
        x, y = point
        if y > self.height:
            return False

        for btn in self.tool_buttons:
            x1, y1, x2, y2 = btn["coords"]
            if x1 <= x <= x2 and y1 <= y <= y2:
                if btn["name"] == "clear":
                    canvas.clear()
                else:
                    self.selected = btn["name"]
                    canvas.set_mode(btn["name"])
                return True

        for btn in self.color_buttons:
            x1, y1, x2, y2 = btn["coords"]
            if x1 <= x <= x2 and y1 <= y <= y2:
                self.selected_color = btn["color"]
                canvas.set_color(btn["color"])
                self.selected = "pen"
                return True

        return False

    def is_in_toolbar(self, point):
        _, y = point
        return y <= self.height