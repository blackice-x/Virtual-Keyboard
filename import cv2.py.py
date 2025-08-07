import cv2
import numpy as np
import mediapipe as mp
import pyautogui
import time

# Initialize MediaPipe Hands
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(static_image_mode=False, max_num_hands=1, min_detection_confidence=0.7)
mp_drawing = mp.solutions.drawing_utils

# Keyboard layout (QWERTY)
keyboard_layout = [
    ['Q', 'W', 'E', 'R', 'T', 'Y', 'U', 'I', 'O', 'P'],
    ['A', 'S', 'D', 'F', 'G', 'H', 'J', 'K', 'L', ';'],
    ['Z', 'X', 'C', 'V', 'B', 'N', 'M', ',', '.', '/'],
    ['Space', 'Back', 'Enter']
]

# Keyboard position and size
keyboard_top = 300
key_height = 60
key_width = 60
key_margin = 5

# Typing test text
typing_text = "Type this sentence to test your virtual keyboard."
display_text = ""
typed_text = ""
typing_started = False
start_time = 0
wpm = 0
accuracy = 0

# Initialize camera
cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

# For click detection
click_threshold = 30
last_click_time = 0
click_cooldown = 0.5  # seconds

def draw_keyboard(frame):
    """Draw the virtual keyboard on the frame"""
    for row_idx, row in enumerate(keyboard_layout):
        for key_idx, key in enumerate(row):
            # Calculate position
            x = key_idx * (key_width + key_margin) + 100
            y = row_idx * (key_height + key_margin) + keyboard_top
            
            # Special keys are wider
            if key == 'Space':
                key_width_space = key_width * 5 + key_margin * 4
                cv2.rectangle(frame, (x, y), (x + key_width_space, y + key_height), (200, 200, 200), -1)
                cv2.putText(frame, key, (x + 20, y + 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2)
            elif key == 'Back' or key == 'Enter':
                key_width_special = key_width * 2 + key_margin
                cv2.rectangle(frame, (x, y), (x + key_width_special, y + key_height), (200, 200, 200), -1)
                cv2.putText(frame, key, (x + 10, y + 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2)
            else:
                cv2.rectangle(frame, (x, y), (x + key_width, y + key_height), (200, 200, 200), -1)
                cv2.putText(frame, key, (x + 20, y + 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2)
    
    return frame

def get_key_at_position(x, y):
    """Get the key at the given (x, y) position"""
    for row_idx, row in enumerate(keyboard_layout):
        for key_idx, key in enumerate(row):
            # Calculate position
            key_x = key_idx * (key_width + key_margin) + 100
            key_y = row_idx * (key_height + key_margin) + keyboard_top
            
            # Special keys
            if key == 'Space':
                key_width_space = key_width * 5 + key_margin * 4
                if key_x <= x <= key_x + key_width_space and key_y <= y <= key_y + key_height:
                    return key
            elif key == 'Back' or key == 'Enter':
                key_width_special = key_width * 2 + key_margin
                if key_x <= x <= key_x + key_width_special and key_y <= y <= key_y + key_height:
                    return key
            else:
                if key_x <= x <= key_x + key_width and key_y <= y <= key_y + key_height:
                    return key
    return None

def process_key_press(key):
    """Process the key press and return the appropriate action"""
    global typed_text, typing_started, start_time, display_text
    
    if not typing_started and key:
        typing_started = True
        start_time = time.time()
        display_text = typing_text
        typed_text = ""
    
    if key == 'Space':
        return ' '
    elif key == 'Back':
        if len(typed_text) > 0:
            typed_text = typed_text[:-1]
        return '\b'
    elif key == 'Enter':
        return '\n'
    elif key:
        typed_text += key
        return key
    return None

def calculate_stats():
    """Calculate typing speed and accuracy"""
    global wpm, accuracy
    
    if not typing_started or len(typed_text) == 0:
        return
    
    time_elapsed = time.time() - start_time
    minutes = time_elapsed / 60
    
    # Calculate Words Per Minute (WPM)
    words = len(typed_text.split())
    wpm = words / minutes if minutes > 0 else 0
    
    # Calculate accuracy
    correct_chars = 0
    min_len = min(len(typed_text), len(typing_text))
    for i in range(min_len):
        if typed_text[i] == typing_text[i]:
            correct_chars += 1
    
    accuracy = (correct_chars / len(typing_text)) * 100 if len(typing_text) > 0 else 0

while True:
    ret, frame = cap.read()
    if not ret:
        break
    
    # Flip frame horizontally for mirror effect
    frame = cv2.flip(frame, 1)
    
    # Convert BGR to RGB
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    
    # Process hand landmarks
    results = hands.process(rgb_frame)
    
    # Draw keyboard
    frame = draw_keyboard(frame)
    
    # Draw typing test area
    cv2.rectangle(frame, (100, 100), (1180, 200), (240, 240, 240), -1)
    cv2.putText(frame, display_text, (110, 170), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 2)
    
    # Draw user's typed text
    cv2.rectangle(frame, (100, 220), (1180, 270), (240, 240, 240), -1)
    cv2.putText(frame, typed_text, (110, 250), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
    
    # Draw stats
    calculate_stats()
    stats_text = f"WPM: {wpm:.1f} | Accuracy: {accuracy:.1f}%"
    cv2.putText(frame, stats_text, (110, 300), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
    
    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            # Draw hand landmarks
            mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
            
            # Get index finger tip coordinates
            index_tip = hand_landmarks.landmark[mp_hands.HandLandmark.INDEX_FINGER_TIP]
            index_x = int(index_tip.x * frame.shape[1])
            index_y = int(index_tip.y * frame.shape[0])
            
            # Get middle finger tip coordinates
            middle_tip = hand_landmarks.landmark[mp_hands.HandLandmark.MIDDLE_FINGER_TIP]
            middle_x = int(middle_tip.x * frame.shape[1])
            middle_y = int(middle_tip.y * frame.shape[0])
            
            # Calculate distance between index and middle fingers
            distance = np.sqrt((index_x - middle_x)**2 + (index_y - middle_y)**2)
            
            # Draw circles at finger tips
            cv2.circle(frame, (index_x, index_y), 10, (0, 255, 0), -1)
            cv2.circle(frame, (middle_x, middle_y), 10, (0, 255, 0), -1)
            
            # Check for click (fingers close together)
            current_time = time.time()
            if distance < click_threshold and (current_time - last_click_time) > click_cooldown:
                last_click_time = current_time
                
                # Get the key at index finger position
                key = get_key_at_position(index_x, index_y)
                if key:
                    # Process the key press
                    key_action = process_key_press(key)
                    
                    # Simulate key press (optional)
                    if key_action == '\b':
                        pyautogui.press('backspace')
                    elif key_action == '\n':
                        pyautogui.press('enter')
                    elif key_action:
                        pyautogui.press(key_action)
                    
                    # Visual feedback
                    cv2.putText(frame, f"Pressed: {key}", (index_x - 30, index_y - 30), 
                                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
    
    # Display the frame
    cv2.imshow('Virtual Keyboard', frame)
    
    # Exit on 'q' key
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Release resources
cap.release()
cv2.destroyAllWindows()