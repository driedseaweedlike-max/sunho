import RPi.GPIO as GPIO
import time

# --- 1. 주파수 정의 (PDF 13페이지 및 제공된 이미지 참고) ---
# Tone 4 (C4=262Hz)를 기본으로 사용하며, C5(높은 도)는 523Hz를 사용
NOTES = {
    # ----------------- Tone 4 -----------------
    'C4': 262, # 도
    'C#4': 277, # 도#
    'D4': 294, # 레
    'D#4': 311, # 레#
    'E4': 330, # 미
    'F4': 349, # 파
    'F#4': 370, # 파#
    'G4': 392, # 솔
    'G#4': 415, # 솔#
    'A4': 440, # 라
    'A#4': 466, # 라#
    'B4': 494, # 시
    # ----------------- Tone 5 -----------------
    'C5': 523,  # 높은 도
    'D5': 587,  # 높은 레
    'E5': 659   # 높은 미
}

# ----------------- GPIO 핀 및 설정 -----------------
BUZZER_PIN = 12 # 부저 핀 (GPIO12)

# 스위치 핀 설정 (PDF 9페이지 참고)
SWITCHES = [
    {'pin': 5, 'name': 'SW1', 'note': 'C4'},  # C4 (개별 연주용)
    {'pin': 6, 'name': 'SW2', 'note': 'G4'},  # G4 (경적/음악 재생 트리거)
    {'pin': 13, 'name': 'SW3', 'note': 'A4'}, # A4 (개별 연주용)
    {'pin': 19, 'name': 'SW4', 'note': 'C5'}, # C5 (개별 연주용)
]

# 에지 감지를 위한 이전 값 저장 (스위치 개수만큼 초기화)
prev_sw_values = [0] * len(SWITCHES) 

# 경적 소리 재생 상태 플래그 (중복 실행 방지)
is_playing_horn_or_music = False # 경적 및 음악 재생 시 모두 사용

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

# 1. "도레미파솔라시도" 음계를 출력하는 함수 (속도 느리게 조정)
def play_scale():
    print("1. '도레미파솔라시도' 음계 연주 시작 (속도 조정됨)")
    buzzer_pwm.start(50) # 듀티 사이클 50%로 시작 (PDF 12페이지 참고)
    
    # 옥타브 4의 온음계 사용
    scale = ['C4', 'D4', 'E4', 'F4', 'G4', 'A4', 'B4', 'C5']
    for note in scale:
        freq = NOTES[note]
        buzzer_pwm.ChangeFrequency(freq)
        print(f"  -> {note} ({freq}Hz)")
        time.sleep(0.5) # 속도 조정 (0.3 -> 0.5)
    
    buzzer_pwm.stop()
    print("음계 연주 종료")

# 2. 나만의 경적 소리 구현 함수 (속도 느리게 조정)
def play_horn():
    global is_playing_horn_or_music
    if is_playing_horn_or_music:
        return # 이미 재생 중이면 중복 실행 방지
        
    is_playing_horn_or_music = True
    print("2. 나만의 경적 소리 연주 시작! (속도 조정됨)")
    
    # 높은 주파수와 낮은 주파수를 빠르게 교차하여 경적 느낌 구현
    horn_sequence = [
        (NOTES['A4'], 0.2),  # 라
        (NOTES['F4'], 0.2),  # 파
        (NOTES['A4'], 0.2),
        (NOTES['F4'], 0.2),
        (NOTES['A4'], 0.4),  # 마지막 음은 길게
    ]

    buzzer_pwm.start(70) # 경적 소리는 좀 더 크게 (높은 듀티 사이클)
    for freq, delay in horn_sequence:
        buzzer_pwm.ChangeFrequency(freq)
        time.sleep(delay) # 속도 조정 (0.1 -> 0.2)
        
    buzzer_pwm.stop()
    print("경적 소리 연주 종료")
    is_playing_horn_or_music = False

# 4. 스위치 4개를 사용하여 시중 유명한 음악 일부를 연주 (동요 '학교 종'의 주요 멜로디)
def play_school_bell():
    global is_playing_horn_or_music
    if is_playing_horn_or_music:
        return # 이미 재생 중이면 중복 실행 방지
        
    is_playing_horn_or_music = True
    print("4. '학교 종' 멜로디 연주 시작!")
    
    # 학교 종 멜로디: 솔솔라라솔솔미 / 솔솔미미레
    # G4, G4, A4, A4, G4, G4, E4 / G4, G4, E4, E4, D4
    music_sequence = [
        (NOTES['G4'], 0.4), (NOTES['G4'], 0.4), (NOTES['A4'], 0.4), (NOTES['A4'], 0.4), 
        (NOTES['G4'], 0.4), (NOTES['G4'], 0.4), (NOTES['E4'], 0.8), # /
        (NOTES['G4'], 0.4), (NOTES['G4'], 0.4), (NOTES['E4'], 0.4), (NOTES['E4'], 0.4), 
        (NOTES['D4'], 1.2), # 끝
    ]

    buzzer_pwm.start(60) # 듀티 사이클
    for freq, duration in music_sequence:
        buzzer_pwm.ChangeFrequency(freq)
        time.sleep(duration)
        
    buzzer_pwm.stop()
    print("'학교 종' 멜로디 연주 종료")
    is_playing_horn_or_music = False

# ----------------- 메인 루프 -----------------
try:
    # 프로그램 시작 시 '도레미파솔라시도' 음계 한 번 연주
    play_scale()
    
    print("-" * 40)
    print("스위치 연주 모드 시작:")
    print("SW1: 경적 소리 재생")
    print("SW2: '학교 종' 멜로디 재생 (나만의 음악)")
    print("SW3, SW4: 개별 음계 연주")
    print("-" * 40)
    
    while True:
        # 4개의 스위치 입력을 순회하며 처리
        for i, sw in enumerate(SWITCHES):
            current_value = GPIO.input(sw['pin'])
            
            # 스위치가 눌리는 순간(0 -> 1)만 감지 (3번 요구사항 충족 로직)
            if current_value == 1 and prev_sw_values[i] == 0:
                print(f"[{sw['name']} 눌림 감지]")
                
                # 3. 스위치 1을 누르면 경적 소리 재생
                if sw['name'] == 'SW1':
                    play_horn()
                # 4. 스위치 2를 누르면 '학교 종' 멜로디 재생
                elif sw['name'] == 'SW2':
                    play_school_bell()
                # 나머지 스위치는 개별 음계 연주
                else:
                    freq = NOTES[sw['note']]
                    print(f"  -> {sw['note']} 연주 ({freq}Hz)")
                    
                    # 소리 재생 (짧게)
                    buzzer_pwm.start(50)
                    buzzer_pwm.ChangeFrequency(freq)
                    # 짧은 시간만 재생하고 바로 끄기 (건반처럼)
                    time.sleep(0.15) # 개별 연주 시간도 약간 증가
                    buzzer_pwm.stop()

            # 다음 루프를 위해 이전 값 업데이트
            prev_sw_values[i] = current_value
            
        time.sleep(0.05) # 메인 루프 지연 시간 조정 (0.02 -> 0.05)

except KeyboardInterrupt:
    print("\n프로그램을 종료합니다.")
    pass

finally:
    buzzer_pwm.stop()
    GPIO.cleanup() # GPIO 설정 초기화
