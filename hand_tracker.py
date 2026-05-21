import mediapipe as mp
import cv2

class HandTracker:
    def __init__(self):  #kurucu metot
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,  # Sadece 1 el takip et (2 el olsa da birini yok say, performans için).
            min_detection_confidence=0.7, #%70 emin olduğunda algıla.
            min_tracking_confidence=0.7
        )
        self.mp_draw = mp.solutions.drawing_utils

    def find_hands(self, frame, draw=True):  #Eli bul ve çiz
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        self.results = self.hands.process(rgb)

        if self.results.multi_hand_landmarks:
            for hand_lms in self.results.multi_hand_landmarks:
                if draw:
                    self.mp_draw.draw_landmarks(  #Elin üzerine 21 nokta ve bağlantı çizgilerini çizer.
                        frame, hand_lms, self.mp_hands.HAND_CONNECTIONS
                    )
        return frame

    def get_finger_positions(self, frame):  #Parmak Koordinatları
        """
        Tüm parmak uçlarının koordinatlarını döndürür.
        Landmark index: 4=baş, 8=işaret, 12=orta, 16=yüzük, 20=serçe
        """
        positions = {}
        h, w, _ = frame.shape

        if self.results.multi_hand_landmarks:
            hand = self.results.multi_hand_landmarks[0]
            tip_ids = {
                "thumb": 4,
                "index": 8,
                "middle": 12,
                "ring": 16,
                "pinky": 20
            }
            for name, idx in tip_ids.items():
                lm = hand.landmark[idx]
                positions[name] = (int(lm.x * w), int(lm.y * h))

        return positions

    def is_drawing_mode(self, frame):  #Çizim Modu Kontrolü
        """
        Sadece işaret parmağı yukarıda = çizim modu
        Yumruk (hiç parmak yok veya hepsi kapalı) = durdur
        """
        if not self.results.multi_hand_landmarks:
            return False, None

        hand = self.results.multi_hand_landmarks[0]
        h, w, _ = frame.shape

        # Parmak ucu ve ikinci eklem landmark indexleri
        finger_tips =  [8, 12, 16, 20]  #Parmak uçları
        finger_pips =  [6, 10, 14, 18]  #Parmakların orta eklemi

        fingers_up = []
        for tip, pip in zip(finger_tips, finger_pips):
            tip_y = hand.landmark[tip].y
            pip_y = hand.landmark[pip].y
            fingers_up.append(tip_y < pip_y)  # Yukarıdaysa True  # # Uç, orta eklemden YUKARDAYSA parmak açık demek

        # Sadece işaret parmağı açık, diğerleri kapalı = çizim modu
        drawing = fingers_up[0] and not any(fingers_up[1:])  # İşaret parmağı açık mı? ve Diğer parmaklar kapalı mı?

        # İşaret parmağı uç koordinatı
        index_tip = hand.landmark[8]
        tip_coords = (int(index_tip.x * w), int(index_tip.y * h))

        return drawing, tip_coords