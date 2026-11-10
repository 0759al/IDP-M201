from machine import Pin
from time import sleep
import statistics

sensor = Pin(18, Pin.IN)
current_ten_readings = []

while True:
  value = sensor.value()
  current_ten_readings.append(value)
  avg = statistics.mean(current_ten_readings)
  if len(current_ten_readings) > 10:
    current_ten_readings.pop(0)
  sleep(0.1)
  print(avg)
  
  
