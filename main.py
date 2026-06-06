# main.py - Station Météo BME680 + ePaper 3.7"
# =============================================
=======
# =============================================
# main.py - Station Météo BME680 + ePaper 3.7"
# Câblage ePaper : GP11 = MOSI, CLK = GP10, CS = GP9, DC = GP8, RST = GP12, BUSY = GP13
# ==========================================================================================
# main.py - Station Météo BME680 + ePaper 3.7"
# =============================================
from machine import Pin, RTC
import time
import sys

from config import DISPLAY_INTERVAL, SAVE_INTERVAL, SLEEP_TIMEOUT, BUTTON_PINS
from display import DisplayManager
from sensor import SensorManager
from storage import StorageManager
from menu import MenuManager
from histogram import HistogramManager
from utils import COLORS, handle_error, format_timestamp

class WeatherStation:
    def __init__(self):
        print("Initialisation station meteo...")
        self.display = DisplayManager()
        print("DisplayManager OK")
        self.sensor = SensorManager()
        print("SensorManager OK")
        self.storage = StorageManager()
        print("StorageManager OK")
        self.menu = MenuManager(self.display)
        self.menu.storage = self.storage
        self.menu.station = self
        print("MenuManager OK")
        self.histogram_manager = HistogramManager(self.display)
        print("HistogramManager OK")
        self.rtc = RTC()
        self.current_screen = "home"
        self.last_activity_time = time.ticks_ms()
        self.last_display_update = 0
        self.last_data_save = 0
        self.last_displayed_data = None
        self.in_sleep_mode = False
        self.in_time_input = False
        self.current_histogram_metric = None

    def get_timestamp(self):
        try:
            year, month, day, _, hour, minute, _, _ = self.rtc.datetime()
            return format_timestamp(year, month, day, hour, minute)
        except: return "2026-01-01 00:00"

    def get_button_pressed(self):
        for button, pin_num in BUTTON_PINS.items():
            pin = Pin(pin_num, Pin.IN, Pin.PULL_UP)
            if pin.value() == 0: return button
        return None

    def reset_sleep_timer(self):
        self.last_activity_time = time.ticks_ms()
        if self.in_sleep_mode: self.wake_up()

    def check_sleep_mode(self):
        if time.ticks_diff(time.ticks_ms(), self.last_activity_time) > SLEEP_TIMEOUT:
            if not self.in_sleep_mode: self.enter_sleep_mode()

    def enter_sleep_mode(self):
        self.in_sleep_mode = True
        self.display.show_sleep_screen()
        print("Mode veille active.")

    def wake_up(self):
        self.in_sleep_mode = False
        self.display.wake_up()
        self.force_data_refresh()
        print("Reveil du mode veille.")

    def force_data_refresh(self):
        data = self.sensor.read_data()
        if data:
            self.show_sensor_data(data)

    def show_sensor_data(self, data):
        temp, hum, press, gas, iaq = data
        iaq_result = getattr(self.sensor, "last_iaq_result", None)
        self.display.show_data(
            temp,
            hum,
            press,
            iaq,
            gas,
            iaq_label=iaq_result.label if iaq_result else None,
            iaq_accuracy=iaq_result.accuracy if iaq_result else None,
            iaq_source=iaq_result.source if iaq_result else None,
        )
        self.last_displayed_data = (temp, hum, press, iaq)

    def wait_for_time_input(self):
        self.in_time_input = True
        time_input_state = self.menu.get_time_input_state()
        self.display.show_time_input_screen(
            field_values=time_input_state["FIELD_VALUES"],
            current_field_index=time_input_state["current_field_index"],
            FIELDS=time_input_state["FIELDS"]
        )
        while self.in_time_input:
            button = self.get_button_pressed()
            if button:
                self.reset_sleep_timer()
                if self.handle_time_button(button): return
            time.sleep(0.1)

    def handle_time_button(self, button):
        time_input_state = self.menu.get_time_input_state()
        current_field_index = time_input_state["current_field_index"]
        FIELDS = time_input_state["FIELDS"]
        if current_field_index >= len(FIELDS): return False
        field = FIELDS[current_field_index]
        if button == "A" and field != "Confirmer":
            self.menu.increment_time_field(field)
            time_input_state = self.menu.get_time_input_state()
            self.display.show_time_input_screen(
                field_values=time_input_state["FIELD_VALUES"],
                current_field_index=current_field_index, FIELDS=FIELDS
            )
        elif button == "B" and field != "Confirmer":
            self.menu.decrement_time_field(field)
            time_input_state = self.menu.get_time_input_state()
            self.display.show_time_input_screen(
                field_values=time_input_state["FIELD_VALUES"],
                current_field_index=current_field_index, FIELDS=FIELDS
            )
        elif button == "X":
            if field == "Confirmer":
                self.set_rtc_from_input()
                self.in_time_input = False
                self.display.show_message("Heure reglee!", COLORS["SUCCESS"])
                return True
            else:
                self.menu.next_time_field()
                time_input_state = self.menu.get_time_input_state()
                self.display.show_time_input_screen(
                    field_values=time_input_state["FIELD_VALUES"],
                    current_field_index=time_input_state["current_field_index"], FIELDS=FIELDS
                )
        elif button == "Y":
            self.in_time_input = False
            self.menu.reset_time_input()
            return True
        return False

    def set_rtc_from_input(self):
        field_values = self.menu.get_time_input_values()
        year = field_values.get("Année", field_values.get("Annee", 2026))
        month, day = field_values["Mois"], field_values["Jour"]
        hour, minute = field_values["Heure"], field_values["Minute"]
        try:
            self.rtc.datetime((year, month, day, 0, hour, minute, 0, None))
            print(f"RTC regle: {year}-{month:02d}-{day:02d} {hour:02d}:{minute:02d}")
        except Exception as e:
            handle_error(e, "RTC", self.display)

    def handle_button(self, button):
        self.reset_sleep_timer()
        if self.menu.in_menu:
            if self.menu.handle_button(button): self.menu.in_menu = False; self.force_data_refresh()
        elif self.menu.in_confirmation:
            self.menu.handle_confirmation_button(button)
        elif self.in_time_input: pass
        elif self.current_histogram_metric:
            self.handle_histogram_button(button)
        else:
            if button == "Y": self.menu.in_menu = True; self.menu.current_menu = "main"; self.menu.current_index = 0; self.menu.show()
            elif button == "X": self.force_data_refresh()
            elif button == "A":
                stats = self.storage.get_stats(1)
                self.display.show_stats(stats, 1)
            elif button == "B": self.show_histogram("temperature")

    def handle_histogram_button(self, button):
        if button == "Y": self.current_histogram_metric = None; self.force_data_refresh()
        elif button == "X":
            metrics = ["temperature", "humidity", "pressure", "iaq"]
            idx = metrics.index(self.current_histogram_metric)
            self.show_histogram(metrics[(idx + 1) % len(metrics)])

    def show_histogram(self, metric_name):
        self.current_histogram_metric = metric_name
        self.refresh_histogram()

    def refresh_histogram(self):
        if self.current_histogram_metric:
            recent_data = self.storage.get_recent_data(50)
            metric_values = []
            metric_to_field = {"temperature": 1, "humidity": 2, "pressure": 3, "iaq": 5}
            if self.current_histogram_metric in metric_to_field:
                field_idx = metric_to_field[self.current_histogram_metric]
                for entry in recent_data:
                    if len(entry) > field_idx: metric_values.append(entry[field_idx])
                current_metrics = self.sensor.get_all_metrics()
                current_value = current_metrics.get(self.current_histogram_metric) if current_metrics else None
            self.histogram_manager.show_metric_screen(self.current_histogram_metric, metric_values, current_value)

    def run(self):
        self.display.show_splash_screen()
        time.sleep(2)
        self.force_data_refresh()
        while True:
            current_time = time.ticks_ms()
            button = self.get_button_pressed()
            if button: self.handle_button(button)
            if time.ticks_diff(current_time, self.last_display_update) >= DISPLAY_INTERVAL:
                data = self.sensor.read_data()
                if data:
                    self.show_sensor_data(data)
                    self.last_display_update = current_time
            if time.ticks_diff(current_time, self.last_data_save) >= SAVE_INTERVAL:
                data = self.sensor.read_data()
                if data:
                    temp, hum, press, gas, iaq = data
                    self.storage.write_data(self.get_timestamp(), temp, hum, press, gas, iaq)
                    self.last_data_save = current_time
                    print(f"Donnees sauvegardees: {self.get_timestamp()}")
            if not self.menu.in_menu and not self.menu.in_confirmation and not self.in_time_input:
                self.check_sleep_mode()
            time.sleep(0.1)

if __name__ == "__main__":
    try:
        WeatherStation().run()
    except Exception as e:
        print(f"Erreur fatale: {e}")
        try:
            DisplayManager().show_message(f"Erreur:\n{str(e)[:100]}", COLORS["ERROR"])
        except: pass
