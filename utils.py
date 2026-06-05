# =============================================
# utils.py - Utilitaires pour ePaper (noir et blanc)
# =============================================
from machine import Pin
import time
from config import WIDTH, HEIGHT, SENSOR_RANGES, UNITS, METRIC_NAMES, COLORS

# Couleurs pour ePaper (0=blanc, 1=noir)
COLORS = {
    "BG": 0, "TEXT": 1, "TITLE": 1, "SUBTITLE": 1,
    "SUCCESS": 1, "WARNING": 1, "ERROR": 1, "INFO": 1,
    "GRAY_LIGHT": 0, "MENU_SELECTED": 1, "MENU_UNSELECTED": 0,
    "HISTOGRAM_BG": 0, "HISTOGRAM_GRID": 1
}

IAQ_COLORS = {
    (0, 50): 0, (51, 100): 0, (101, 150): 1,
    (151, 200): 1, (201, 250): 1, (251, 350): 1, (351, 500): 1
}

BAR_COLORS = {"temp": 1, "hum": 1, "press": 1, "iaq": 1}

SYMBOLS = {"temp": "C", "hum": "%", "press": "hPa", "iaq": "", "check": "+", "cross": "x", "arrow_right": ">"}

TEXT_SCALES = {"title": 3, "subtitle": 2, "label": 2, "value": 2, "small": 1}

LAYOUT = {"margin_top": 10, "margin_left": 20, "margin_right": 20, "margin_bottom": 10, "line_spacing": 50, "bar_height": 30, "padding": 10}

def handle_error(error, context="", display=None, color=None):
    print(f"[{context}] Erreur: {error}")
    if display:
        display.show_message(f"Erreur ({context}):\n{str(error)[:40]}", color or COLORS["ERROR"])

def format_timestamp(year, month, day, hour, minute, second=None):
    if second is not None:
        return f"{year:04d}-{month:02d}-{day:02d} {hour:02d}:{minute:02d}:{second:02d}"
    return f"{year:04d}-{month:02d}-{day:02d} {hour:02d}:{minute:02d}"

def get_max_day(month, year):
    if month in [4, 6, 9, 11]: return 30
    elif month == 2: return 29 if (year % 4 == 0 and year % 100 != 0) or (year % 400 == 0) else 28
    else: return 31

def time_diff_ms(start, end):
    return time.ticks_diff(end, start)

def clamp(value, min_val, max_val):
    return max(min_val, min(max_val, value))

def is_valid_sensor_value(value_type, value):
    if value_type in SENSOR_RANGES:
        min_val, max_val = SENSOR_RANGES[value_type]
        return min_val <= value <= max_val
    return True

def get_iaq_color(iaq_value):
    for (low, high), color in IAQ_COLORS.items():
        if low <= iaq_value <= high: return color
    return 1

def get_metric_color(metric_name):
    return COLORS.get(METRIC_COLORS.get(metric_name, "TEXT"), COLORS["TEXT"])

def get_metric_unit(metric_name):
    return UNITS.get(metric_name, "")

def get_metric_display_name(metric_name):
    return METRIC_NAMES.get(metric_name, metric_name)