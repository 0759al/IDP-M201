from machine import Pin
from time import sleep


sensor = Pin(18, Pin.IN)
current_ten_readings = []

while True:
  value = sensor.value()
  current_ten_readings.append(value)
  avg = sum(current_ten_readings)/len(current_ten_readings)
  if len(current_ten_readings) > 10:
    current_ten_readings.pop(0)
  sleep(0.1)
  print(avg)
  
  
