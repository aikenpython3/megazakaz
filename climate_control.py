import os
import glob
import time
import RPi.GPIO as GPIO

RELAY_PIN = 17

GPIO.setmode(GPIO.BCM)
GPIO.setup(RELAY_PIN, GPIO.OUT)
GPIO.output(RELAY_PIN, GPIO.LOW)

os.system('modprobe w1-gpio')
os.system('modprobe w1-therm')

base_dir = '/sys/bus/w1/devices/'
device_folder = glob.glob(base_dir + '28*')[0]
device_file = device_folder + '/w1_slave'

def read_temp_raw():
    """Читает сырые данные из файла датчика"""
    with open(device_file, 'r') as f:
        lines = f.readlines()
    return lines

def read_temp():
    """Парсит температуру из данных"""
    lines = read_temp_raw()
    while lines[0].strip()[-3:] != 'YES':
        time.sleep(0.2)
        lines = read_temp_raw()
    equals_pos = lines[1].find('t=')
    if equals_pos != -1:
        temp_string = lines[1][equals_pos+2:]
        temp_c = float(temp_string) / 1000.0
        return temp_c

try:
    print("Запуск системы климат-контроля...")
    while True:
        temp = read_temp()
        print(f"Текущая температура: {temp:.2f} °C")

        if temp > 25 or temp < 15:
            print("Включение вентиляции")
            GPIO.output(RELAY_PIN, GPIO.HIGH)
        else:
            print("Выключение вентиляции")
            GPIO.output(RELAY_PIN, GPIO.LOW)

        time.sleep(5)

except KeyboardInterrupt:
    print("Остановка программы пользователем")
finally:
    GPIO.output(RELAY_PIN, GPIO.LOW)
    GPIO.cleanup()