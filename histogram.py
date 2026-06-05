# =============================================
# histogram.py - Histogrammes framebuf pour Waveshare ePaper 3.7
# =============================================

from config import (
    WIDTH, HEIGHT, HISTOGRAM_HEIGHT, VALUE_DISPLAY_HEIGHT,
    HISTOGRAM_BAR_WIDTH, HISTOGRAM_BAR_SPACING, HISTOGRAM_MAX_BARS
)
from utils import get_metric_unit, get_metric_display_name
from bsec_iaq import iaq_label


class HistogramManager:
    """Affiche des histogrammes avec le FrameBuffer du driver Waveshare."""

    def __init__(self, display):
        self.display = display
        self.WIDTH = WIDTH
        self.HEIGHT = HEIGHT

    def draw_histogram(self, data_values, metric_name, current_value=None):
        if not data_values:
            self._draw_empty_histogram(metric_name, current_value)
            return

        data_values = data_values[-HISTOGRAM_MAX_BARS:]
        min_val = min(data_values)
        max_val = max(data_values)
        value_range = max(max_val - min_val, 1)

        self._draw_histogram_background(metric_name, min_val, max_val)

        bar_count = len(data_values)
        total_width = (
            bar_count * HISTOGRAM_BAR_WIDTH +
            max(0, bar_count - 1) * HISTOGRAM_BAR_SPACING
        )
        start_x = max(10, (self.WIDTH - total_width) // 2)
        bottom_y = HEIGHT - VALUE_DISPLAY_HEIGHT - 12

        for i, value in enumerate(data_values):
            bar_height = int(((value - min_val) / value_range) * HISTOGRAM_HEIGHT)
            bar_height = max(1, bar_height)
            x = start_x + i * (HISTOGRAM_BAR_WIDTH + HISTOGRAM_BAR_SPACING)
            y = bottom_y - bar_height
            self.display.display.image1Gray.fill_rect(
                x, y, HISTOGRAM_BAR_WIDTH, bar_height, self.display.display.black
            )

        if current_value is not None:
            self._draw_current_value(metric_name, current_value)

        self.display.update()

    def _draw_histogram_background(self, metric_name, min_val=None, max_val=None):
        self.display.clear()
        self.display.draw_border()
        fb = self.display.display.image1Gray
        black = self.display.display.black

        display_name = get_metric_display_name(metric_name)
        fb.text(display_name, 15, 10, black)

        top_y = HEIGHT - VALUE_DISPLAY_HEIGHT - HISTOGRAM_HEIGHT - 12
        bottom_y = HEIGHT - VALUE_DISPLAY_HEIGHT - 12
        fb.hline(10, bottom_y, self.WIDTH - 20, black)
        fb.vline(10, top_y, HISTOGRAM_HEIGHT, black)

        if min_val is not None and max_val is not None:
            fb.text("{:.1f}".format(max_val), 15, top_y, black)
            fb.text("{:.1f}".format(min_val), 15, bottom_y - 12, black)

    def _draw_current_value(self, metric_name, value):
        fb = self.display.display.image1Gray
        black = self.display.display.black
        display_name = get_metric_display_name(metric_name)
        unit = get_metric_unit(metric_name)
        if metric_name == "iaq":
            value_str = "{} {}".format(int(value), iaq_label(value))
        else:
            value_str = "{:.1f}{}".format(value, unit)
        fb.text("{}: {}".format(display_name, value_str), 15, HEIGHT - VALUE_DISPLAY_HEIGHT + 5, black)

    def _draw_empty_histogram(self, metric_name, current_value):
        self._draw_histogram_background(metric_name)
        fb = self.display.display.image1Gray
        black = self.display.display.black
        fb.text("Pas de donnees", WIDTH // 2 - 55, HEIGHT // 2 - 10, black)
        if current_value is not None:
            self._draw_current_value(metric_name, current_value)
        self.display.update()

    def show_metric_screen(self, metric_name, data_values, current_value):
        self.draw_histogram(data_values, metric_name, current_value)
        fb = self.display.display.image1Gray
        black = self.display.display.black
        fb.text("Y:Retour X:Suivant", 15, HEIGHT - 14, black)
        self.display.update()
