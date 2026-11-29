import sys

path = 'smart-agriculture/backend/disease/pipeline.py'
with open(path, 'r', encoding='utf-8') as f:
    c = f.read()

target = '''        # 1. ALWAYS RUN Human Face & Portrait Detection (Frontal & Profile)
        scale_w = min(400, w)
        scale_h = max(1, int(h * (scale_w / w)))
        small_gray = cv2.resize(gray, (scale_w, scale_h))

        faces = []
        if FACE_CASCADE is not None:
            faces = FACE_CASCADE.detectMultiScale(small_gray, scaleFactor=1.08, minNeighbors=3, minSize=(20, 20))
        if len(faces) == 0 and FACE_ALT_CASCADE is not None:
            faces = FACE_ALT_CASCADE.detectMultiScale(small_gray, scaleFactor=1.08, minNeighbors=3, minSize=(20, 20))
        if len(faces) == 0 and PROFILE_CASCADE is not None:
            faces = PROFILE_CASCADE.detectMultiScale(small_gray, scaleFactor=1.08, minNeighbors=3, minSize=(20, 20))

        if len(faces) > 0:
            return False, "ವ್ಯಕ್ತಿಯ ಮುಖದ ಫೋಟೋ ಪತ್ತೆಯಾಗಿದೆ. ದಯವಿಟ್ಟು ಕೇವಲ ಬೆಳೆಯ ಅಥವಾ ಸಸ್ಯ/ತರಕಾರಿಯ ಎಲೆ/ಕಾಂಡದ ಫೋಟೋ ನೀಡಿ (Human face detected. Please upload only crop or vegetable photos)."

        # 2. Human Skin Tone Detection (YCrCb + HSV combined for all Indian skin tones)
        ycrcb = cv2.cvtColor(img, cv2.COLOR_BGR2YCrCb)
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

        skin_ycrcb = cv2.inRange(ycrcb, np.array([0, 133, 77]), np.array([255, 173, 127]))
        skin_hsv = cv2.inRange(hsv, np.array([0, 30, 60]), np.array([25, 180, 255]))
        skin_mask = cv2.bitwise_or(skin_ycrcb, skin_hsv)
        skin_pixels = cv2.countNonZero(skin_mask)
        skin_ratio = skin_pixels / total

        if skin_ratio > 0.12:
            return False, "ವ್ಯಕ್ತಿಯ ಭಾವಚಿತ್ರ ಅಥವಾ ಚರ್ಮದ ಭಾಗಗಳು ಪತ್ತೆಯಾಗಿವೆ. ದಯವಿಟ್ಟು ಕೇವಲ ಬೆಳೆಯ ಅಥವಾ ಸಸ್ಯ/ತರಕಾರಿಯ ಫೋಟೋ ನೀಡಿ (Human person / skin detected. Please upload only crop or vegetable photos)."'''

replacement = '''        # 1. Human Skin Tone Detection (YCrCb + HSV combined for all Indian skin tones)
        ycrcb = cv2.cvtColor(img, cv2.COLOR_BGR2YCrCb)
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

        skin_ycrcb = cv2.inRange(ycrcb, np.array([0, 133, 77]), np.array([255, 173, 127]))
        skin_hsv = cv2.inRange(hsv, np.array([0, 30, 60]), np.array([25, 180, 255]))
        skin_mask = cv2.bitwise_or(skin_ycrcb, skin_hsv)
        skin_pixels = cv2.countNonZero(skin_mask)
        skin_ratio = skin_pixels / total

        if skin_ratio > 0.12:
            return False, "ವ್ಯಕ್ತಿಯ ಭಾವಚಿತ್ರ ಅಥವಾ ಚರ್ಮದ ಭಾಗಗಳು ಪತ್ತೆಯಾಗಿವೆ. ದಯವಿಟ್ಟು ಕೇವಲ ಬೆಳೆಯ ಅಥವಾ ಸಸ್ಯ/ತರಕಾರಿಯ ಫೋಟೋ ನೀಡಿ (Human person / skin detected. Please upload only crop or vegetable photos)."

        # 2. Human Face & Portrait Detection with Skin Verification
        scale_w = min(400, w)
        scale_h = max(1, int(h * (scale_w / w)))
        small_gray = cv2.resize(gray, (scale_w, scale_h))
        small_skin = cv2.resize(skin_mask, (scale_w, scale_h))

        faces = []
        if FACE_CASCADE is not None:
            faces = FACE_CASCADE.detectMultiScale(small_gray, scaleFactor=1.1, minNeighbors=4, minSize=(24, 24))
        if len(faces) == 0 and FACE_ALT_CASCADE is not None:
            faces = FACE_ALT_CASCADE.detectMultiScale(small_gray, scaleFactor=1.1, minNeighbors=4, minSize=(24, 24))
        if len(faces) == 0 and PROFILE_CASCADE is not None:
            faces = PROFILE_CASCADE.detectMultiScale(small_gray, scaleFactor=1.1, minNeighbors=4, minSize=(24, 24))

        for (fx, fy, fw, fh) in faces:
            face_box_skin = cv2.countNonZero(small_skin[fy:fy+fh, fx:fx+fw])
            face_box_ratio = face_box_skin / max(1, fw * fh)
            # A real human face contains substantial skin tone (> 8%)
            if face_box_ratio > 0.08:
                return False, "ವ್ಯಕ್ತಿಯ ಮುಖದ ಫೋಟೋ ಪತ್ತೆಯಾಗಿದೆ. ದಯವಿಟ್ಟು ಕೇವಲ ಬೆಳೆಯ ಅಥವಾ ಸಸ್ಯ/ತರಕಾರಿಯ ಎಲೆ/ಕಾಂಡದ ಫೋಟೋ ನೀಡಿ (Human face detected. Please upload only crop or vegetable photos)."'''

c_norm = c.replace('\r\n', '\n')
target_norm = target.replace('\r\n', '\n')
replacement_norm = replacement.replace('\r\n', '\n')

if target_norm in c_norm:
    c_norm = c_norm.replace(target_norm, replacement_norm, 1)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(c_norm)
    print('SUCCESS: Updated face and skin check in pipeline.py')
else:
    print('FAILED: target not matched')
    sys.exit(1)
