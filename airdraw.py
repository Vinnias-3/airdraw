#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════╗
║           ✍️  AIRDRAW PRO — v1.0                  ║
║     Hand Gesture Drawing — No Keyboard Needed     ║
║     Built by Vinnias Mbuthia (TechGlobal)         ║
║     vinnius-portfolio-4bcd.vercel.app             ║
╚══════════════════════════════════════════════════╝
"""

import cv2, numpy as np, time, math
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

# ========== INIT ==========
base_options = python.BaseOptions(model_asset_path='hand_landmarker.task')
options = vision.HandLandmarkerOptions(base_options=base_options, num_hands=1, min_hand_detection_confidence=0.7)
hand_landmarker = vision.HandLandmarker.create_from_options(options)

cap = cv2.VideoCapture(0)
W, H = int(cap.get(3)), int(cap.get(4))
canvas = np.zeros((H, W, 3), dtype=np.uint8)
history, redo_stack = [], []

# ========== COLORS ==========
COLORS = {
    'Red':(0,0,255),'Blue':(255,0,0),'Green':(0,255,0),'Yellow':(0,255,255),
    'Cyan':(255,255,0),'Magenta':(255,0,255),'Orange':(0,140,255),'White':(255,255,255)
}
cnames = list(COLORS.keys())
cidx = 0
brush = 5

# ========== STATE ==========
drawing, erasing = False, False
last_point = None
shape_start = None
cooldown = 0
action_text = ""
action_timer = 0

# ========== WINDOW ==========
WIN = "AirDraw Pro — TechGlobal"
cv2.namedWindow(WIN, cv2.WINDOW_NORMAL)
cv2.resizeWindow(WIN, 1280, 720)

# ========== HELPERS ==========
def count_fingers(lm):
    tips = [4,8,12,16,20]
    f = []
    for i,t in enumerate(tips):
        if i==0: f.append(lm[t].x < lm[t-2].x)
        else: f.append(lm[t].y < lm[t-2].y)
    return f

def tip(lm, i):
    return int(lm[i].x*W), int(lm[i].y*H)

def draw_header(img):
    cv2.rectangle(img, (0,0), (W,75), (10,10,25), -1)
    cv2.rectangle(img, (0,75), (W,77), (0,200,100), -1)
    cv2.putText(img, "AIRDRAW PRO", (20,50), cv2.FONT_HERSHEY_SIMPLEX, 1.4, (0,255,100), 3)
    cv2.putText(img, "by TechGlobal", (290,50), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0,180,80), 1)
    for i,(name,clr) in enumerate(COLORS.items()):
        cx = 480 + i*65; cy = 38
        cv2.circle(img, (cx,cy), 14, clr, -1)
        if i==cidx:
            cv2.circle(img, (cx,cy), 18, (255,255,255), 2)
        cv2.putText(img, name[:3], (cx-14,cy+30), cv2.FONT_HERSHEY_SIMPLEX, 0.35, (200,200,200), 1)

def draw_footer(img):
    cv2.rectangle(img, (0,H-55), (W,H), (10,10,25), -1)
    cv2.rectangle(img, (0,H-57), (W,H-55), (0,200,100), -1)
    cv2.putText(img, "✌️ DRAW | ✌️☝️ ERASE | ✋ CLEAR | 👍 SAVE | ✊ STOP | C=Color | +/-=Brush",
               (20,H-25), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (200,200,200), 1)
    cv2.putText(img, "Built by Vinnias Mbuthia | vinnius-portfolio-4bcd.vercel.app",
               (W-490,H-8), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (80,80,80), 1)

def draw_status(img, gesture, mode_color):
    cv2.putText(img, gesture, (W-280,40), cv2.FONT_HERSHEY_SIMPLEX, 0.8, mode_color, 2)
    cv2.putText(img, f"Brush: {brush}px | {cnames[cidx]}", (W-280,68),
               cv2.FONT_HERSHEY_SIMPLEX, 0.45, (180,180,180), 1)

def draw_laser(img, x, y):
    for r in [20,14,8]:
        alpha = 0.3 if r==20 else 0.5 if r==14 else 0.8
        cv2.circle(img, (x,y), r, (0,255,255), -1)
    cv2.circle(img, (x,y), 4, (255,255,255), -1)

def blend_canvas(frame_img, canvas_img):
    gray = cv2.cvtColor(canvas_img, cv2.COLOR_BGR2GRAY)
    _, mask = cv2.threshold(gray, 1, 255, cv2.THRESH_BINARY)
    return cv2.add(cv2.bitwise_and(frame_img, frame_img, mask=cv2.bitwise_not(mask)),
                   cv2.bitwise_and(canvas_img, canvas_img, mask=mask))

# ========== MAIN LOOP ==========
print("="*60)
print("  AIRDRAW PRO v1.0 — TechGlobal")
print("  Built by Vinnias Mbuthia")
print("="*60)
print("  ✌️ Index=Draw | ✌️☝️ Two=Erase | ✋ Palm=Clear")
print("  👍 Thumb=Save | ✊ Fist=Stop")
print("  C=Color | +/-=Brush Size | ESC=Exit")
print("="*60)

while True:
    ret, frame = cap.read()
    if not ret: break
    frame = cv2.flip(frame, 1)
    mp_img = mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
    results = hand_landmarker.detect(mp_img)

    gesture = "🖐️  SHOW YOUR HAND"
    mode_color = (150,150,150)

    if results.hand_landmarks:
        hand = results.hand_landmarks[0]
        lm = hand
        for i in range(21):
            cx, cy = int(lm[i].x*W), int(lm[i].y*H)
            cv2.circle(frame, (cx,cy), 3, (0,200,100), -1)

        fingers = count_fingers(lm)
        idx_tip = tip(lm,8)
        draw_laser(frame, idx_tip[0], idx_tip[1])

        # ✋ Open Palm = CLEAR
        if sum(fingers) >= 4 and cooldown <= 0:
            history.append(canvas.copy()); canvas[:] = 0
            action_text = "🗑️  CANVAS CLEARED!"; action_timer = 40; cooldown = 25

        # ✌️ Index only = DRAW
        elif fingers[1] and not fingers[2] and not fingers[3] and not fingers[4]:
            gesture = "✍️  DRAWING"; mode_color = (0,255,100)
            drawing, erasing = True, False
            if last_point:
                cv2.line(canvas, last_point, idx_tip, COLORS[cnames[cidx]], brush)
            last_point = idx_tip

        # ✌️☝️ Index + Middle = ERASE
        elif fingers[1] and fingers[2] and not fingers[3] and not fingers[4]:
            gesture = "🧹  ERASING"; mode_color = (0,200,255)
            drawing, erasing = False, True
            if last_point:
                cv2.line(canvas, last_point, idx_tip, (0,0,0), 35)
            last_point = idx_tip

        # ✊ Fist = STOP
        elif not any(fingers):
            gesture = "✊  STOPPED"; mode_color = (255,150,0)
            if drawing or erasing:
                history.append(canvas.copy())
            drawing, erasing = False, False
            last_point = None

        # 👍 Thumb = SAVE
        if fingers[0] and not any(fingers[1:]) and cooldown <= 0:
            fname = f"airdraw_{time.strftime('%Y%m%d_%H%M%S')}.png"
            cv2.imwrite(fname, canvas)
            action_text = f"📸  SAVED: {fname}"; action_timer = 50; cooldown = 30

        if cooldown > 0: cooldown -= 1
    else:
        drawing, erasing = False, False
        last_point = None

    # Blend
    out = blend_canvas(frame, canvas)

    # UI
    draw_header(out)
    draw_footer(out)
    draw_status(out, gesture, mode_color)

    # Action notification
    if action_timer > 0:
        cv2.putText(out, action_text, (W//2-200, H//2-50),
                   cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0,255,255), 3)
        action_timer -= 1

    cv2.imshow(WIN, out)
    key = cv2.waitKey(1) & 0xFF
    if key == 27: break
    elif key in (ord('c'),ord('C')): cidx = (cidx+1)%len(cnames)
    elif key in (ord('+'),ord('=')): brush = min(30, brush+2)
    elif key == ord('-'): brush = max(2, brush-2)

cap.release()
cv2.destroyAllWindows()
print("\n✍️  AirDraw Pro closed. TechGlobal © 2026")
