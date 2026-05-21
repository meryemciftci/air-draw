import cv2
import numpy as np

class Canvas:
    def __init__(self, width, height):
        self.width = width
        self.height = height

        # Şeffaf çizim katmanı (siyah = şeffaf)
        self.drawing_layer = np.zeros((height, width, 3), dtype=np.uint8)  #np.zeros → Tamamen siyah bir görüntü oluşturur.

        # Çizim ayarları
        self.brush_color = (0, 0, 255)   # Başlangıç rengi: Kırmızı (BGR)
        self.brush_size = 5
        self.eraser_size = 30

        # Mod: "pen", "eraser", "rectangle", "circle"
        self.mode = "pen"

        # Çizgi için önceki nokta
        self.prev_point = None

        # Şekil çizimi için başlangıç noktası
        self.shape_start = None

        # Şekil çizilirken geçici layer (titreme önlemek için)
        self.temp_layer = None

    def draw(self, point, is_drawing):  # Mod'a Göre Çizim
        """
        Parmak koordinatına göre çizim yapar.
        is_drawing=True → çiz, False → kalemi kaldır
        """
        if not is_drawing:
            self.prev_point = None  
            self.shape_start = None
            self.temp_layer = None
            return

        x, y = point

        if self.mode == "pen":
            if self.prev_point:
                cv2.line(self.drawing_layer,
                         self.prev_point, (x, y), #prev_point olmazsa sadece nokta koyar, çizgi olmaz.
                         self.brush_color, self.brush_size)
            self.prev_point = (x, y)

        elif self.mode == "eraser":
            cv2.circle(self.drawing_layer,
                       (x, y), self.eraser_size, #Parmağın olduğu yere siyah daire çizer = o alanı siler.
                       (0, 0, 0), -1)  # -1 = içini doldur
            self.prev_point = None

        elif self.mode in ["rectangle", "circle"]:
            if self.shape_start is None:
                self.shape_start = (x, y)
                self.temp_layer = self.drawing_layer.copy()  # Anlık snapshot al

            # Geçici layer üzerine çiz (her frame temizlensin)
            temp = self.temp_layer.copy()

            if self.mode == "rectangle":
                cv2.rectangle(temp, self.shape_start, (x, y),
                              self.brush_color, self.brush_size)
            elif self.mode == "circle":
                # Başlangıç noktasından mevcut noktaya yarıçap hesapla
                radius = int(((x - self.shape_start[0])**2 +
                               (y - self.shape_start[1])**2) ** 0.5)
                cv2.circle(temp, self.shape_start,
                           radius, self.brush_color, self.brush_size)

            self.drawing_layer = temp

    def finalize_shape(self):
        """
        Şekil çizimini tamamla (parmak kaldırılınca çağrılır).
        """
        self.shape_start = None
        self.temp_layer = None

    def clear(self):
        """Canvas'ı tamamen temizle."""
        self.drawing_layer = np.zeros(
            (self.height, self.width, 3), dtype=np.uint8
        )
        self.prev_point = None

    def set_color(self, color):
        """Renk değiştir. color = (B, G, R)"""
        self.brush_color = color
        self.mode = "pen"

    def set_mode(self, mode):
        """Mod değiştir: pen / eraser / rectangle / circle"""
        self.mode = mode
        self.prev_point = None
        self.shape_start = None

    def merge_with_frame(self, frame):
        """
        Çizim katmanını kamera görüntüsüyle birleştir.
        Sadece çizili olan pikseller görünsün (siyah = şeffaf).
        """
        # Çizim olan pikselleri bul (siyah değil)
        mask = cv2.cvtColor(self.drawing_layer, cv2.COLOR_BGR2GRAY)
        _, mask = cv2.threshold(mask, 1, 255, cv2.THRESH_BINARY)

        # Kamera görüntüsünde çizim olan yerleri sil
        frame_bg = cv2.bitwise_and(frame, frame,
                                   mask=cv2.bitwise_not(mask))

        # Çizim katmanını ekle
        result = cv2.add(frame_bg, self.drawing_layer)
        return result