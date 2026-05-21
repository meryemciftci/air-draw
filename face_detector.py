import mediapipe as mp
import cv2

class FaceDetector:
    def __init__(self):
        self.mp_face = mp.solutions.face_detection
        self.face_detection = self.mp_face.FaceDetection(
            model_selection=0,  #Yakın mesafe modeli
            min_detection_confidence=0.6
        )
        self.mp_draw = mp.solutions.drawing_utils

    def find_faces(self, frame, draw=True):  #Yüzleri Bul
        """
        Karedeki yüzleri tespit eder.
        Her yüz için (x, y, w, h) koordinatlarını döndürür.
        """
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        self.results = self.face_detection.process(rgb)

        face_boxes = []
        h, w, _ = frame.shape

        if self.results.detections:
            for detection in self.results.detections:
                bbox = detection.location_data.relative_bounding_box

                # Normalize koordinatları piksel koordinatına çevir
                x = int(bbox.xmin * w)  #Sol kenar
                y = int(bbox.ymin * h)  #Üst kenar
                bw = int(bbox.width * w) #Kutu genişliği
                bh = int(bbox.height * h) #Kutu yüksekliği

                # Negatif koordinat olmasın
                x = max(0, x)  # Bazen MediaPipe ekran dışı koordinat verebilir, negatif olmasın diye.
                y = max(0, y)

                face_boxes.append((x, y, bw, bh))

                if draw:
                    # Yüz etrafına çerçeve çiz
                    cv2.rectangle(frame, (x, y), (x + bw, y + bh),
                                  (0, 255, 0), 2)
                    # Güven skoru yaz
                    score = int(detection.score[0] * 100)
                    cv2.putText(frame, f"Yuz %{score}",
                                (x, y - 10),
                                cv2.FONT_HERSHEY_SIMPLEX,
                                0.6, (0, 255, 0), 2)

        return frame, face_boxes

    def is_face_detected(self, frame):
        """
        Kamerada en az 1 yüz var mı? True/False döner.
        """
        _, boxes = self.find_faces(frame, draw=False)  #draw=False => Gereksiz çizim yapma, sadece var mı yok mu bak.
        return len(boxes) > 0