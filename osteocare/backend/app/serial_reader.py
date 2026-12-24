"""Reads 12 comma-separated values per line from the ESP32."""
import time
import serial

def read_forever(port, on_values):
    while True:
        try:
            with serial.Serial(port, 115200, timeout=2) as ser:
                while True:
                    parts = ser.readline().decode("utf-8", "ignore").strip().split(",")
                    if len(parts) != 12:
                        continue
                    try:
                        values = [float(p) for p in parts]
                    except ValueError:
                        continue
                    on_values(values)
        except serial.SerialException as error:
            print("Serial:", error)
            time.sleep(2)
