import serial
import threading
import time
# 실제 GPIO 제어를 위한 라이브러리를 사용한다면 주석 해제 후 사용
# import RPi.GPIO as GPIO 

# =================================================================
# 1. 환경 설정 및 전역 변수
# =================================================================

# 블루투스 시리얼 포트 설정: 사용 환경에 맞게 '/dev/ttyS0' 부분을 수정하세요!
SERIAL_PORT = "/dev/ttyS0" 
BAUD_RATE = 9600

# 모터 드라이버 핀 설정 (예시입니다. 실제 하드웨어에 맞게 수정해야 함!)
# IN1, IN2, IN3, IN4: 모터 드라이버의 제어 핀
# ENA, ENB: 속도 제어(PWM) 핀 (PWM을 사용하지 않으면 3.3V 또는 5V에 연결)
# MOTOR_PINS = {
#     "IN1": 17,  # 왼쪽 모터 전진
#     "IN2": 18,  # 왼쪽 모터 후진
#     "IN3": 27,  # 오른쪽 모터 전진
#     "IN4": 22   # 오른쪽 모터 후진
#     # ENA/ENB 핀은 여기서는 생략하고, 전원 핀에 연결했다고 가정
# }

# gData: 시리얼 쓰레드가 수신한 명령을 저장하는 전역 변수
gData = "" 

# 시리얼 객체 초기화
try:
    bleSerial = serial.Serial(SERIAL_PORT, baudrate=BAUD_RATE, timeout=1.0)
    print(f"✅ 시리얼 포트 열림: {SERIAL_PORT} @ {BAUD_RATE}bps")
except serial.SerialException as e:
    print(f"❌ 시리얼 포트 오류: {e}")
    print("  -> 포트 경로(예: /dev/ttyS0, /dev/ttyUSB0)를 확인하고, 접근 권한을 확인하세요.")
    exit()

# =================================================================
# 2. 자동차 움직임 제어 함수
#    (과제 요구사항: go, back, left, right, stop 함수 구현)
#    TODO: 여기에 실제 모터 제어 코드를 작성해야 합니다.
# =================================================================

# def setup_gpio():
#     GPIO.setmode(GPIO.BCM)
#     for pin in MOTOR_PINS.values():
#         GPIO.setup(pin, GPIO.OUT)

def go():
    print("🚗 [전진 명령]: 모터에 전진 신호 전송...")
    # 예시: GPIO.output(MOTOR_PINS["IN1"], GPIO.HIGH)
    #       GPIO.output(MOTOR_PINS["IN2"], GPIO.LOW)
    #       ...
    # TODO: 전진 동작에 맞게 모터 제어 핀 HIGH/LOW 설정
    pass

def back():
    print("🚗 [후진 명령]: 모터에 후진 신호 전송...")
    # TODO: 후진 동작에 맞게 모터 제어 핀 HIGH/LOW 설정
    pass

def left():
    print("🚗 [좌회전 명령]: 모터에 좌회전 신호 전송...")
    # TODO: 좌회전 동작에 맞게 모터 제어 핀 HIGH/LOW 설정
    pass

def right():
    print("🚗 [우회전 명령]: 모터에 우회전 신호 전송...")
    # TODO: 우회전 동작에 맞게 모터 제어 핀 HIGH/LOW 설정
    pass

def stop():
    print("🛑 [정지 명령]: 모든 모터 정지 신호 전송...")
    # TODO: 모든 모터 제어 핀 LOW 설정
    pass

# =================================================================
# 3. 블루투스 수신 쓰레드 (`serial_thread`)
# =================================================================

def serial_thread():
    """백그라운드에서 블루투스 명령을 수신하여 gData에 저장"""
    global gData
    print("🔄 시리얼 수신 쓰레드 시작. 명령 대기 중...")
    
    # 이 쓰레드가 실행되는 동안 계속 시리얼 데이터를 수신합니다.
    while True:
        try:
            # 시리얼 포트에서 한 줄(\r\n이 포함된 데이터)을 읽습니다.
            data = bleSerial.readline()
            
            if data:
                # 바이트 데이터를 문자열로 디코딩하고, 앞뒤 공백/줄바꿈 문자를 제거합니다.
                decoded_data = data.decode('utf-8').strip()
                
                if decoded_data:
                    # 유효한 데이터가 있을 경우 gData에 저장합니다.
                    gData = decoded_data
                    # print(f"✅ 수신된 명령: {gData}") # 명령 수신 확인용 주석

        except Exception as e:
            # 통신 오류 발생 시
            # print(f"Serial Read Error: {e}") 
            time.sleep(0.1) # 짧게 대기 후 재시도

# =================================================================
# 4. 메인 루프 (명령 처리)
# =================================================================

def main_loop():
    """gData를 확인하여 명령에 맞는 함수를 호출하고 자동차를 구동"""
    global gData
    
    # BT 앱 명령과 함수를 매핑하는 딕셔너리 (소문자 기준)
    command_map = {
        "go": go,
        "back": back,
        "left": left,
        "right": right,
        "stop": stop,
        # BT 앱에서 매핑된 다른 명령도 추가 가능 (예: 'X' 버튼을 'stop'으로 매핑)
        "x": stop, 
        "m1": right # 이미지 참고: M1 버튼이 'right'으로 매핑되었다고 가정
    }
    
    last_command = ""
    print("🤖 자동차 제어 시스템 시작. 스마트폰 앱으로 명령을 보내세요.")
    
    try:
        # 1. 시리얼 수신 쓰레드 시작
        serial_t = threading.Thread(target=serial_thread)
        serial_t.daemon = True # 메인 종료 시 쓰레드도 종료
        serial_t.start()
        
        # 2. 무한 루프 (메인 처리 로직)
        while True:
            current_command = gData.lower() # gData를 소문자로 변환하여 가져옴
            
            # 새로운 명령이 command_map에 있고, 이전 명령과 다를 때만 실행
            if current_command in command_map and current_command != last_command:
                
                # 해당하는 함수 호출
                command_map[current_command]()
                
                # 마지막 명령 업데이트
                last_command = current_command
                
                # 명령 실행 후 gData를 초기화하지 않음 (계속 같은 명령을 유지할 수 있도록)
            
            # 명령 확인 주기: 0.1초 (100ms)마다 gData를 체크
            time.sleep(0.1)

    except KeyboardInterrupt:
        print("\n👋 프로그램 종료 요청...")
        
    finally:
        # 3. 프로그램 종료 시 정리 작업
        stop() # 안전하게 자동차 정지
        if 'bleSerial' in locals() and bleSerial.is_open:
            bleSerial.close()
        # if 'GPIO' in globals():
        #     GPIO.cleanup()
        print("✅ 시스템 정리 완료. 프로그램이 종료되었습니다.")


if __name__ == "__main__":
    # GPIO 설정 함수가 있다면 여기서 호출 (주석 처리)
    # setup_gpio()
    main_loop()