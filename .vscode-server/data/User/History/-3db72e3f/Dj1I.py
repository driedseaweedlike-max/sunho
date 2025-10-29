import serial
import time

# 시리얼 포트 설정
# /dev/ttyS0는 예시 포트이며, 실제 환경에 맞게 수정해야 합니다.
bleSerial = serial.Serial("/dev/ttyS0", baudrate=9600, timeout=1.0)

try:
    # 무한 루프를 돌며 데이터 전송
    while True:
        # 전송할 문자열 정의 (끝에 \r\n는 캐리지 리턴 및 라인 피드를 의미, 줄바꿈 역할)
        sendData = "I am raspberry \r\n"
        
        # 문자열을 바이트(bytes)로 인코딩하여 시리얼 포트로 전송
        bleSerial.write( sendData.encode() )
        
        # 1.0초 대기
        time.sleep(1.0)

except KeyboardInterrupt:
    # Ctrl+C 입력 시 루프를 빠져나오고 프로그램을 종료합니다.
    pass

# 프로그램 종료 시 시리얼 포트를 닫아줍니다.
bleSerial.close()