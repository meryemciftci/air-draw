import cv2
import numpy as np

class Canvas:
    def __init__(self, width, height):
        self.width  = width
        self.height = height

        self.brush_color = (0, 0, 255)
        self.brush_size  = 5
        self.eraser_size = 30
        self.mode        = "pen"

        # Tüm çizim nesneleri burada tutulur
        self.objects = []

        # Aktif çizim için geçici nesne
        self.current_stroke  = None
        self.shape_start     = None
        self.prev_point      = None

        # Taşıma sistemi
        self.selected_obj_id = None
        self.drag_offset     = (0, 0)
        self.is_dragging     = False

    # ── Çizim ───────────────────────────────────────────

    def draw(self, point, is_drawing):
        if not is_drawing:
            # Çizimi sonlandır
            if self.current_stroke:
                self.objects.append(self.current_stroke)
                self.current_stroke = None
            self.prev_point  = None
            self.shape_start = None
            return

        x, y = point

        if self.mode == "pen":
            if self.current_stroke is None:
                self.current_stroke = {
                    "type":   "stroke",
                    "points": [],
                    "color":  self.brush_color,
                    "size":   self.brush_size,
                }
            if self.prev_point:
                self.current_stroke["points"].append((self.prev_point, (x, y)))
            self.prev_point = (x, y)

        elif self.mode == "eraser":
            # Eraser: üstüne gelen nesneleri sil
            self.objects = [
                obj for obj in self.objects
                if not self._object_near_point(obj, (x, y), self.eraser_size)
            ]
            self.current_stroke = None

        elif self.mode in ["rectangle", "circle"]:
            if self.shape_start is None:
                self.shape_start = (x, y)
            # Geçici şekil — finalize olmadan önce preview
            self.current_stroke = {
                "type":  self.mode,
                "start": self.shape_start,
                "end":   (x, y),
                "color": self.brush_color,
                "size":  self.brush_size,
            }

    def finalize_shape(self):
        if self.current_stroke and self.mode in ["rectangle", "circle"]:
            self.objects.append(self.current_stroke)
        self.current_stroke = None
        self.shape_start    = None

    # ── Taşıma ──────────────────────────────────────────

    def start_drag(self, point):
        """Parmağa en yakın nesneyi seç ve taşımaya başla."""
        x, y = point
        closest_id   = None
        closest_dist = float("inf")

        for i, obj in enumerate(self.objects):
            cx, cy = self._object_center(obj)
            dist   = ((x - cx)**2 + (y - cy)**2) ** 0.5
            if dist < closest_dist:
                closest_dist = dist
                closest_id   = i

        if closest_id is not None and closest_dist < 120:
            self.selected_obj_id = closest_id
            cx, cy = self._object_center(self.objects[closest_id])
            self.drag_offset = (x - cx, y - cy)
            self.is_dragging = True

    def update_drag(self, point):
        """Seçili nesneyi parmakla taşı."""
        if not self.is_dragging or self.selected_obj_id is None:
            return
        x, y = point
        obj  = self.objects[self.selected_obj_id]
        cx, cy = self._object_center(obj)

        # Hedef merkez
        target_x = x - self.drag_offset[0]
        target_y = y - self.drag_offset[1]
        dx = target_x - cx
        dy = target_y - cy

        self._move_object(obj, dx, dy)

    def end_drag(self):
        """Taşımayı bitir."""
        self.selected_obj_id = None
        self.is_dragging     = False
        self.drag_offset     = (0, 0)

    # ── Yardımcı ────────────────────────────────────────

    def _object_center(self, obj):
        if obj["type"] == "stroke":
            if not obj["points"]:
                return (0, 0)
            xs = [p[0][0] for p in obj["points"]] + [p[1][0] for p in obj["points"]]
            ys = [p[0][1] for p in obj["points"]] + [p[1][1] for p in obj["points"]]
            return (int(np.mean(xs)), int(np.mean(ys)))
        else:
            sx, sy = obj["start"]
            ex, ey = obj["end"]
            return ((sx + ex) // 2, (sy + ey) // 2)

    def _move_object(self, obj, dx, dy):
        if obj["type"] == "stroke":
            obj["points"] = [
                ((p[0][0] + dx, p[0][1] + dy),
                 (p[1][0] + dx, p[1][1] + dy))
                for p in obj["points"]
            ]
        else:
            sx, sy = obj["start"]
            ex, ey = obj["end"]
            obj["start"] = (sx + dx, sy + dy)
            obj["end"]   = (ex + dx, ey + dy)

    def _object_near_point(self, obj, point, radius):
        cx, cy = self._object_center(obj)
        x, y   = point
        return ((x - cx)**2 + (y - cy)**2) ** 0.5 < radius

    # ── Render ──────────────────────────────────────────

    def _draw_object(self, layer, obj, highlight=False):
        color = (0, 255, 255) if highlight else obj["color"]
        size  = obj["size"]

        if obj["type"] == "stroke":
            for p1, p2 in obj["points"]:
                cv2.line(layer, p1, p2, color, size)

        elif obj["type"] == "rectangle":
            cv2.rectangle(layer, obj["start"], obj["end"], color, size)
            if highlight:
                cv2.rectangle(layer, obj["start"], obj["end"], (0, 255, 255), 1)

        elif obj["type"] == "circle":
            sx, sy = obj["start"]
            ex, ey = obj["end"]
            radius = int(((ex - sx)**2 + (ey - sy)**2) ** 0.5)
            cv2.circle(layer, obj["start"], radius, color, size)

    def merge_with_frame(self, frame):
        layer = np.zeros((self.height, self.width, 3), dtype=np.uint8)

        # Tüm kayıtlı nesneleri çiz
        for i, obj in enumerate(self.objects):
            highlight = (i == self.selected_obj_id and self.is_dragging)
            self._draw_object(layer, obj, highlight)

        # Aktif çizilen nesneyi çiz (henüz kaydedilmedi)
        if self.current_stroke:
            self._draw_object(layer, self.current_stroke)

        # Birleştir
        mask = cv2.cvtColor(layer, cv2.COLOR_BGR2GRAY)
        _, mask = cv2.threshold(mask, 1, 255, cv2.THRESH_BINARY)
        frame_bg = cv2.bitwise_and(frame, frame, mask=cv2.bitwise_not(mask))
        return cv2.add(frame_bg, layer)

    # ── Diğer ───────────────────────────────────────────

    def clear(self):
        self.objects        = []
        self.current_stroke = None
        self.prev_point     = None
        self.shape_start    = None
        self.selected_obj_id = None
        self.is_dragging    = False

    def set_color(self, color):
        self.brush_color = color
        self.mode        = "pen"

    def set_mode(self, mode):
        self.mode        = mode
        self.prev_point  = None
        self.shape_start = None