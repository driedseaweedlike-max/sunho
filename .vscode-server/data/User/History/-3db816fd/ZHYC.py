import RPi.GPIO as GPIO
import time
import sys

# 터미널에 한글을 출력할 때 인코딩 문제를 방지 (선택 사항)
# print(sys.stdout.encoding)

# ----------------- GPIO 핀 및 설정 -----------------
# SW1=GPIO05, SW2=GPIO06, SW3=GPIO13, SW4=GPIO19 (페이지 9 참조)

SWITCHES = [
    {'pin': 5, 'name': 'SW1'},
    {'pin': 6, 'name': 'SW2'},
    {'pin': 13, 'name': 'SW3'},
    {'pin': 19, 'name': 'SW4'},
]

# 각 스위치별 클릭 횟수를 저장할 리스트 (2번 요구사항 충족)
click_count = [0] * len(SWITCHES) 

# 각 스위치의 이전 값을 저장할 리스트 (3번, 4번 요구사항 충족)
# 0 -> 1 에지 감지용으로 사용
prev_values = [0] * len(SWITCHES) 

GPIO.setwarnings(False) # 경고 메시지 비활성화
GPIO.setmode(GPIO.BCM) # BCM 모드 사용

# 모든 스위치 핀을 입력 모드로 설정 (Pull-Down 저항 활성화)
for sw in SWITCHES:
    # 4번 요구사항: 4개의 스위치 입력을 받도록 설정
    GPIO.setup(sw['pin'], GPIO.IN, pull_up_down=GPIO.PUD_DOWN)
    print(f"{sw['name']} (GPIO{sw['pin']}) 핀 설정 완료")

print("-" * 30)
print("스위치 입력을 기다리는 중입니다. Ctrl+C로 종료하세요.")
print("-" * 30)

try:
    while True:
        # 4개의 스위치 입력을 순회하며 처리
        for i, sw in enumerate(SWITCHES):
            current_value = GPIO.input(sw['pin'])
            
            # 3. 스위치를 눌렀을 때 0 -> 1인 경우만 동작되도록 변경 (에지 감지)
            if current_value == 1 and prev_values[i] == 0:
                # 1. 스위치를 눌렸을 때만 "click" 표기 (에지 감지 시 동작)
                
                # 클릭 횟수 증가 (2번 요구사항)
                click_count[i] += 1
                
                # 결과 출력 (요청된 형식: ('SWx click', x))
                print(f"('{sw['name']} click', {click_count[i]})")
            
            # 4. 리스트를 활용하여 GPIO 전/후 값을 저장 (다음 루프를 위한 현재 값 저장)
            prev_values[i] = current_value
            
        time.sleep(0.05) # 바운싱 방지를 위해 짧은 지연 시간 설정

except KeyboardInterrupt:
    print("\n프로그램을 종료합니다.")
    pass

finally:
    GPIO.cleanup() # GPIO 설정 초기화
