import cv2

def draw_status(frame, mode, color, is_drawing, face_detected):
    """
    Ekranın sol alt köşesine durum bilgisi yazar.
    """
    h, w, _ = frame.shape

    # Arka plan şeridi
    overlay = frame.copy()
    cv2.rectangle(overlay, (0, h - 60), (320, h), (30, 30, 30), -1)
    cv2.addWeighted(overlay, 0.6, frame, 0.4, 0, frame)

    # Mod bilgisi
    mode_text = f"Mod: {mode.upper()}"
    cv2.putText(frame, mode_text,
                (10, h - 35),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6, (255, 255, 255), 1)

    # Çizim durumu
    status = "CIZIM AKTIF" if is_drawing else "Bekliyor..."
    status_color = (0, 255, 0) if is_drawing else (0, 165, 255)
    cv2.putText(frame, status,
                (10, h - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6, status_color, 2)

    # Seçili renk önizlemesi
    cv2.rectangle(frame, (200, h - 50), (240, h - 15),
                  color, -1)
    cv2.rectangle(frame, (200, h - 50), (240, h - 15),
                  (255, 255, 255), 1)
    cv2.putText(frame, "Renk",
                (245, h - 25),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5, (255, 255, 255), 1)

    # Yüz tespiti göstergesi
    face_text = "Yuz: VAR ✓" if face_detected else "Yuz: YOK"
    face_color = (0, 255, 0) if face_detected else (0, 0, 255)
    cv2.putText(frame, face_text,
                (w - 160, h - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6, face_color, 2)

    return frame


def draw_cursor(frame, point, mode, is_drawing):
    """
    Parmak ucuna mod'a göre farklı imleç çizer.
    """
    if point is None:
        return frame

    x, y = point

    if mode == "eraser":
        # Silgi = içi boş beyaz daire
        cv2.circle(frame, (x, y), 20, (255, 255, 255), 2)
        cv2.circle(frame, (x, y), 2,  (255, 255, 255), -1)

    elif is_drawing:
        # Çizim yapılıyor = dolu renkli nokta
        cv2.circle(frame, (x, y), 8, (0, 255, 255), -1)
        cv2.circle(frame, (x, y), 10, (255, 255, 255), 2)

    else:
        # Bekleme = içi boş nokta
        cv2.circle(frame, (x, y), 8,  (200, 200, 200), 1)
        cv2.circle(frame, (x, y), 2,  (200, 200, 200), -1)

    return frame


def draw_fps(frame, fps):
    """
    Sağ üst köşeye FPS yazar.
    """
    cv2.putText(frame, f"FPS: {int(fps)}",
                (frame.shape[1] - 110, 130),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6, (200, 200, 200), 1)
    return frame


def calculate_fps(prev_time, curr_time):
    """
    İki frame arasındaki süreye göre FPS hesaplar.
    """
    elapsed = curr_time - prev_time
    if elapsed == 0:
        return 0
    return 1.0 / elapsed