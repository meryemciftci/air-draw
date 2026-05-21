import cv2
import time
from hand_tracker import HandTracker
from face_detector import FaceDetector
from canvas import Canvas
from toolbar import Toolbar
from utils import draw_status, draw_cursor, draw_fps, calculate_fps

def main():
    # ── Kamera ──────────────────────────────────────────
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

    # Gerçek çözünürlüğü al
    width  = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    print(f"Kamera çözünürlüğü: {width}x{height}")

    # ── Modüller ─────────────────────────────────────────
    hand_tracker  = HandTracker()
    face_detector = FaceDetector()
    canvas        = Canvas(width, height)
    toolbar       = Toolbar(width)

    # ── FPS ──────────────────────────────────────────────
    prev_time = time.time()

    # ── Toolbar tıklama gecikmesi (yanlış tıklamayı önler) ──
    last_click_time = 0
    click_cooldown  = 0.8  # saniye

    print("Uygulama başladı! Çıkmak için 'q' tuşuna bas.")

    while True:
        ret, frame = cap.read()
        if not ret:
            print("Kamera okunamadı!")
            break

        # Aynalı görüntü (daha doğal kullanım)
        frame = cv2.flip(frame, 1)

        # ── El Takibi ────────────────────────────────────
        frame = hand_tracker.find_hands(frame, draw=True)
        is_drawing, tip_coords = hand_tracker.is_drawing_mode(frame)

        # ── Yüz Tespiti ──────────────────────────────────
        frame, face_boxes = face_detector.find_faces(frame, draw=True)
        face_detected = len(face_boxes) > 0

        # ── Toolbar & Canvas Etkileşimi ───────────────────
        if tip_coords:
            current_time = time.time()
            in_toolbar   = toolbar.is_in_toolbar(tip_coords)

            if in_toolbar:
                # Cooldown geçtiyse butona tıkla
                if current_time - last_click_time > click_cooldown:
                    clicked = toolbar.check_click(tip_coords, canvas)
                    if clicked:
                        last_click_time = current_time
            else:
                # Toolbar dışı → çizim yap
                if is_drawing:
                    canvas.draw(tip_coords, True)
                else:
                    canvas.draw(tip_coords, False)
                    canvas.finalize_shape()

        else:
            # El görünmüyor → çizimi durdur
            canvas.draw((0, 0), False)

        # ── Katmanları Birleştir ──────────────────────────
        frame = canvas.merge_with_frame(frame)

        # ── Toolbar Çiz ───────────────────────────────────
        frame = toolbar.draw(frame)

        # ── İmleç Çiz ────────────────────────────────────
        frame = draw_cursor(frame, tip_coords,
                            canvas.mode, is_drawing)

        # ── Durum Bilgisi ─────────────────────────────────
        frame = draw_status(frame,
                            canvas.mode,
                            canvas.brush_color,
                            is_drawing,
                            face_detected)

        # ── FPS ───────────────────────────────────────────
        curr_time = time.time()
        fps       = calculate_fps(prev_time, curr_time)
        prev_time = curr_time
        frame     = draw_fps(frame, fps)

        # ── Ekrana Yansıt ─────────────────────────────────
        cv2.imshow("Air Draw", frame)

        # ── Çıkış ─────────────────────────────────────────
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('c'):
            canvas.clear()

    cap.release()
    cv2.destroyAllWindows()
    print("Uygulama kapatıldı.")

if __name__ == "__main__":
    main()