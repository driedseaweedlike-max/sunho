import RPi.GPIO as GPIO
import time

# --- 1. 주파수 정의 (PDF 13페이지 참고) ---
# 도레미파솔라시도 주파수 (Tone 4 기준)
NOTES = {
    'C4': 262, # 도
    'D4': 294, # 레
    'E4': 330, # 미
    'F4': 349, # 파
    'G4': 392, # 솔
    'A4': 440, # 라
    'B4': 494, # 시
    'C5': 523  # 높은 도
}

# ----------------- GPIO 핀 및 설정 -----------------
BUZZER_PIN = 12 # 부저 핀 (GPIO12)

# 스위치 핀 설정 (PDF 9페이지 참고)
SWITCHES = [
    {'pin': 5, 'name': 'SW1', 'note': 'C4'},  # C4
    {'pin': 6, 'name': 'SW2', 'note': 'D4'},  # D4
    {'pin': 13, 'name': 'SW3', 'note': 'E4'}, # E4
    {'pin': 19, 'name': 'SW4', 'note': 'F4'}, # F4 (4개 스위치 활용)
]

# 에지 감지를 위한 이전 값 저장 (스위치 개수만큼 초기화)
prev_sw_values = [0] * len(SWITCHES) 

# 경적 소리 재생 상태 플래그 (중복 실행 방지)
is_playing_horn = False

GPIO.setwarnings(False) # 경고 메시지 비활성화
GPIO.setmode(GPIO.BCM)  # BCM 모드 사용

# 부저 핀 설정
GPIO.setup(BUZZER_PIN, GPIO.OUT)

# 모든 스위치 핀 설정 (Pull-Down 저항 활성화)
for sw in SWITCHES:
    GPIO.setup(sw['pin'], GPIO.IN, pull_up_down=GPIO.PUD_DOWN)

# PWM 인스턴스 생성 (주파수 1Hz로 초기화)
buzzer_pwm = GPIO.PWM(BUZZER_PIN, 1)

# ----------------- 함수 정의 -----------------

# 1. "도레미파솔라시도" 음계를 출력하는 함수
def play_scale():
    print("1. '도레미파솔라시도' 음계 연주 시작")
    buzzer_pwm.start(50) # 듀티 사이클 50%로 시작 (PDF 12페이지 참고)
    
    scale = ['C4', 'D4', 'E4', 'F4', 'G4', 'A4', 'B4', 'C5']
    for note in scale:
        freq = NOTES[note]
        buzzer_pwm.ChangeFrequency(freq)
        print(f"  -> {note} ({freq}Hz)")
        time.sleep(0.3)
    
    buzzer_pwm.stop()
    print("음계 연주 종료")

# 2. 나만의 경적 소리 구현 함수
def play_horn():
    global is_playing_horn
    if is_playing_horn:
        return # 이미 재생 중이면 중복 실행 방지
        
    is_playing_horn = True
    print("2. 나만의 경적 소리 연주 시작!")
    
    # 높은 주파수와 낮은 주파수를 빠르게 교차하여 경적 느낌 구현
    horn_sequence = [
        (NOTES['A4'], 0.1),  # 라
        (NOTES['F4'], 0.1),  # 파
        (NOTES['A4'], 0.1),
        (NOTES['F4'], 0.1),
        (NOTES['A4'], 0.3),
    ]

    buzzer_pwm.start(70) # 경적 소리는 좀 더 크게 (높은 듀티 사이클)
    for freq, delay in horn_sequence:
        buzzer_pwm.ChangeFrequency(freq)
        time.sleep(delay)
        
    buzzer_pwm.stop()
    print("경적 소리 연주 종료")
    is_playing_horn = False

# ----------------- 메인 루프 -----------------
try:
    # 프로그램 시작 시 '도레미파솔라시도' 음계 한 번 연주
    play_scale()
    
    print("-" * 40)
    print("스위치 연주 모드 시작: SW1=경적, SW2/3/4=음계 연주")
    print("-" * 40)
    
    while True:
        # 4개의 스위치 입력을 순회하며 처리
        for i, sw in enumerate(SWITCHES):
            current_value = GPIO.input(sw['pin'])
            
            # 스위치가 눌리는 순간(0 -> 1)만 감지 (3번 요구사항 충족 로직)
            if current_value == 1 and prev_sw_values[i] == 0:
                print(f"[{sw['name']} 눌림 감지]")
                
                if sw['name'] == 'SW1':
                    # 3. 스위치 1을 누르면 경적 소리 재생
                    play_horn()
                else:
                    # 4. 나머지 스위치로 음악 연주
                    freq = NOTES[sw['note']]
                    print(f"  -> {sw['note']} 연주 ({freq}Hz)")
                    
                    # 소리 재생 (짧게)
                    buzzer_pwm.start(50)
                    buzzer_pwm.ChangeFrequency(freq)
                    # 짧은 시간만 재생하고 바로 끄기 (건반처럼)
                    time.sleep(0.1) 
                    buzzer_pwm.stop()

            # 스위치에서 손을 떼는 순간(1 -> 0)에도 소리가 멈추는 로직을 추가할 수도 있지만,
            # 여기서는 짧은 time.sleep(0.1) 후 stop()으로 건반처럼 구현
            
            # 다음 루프를 위해 이전 값 업데이트
            prev_sw_values[i] = current_value
            
        time.sleep(0.02) # 짧은 지연 시간

except KeyboardInterrupt:
    print("\n프로그램을 종료합니다.")
    pass

finally:
    buzzer_pwm.stop()
    GPIO.cleanup() # GPIO 설정 초기화
