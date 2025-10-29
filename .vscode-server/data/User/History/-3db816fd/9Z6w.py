# -*- coding: utf-8 -*-
import RPi.GPIO as GPIO
import time

# --- 모터 드라이버(TB6612FNG) 핀 설정 ---
# 왼쪽 모터 (A채널)
PWMA = 18  # 속도 제어 핀 (PWM)
AIN1 = 22  # 방향 제어 핀 1
AIN2 = 27  # 방향 제어 핀 2

# 오른쪽 모터 (B채널)
PWMB = 23  # 속도 제어 핀 (PWM)
BIN1 = 25  # 방향 제어 핀 1
BIN2 = 24  # 방향 제어 핀 2

# --- 스위치 핀 설정 (GPIO BCM 기준) ---
SWITCHES = [
    {'pin': 5, 'name': 'SW1', 'direction': '앞'},
    {'pin': 6, 'name': 'SW2', 'direction': '오른쪽'},
    {'pin': 13, 'name': 'SW3', 'direction': '왼쪽'},
    {'pin': 19, 'name': 'SW4', 'direction': '뒤'},
]

# --- 상태 관리 변수 ---
SPEED = 50  # 기본 속도 50%
prev_values = [0] * len(SWITCHES) # 스위치 에지 감지를 위한 이전 값 저장

GPIO.setwarnings(False)
GPIO.setmode(GPIO.BCM)

# --- GPIO 핀 설정: 모터 (출력) ---
GPIO.setup([PWMA, AIN1, AIN2, PWMB, BIN1, BIN2], GPIO.OUT)

# --- GPIO 핀 설정: 스위치 (입력 + 풀다운) ---
for sw in SWITCHES:
    GPIO.setup(sw['pin'], GPIO.IN, pull_up_down=GPIO.PUD_DOWN)

# --- PWM 객체 생성 ---
L_Motor = GPIO.PWM(PWMA, 500) # 주파수 500Hz
R_Motor = GPIO.PWM(PWMB, 500) # 주파수 500Hz
L_Motor.start(0) # 초기 속도 0
R_Motor.start(0) # 초기 속도 0


# --- 자동차 제어 함수 ---

def stop_car():
    """자동차를 정지시킵니다."""
    GPIO.output([AIN1, AIN2, BIN1, BIN2], GPIO.LOW) # 방향 핀 모두 LOW
    L_Motor.ChangeDutyCycle(0)
    R_Motor.ChangeDutyCycle(0)
    # print("자동차 정지") # 디버깅용

def control_car(direction):
    """지정된 방향으로 자동차를 움직입니다."""
    
    # 정지 상태에서만 새로운 명령을 받아 동작
    # if L_Motor.is_running() and R_Motor.is_running():
    #     stop_car()
    
    if direction == '앞':
        # 왼쪽 모터 정방향 (AIN1=0, AIN2=1)
        GPIO.output(AIN1, GPIO.LOW)
        GPIO.output(AIN2, GPIO.HIGH)
        # 오른쪽 모터 정방향 (BIN1=0, BIN2=1)
        GPIO.output(BIN1, GPIO.LOW)
        GPIO.output(BIN2, GPIO.HIGH)
        
        L_Motor.ChangeDutyCycle(SPEED)
        R_Motor.ChangeDutyCycle(SPEED)
        print("자동차: 직진")

    elif direction == '뒤':
        # 왼쪽 모터 역방향 (AIN1=1, AIN2=0)
        GPIO.output(AIN1, GPIO.HIGH)
        GPIO.output(AIN2, GPIO.LOW)
        # 오른쪽 모터 역방향 (BIN1=1, BIN2=0)
        GPIO.output(BIN1, GPIO.HIGH)
        GPIO.output(BIN2, GPIO.LOW)
        
        L_Motor.ChangeDutyCycle(SPEED)
        R_Motor.ChangeDutyCycle(SPEED)
        print("자동차: 후진")

    elif direction == '왼쪽':
        # 왼쪽 모터 정지, 오른쪽 모터 정방향
        GPIO.output(AIN1, GPIO.LOW)
        GPIO.output(AIN2, GPIO.LOW) # 왼쪽 정지 (AIN1=0, AIN2=0)
        GPIO.output(BIN1, GPIO.LOW)
        GPIO.output(BIN2, GPIO.HIGH) # 오른쪽 정방향
        
        L_Motor.ChangeDutyCycle(0)
        R_Motor.ChangeDutyCycle(SPEED)
        print("자동차: 좌회전")

    elif direction == '오른쪽':
        # 왼쪽 모터 정방향, 오른쪽 모터 정지
        GPIO.output(AIN1, GPIO.LOW)
        GPIO.output(AIN2, GPIO.HIGH) # 왼쪽 정방향
        GPIO.output(BIN1, GPIO.LOW)
        GPIO.output(BIN2, GPIO.LOW) # 오른쪽 정지 (BIN1=0, BIN2=0)
        
        L_Motor.ChangeDutyCycle(SPEED)
        R_Motor.ChangeDutyCycle(0)
        print("자동차: 우회전")
    
    else:
        stop_car()

# --- 과제 1: 오른쪽 모터 테스트 함수 ---
def test_right_motor():
    """오른쪽 모터를 정방향 50%로 동작->정지->동작->정지 반복"""
    print("--- 1. 오른쪽 모터 테스트 시작 (50% 속도) ---")
    
    # 오른쪽 모터 정방향 (BIN1=0, BIN2=1)
    GPIO.output(BIN1, GPIO.LOW)
    GPIO.output(BIN2, GPIO.HIGH)
    
    R_Motor.ChangeDutyCycle(50)
    print("오른쪽 모터 동작 (50%)")
    time.sleep(1.0)
    
    R_Motor.ChangeDutyCycle(0)
    print("오른쪽 모터 정지")
    time.sleep(1.0)
    
    R_Motor.ChangeDutyCycle(50)
    print("오른쪽 모터 동작 (50%)")
    time.sleep(1.0)
    
    R_Motor.ChangeDutyCycle(0)
    print("오른쪽 모터 정지")
    time.sleep(1.0)
    
    print("--- 오른쪽 모터 테스트 종료 ---")

# --- 메인 루프 ---
try:
    # 1. 오른쪽 모터 테스트 실행
    test_right_motor() 
    stop_car()
    
    print("\n--- 2. 스위치 조종 모드 시작 (SW1: 앞, SW2: 오른쪽, SW3: 왼쪽, SW4: 뒤) ---")
    
    # 2. 스위치 입력을 받아 자동차 조종
    while True:
        # 4개의 스위치 입력을 순회하며 처리
        for i, sw in enumerate(SWITCHES):
            current_value = GPIO.input(sw['pin'])
            
            # 스위치가 눌리는 순간(0 -> 1) 감지
            if current_value == GPIO.HIGH and prev_values[i] == GPIO.LOW:
                # print문을 사용하여 어느 스위치가 눌렸는지 출력
                print(f"[눌림] {sw['name']}: {sw['direction']} 동작 시작")
                control_car(sw['direction'])
                
            # 스위치가 떼어지는 순간(1 -> 0) 감지
            elif current_value == GPIO.LOW and prev_values[i] == GPIO.HIGH:
                print(f"[떼어짐] {sw['name']}: 동작 정지")
                stop_car()
            
            # 다음 루프를 위해 이전 값 업데이트
            prev_values[i] = current_value
            
        time.sleep(0.02) # CPU 부하 감소 및 안정적인 감지를 위한 짧은 대기

except KeyboardInterrupt:
    print("\n프로그램을 종료합니다.")
    pass

finally:
    stop_car()
    GPIO.cleanup() # GPIO 설정 초기화
