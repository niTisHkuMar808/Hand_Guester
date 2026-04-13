import cv2
import mediapipe as mp
import pyautogui
import time

cap = cv2.VideoCapture(0) #for camera

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)
mp_draw = mp.solutions.drawing_utils

last_action_time = time.time()
prev_y = None 
def fingers_up(hand_landmarks):
    """Return a list of which fingers are up (1 = up, 0 = down)"""
    tips = [4, 8, 12, 16, 20]  # Thumb, Index, Middle, Ring, Pinky
    fingers = []

    if hand_landmarks.landmark[tips[0]].x < hand_landmarks.landmark[tips[0] - 1].x: #thumb
        fingers.append(1)
    else:
        fingers.append(0)
        
    for id in range(1, 5):
        if hand_landmarks.landmark[tips[id]].y < hand_landmarks.landmark[tips[id] - 2].y: #rest other finger
            fingers.append(1)
        else:
            fingers.append(0)
    return fingers

while True:
    ret, frame = cap.read()
    if not ret:
        break
    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb)

    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
            fingers = fingers_up(hand_landmarks)

            index_y = hand_landmarks.landmark[8].y
            current_time = time.time()

            if prev_y is not None:
                diff_y = index_y - prev_y
                if diff_y > 0.08 and current_time - last_action_time > 1:
                    pyautogui.press('down')
                    print("Index Finger Down ↓ → Down Arrow")
                    last_action_time = current_time
                elif diff_y < -0.08 and current_time - last_action_time > 1:
                    pyautogui.press('up')
                    print("Index Finger Up ↑ → Up Arrow")
                    last_action_time = current_time

            prev_y = index_y
            if fingers == [1, 1, 1, 1, 1] and current_time - last_action_time > 1: # Open palm (all fingers up)
                pyautogui.press('space')
                print("Open Palm → Space")
                last_action_time = current_time

    cv2.imshow("Hand Gesture Control", frame)
    if cv2.waitKey(1) & 0xFF == 27:  #  press ESC to exit
        break

cap.release()
cv2.destroyAllWindows()
