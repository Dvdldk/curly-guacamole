# display.py - Gestion de l'affichage pour ePaper 3.7" (Pico_ePaper_3_7.py)
# =============================================
=======
# =============================================
# display.py - Gestion de l'affichage pour ePaper 3.7" (Pico_ePaper_3_7.py)
# Câblage ePaper : GP11 = MOSI, CLK = GP10, CS = GP9, DC = GP8, RST = GP12, BUSY = GP13
# ==========================================================================================
# display.py - Gestion de l'affichage pour ePaper 3.7" (Pico_ePaper_3_7.py)
# =============================================
from Pico_ePaper_3_7 import EPD_3in7
from machine import Pin
from config import WIDTH, HEIGHT, LAYOUT, COLORS, TEXT_SCALES
from utils import handle_error
import time

class DisplayManager:
    """Gère l'affichage sur l'ePaper 3.7" avec Pico_ePaper_3_7.py."""

    def __init__(self):
        # Initialisation avec EPD_3in7
        self.display = EPD_3in7()
        self.WIDTH = WIDTH
        self.HEIGHT = HEIGHT
        self.last_displayed_data = None
        self.in_sleep_mode = False
        self.historical_min_max = {
            "temp": {"min": 0, "max": 40},
            "hum": {"min": 0, "max": 100},
            "press": {"min": 900, "max": 1100},
            "iaq": {"min": 0, "max": 500}
        }
        self.clear()  # Utilise EPD_3IN7_1Gray_Clear()

    def set_backlight(self, percent):
        """L'ePaper n'a pas de rétroéclairage."""
        pass

    def clear(self):
        """Efface l'écran (blanc) avec la méthode 1Gray_Clear()."""
        self.display.image1Gray.fill(self.display.white)
        self.display.EPD_3IN7_1Gray_init()  # Initialise en mode 1Gray
        self.display.EPD_3IN7_1Gray_Clear()  # Efface l'écran
        time.sleep(0.5)  # Délai pour le rafraîchissement

    def update(self):
        """Rafraîchit l'écran avec le buffer 1Gray."""
        self.display.EPD_3IN7_1Gray_Display(self.display.buffer_1Gray)
        time.sleep(3)  # ⏳ Délai de 3 secondes pour le rafraîchissement ePaper

    def draw_border(self):
        """Dessine une bordure."""
        self.display.image1Gray.rect(0, 0, self.WIDTH, self.HEIGHT, self.display.black)

    def draw_horizontal_bar(self, y, label, value, min_val, max_val, is_iaq=False, unit=""):
        """Dessine une barre de progression horizontale."""
        padding = LAYOUT["padding"]
        bar_height = LAYOUT["bar_height"]

        # Calculer la largeur de la barre
        if max_val > min_val:
            max_width = self.WIDTH - 2 * padding
            bar_width = max(0, min(max_width, int((value - min_val) / (max_val - min_val) * max_width)))
        else:
            bar_width = 0

        # Dessiner la barre de fond (blanche)
        self.display.image1Gray.fill_rect(padding, y, self.WIDTH - 2 * padding, bar_height, self.display.white)

        # Dessiner la barre de progression (noire)
        self.display.image1Gray.fill_rect(padding, y, bar_width, bar_height, self.display.black)

        # Afficher le label (noir)
        self.display.image1Gray.text(label, padding, y + 10, self.display.black)

        # Afficher la valeur (noir)
        if is_iaq:
            value_str = f"{int(value)}"
        else:
            value_str = f"{value:.1f}{unit}"
        text_width = len(value_str) * 12
        self.display.image1Gray.text(value_str, self.WIDTH - text_width - padding, y + 10, self.display.black)

        # Afficher les min/max (noir)
        range_str = f"{min_val:.0f}-{max_val:.0f}"
        self.display.image1Gray.text(range_str, self.WIDTH - 100, y + 10, self.display.black)

    def show_data(self, temp, hum, press, iaq, gas=None, iaq_label=None, iaq_accuracy=None, iaq_source=None):
        """Affiche les 4 données (Temp, Hum, Press, IAQ) avec des barres."""
        current_data = (temp, hum, press, iaq, iaq_accuracy, iaq_source)
        if current_data == self.last_displayed_data:
            return
        self.last_displayed_data = current_data
        self.update_historical_values(temp, hum, press, iaq)

        self.clear()
        self.draw_border()

        # Titre
        self.display.image1Gray.text("Station Meteo", LAYOUT["margin_left"], 10, self.display.black)
        self.display.image1Gray.text("BME680 + ePaper", LAYOUT["margin_left"], 30, self.display.black)
        if iaq_source:
            self.display.image1Gray.text("IAQ {}".format(iaq_source), self.WIDTH - 90, 30, self.display.black)

        # Positions Y pour les 4 barres
        bar_y_positions = [70, 130, 190, 250]

        # Barre Température
        self.draw_horizontal_bar(
            y=bar_y_positions[0],
            label="Temperature",
            value=temp,
            min_val=self.historical_min_max["temp"]["min"],
            max_val=self.historical_min_max["temp"]["max"],
            unit="C"
        )

        # Barre Humidité
        self.draw_horizontal_bar(
            y=bar_y_positions[1],
            label="Humidite",
            value=hum,
            min_val=self.historical_min_max["hum"]["min"],
            max_val=self.historical_min_max["hum"]["max"],
            unit="%"
        )

        # Barre Pression
        self.draw_horizontal_bar(
            y=bar_y_positions[2],
            label="Pression",
            value=press,
            min_val=self.historical_min_max["press"]["min"],
            max_val=self.historical_min_max["press"]["max"],
            unit="hPa"
        )

        # Barre IAQ
        self.draw_horizontal_bar(
            y=bar_y_positions[3],
            label="IAQ {}".format(iaq_label or ""),
            value=iaq,
            min_val=self.historical_min_max["iaq"]["min"],
            max_val=self.historical_min_max["iaq"]["max"],
            is_iaq=True
        )
        if iaq_accuracy is not None:
            self.display.image1Gray.text("A{}".format(iaq_accuracy), self.WIDTH - 35, 260, self.display.black)

        self.update()

    def update_historical_values(self, temp, hum, press, iaq):
        """Met à jour les min/max historiques."""
        self.historical_min_max["temp"]["min"] = min(self.historical_min_max["temp"]["min"], temp)
        self.historical_min_max["temp"]["max"] = max(self.historical_min_max["temp"]["max"], temp)
        self.historical_min_max["hum"]["min"] = min(self.historical_min_max["hum"]["min"], hum)
        self.historical_min_max["hum"]["max"] = max(self.historical_min_max["hum"]["max"], hum)
        self.historical_min_max["press"]["min"] = min(self.historical_min_max["press"]["min"], press)
        self.historical_min_max["press"]["max"] = max(self.historical_min_max["press"]["max"], press)
        self.historical_min_max["iaq"]["min"] = min(self.historical_min_max["iaq"]["min"], iaq)
        self.historical_min_max["iaq"]["max"] = max(self.historical_min_max["iaq"]["max"], iaq)

    def show_message(self, message, color=None, duration=5.0):
        """Affiche un message temporaire."""
        self.clear()
        lines = message.split('\n')
        for i, line in enumerate(lines):
            self.display.image1Gray.text(line, 50, 100 + i * 30, self.display.black)
        self.update()
        if duration > 0:
            time.sleep(duration)

    def show_confirmation(self, message):
        """Affiche une demande de confirmation."""
        self.clear()
        self.draw_border()
        lines = message.split('\n')
        y = 80
        for line in lines:
            self.display.image1Gray.text(line, 40, y, self.display.black)
            y += 25
        self.display.image1Gray.text("A: Oui", 80, 190, self.display.black)
        self.display.image1Gray.text("B: Non", 260, 190, self.display.black)
        self.update()

    def show_splash_screen(self):
        """Affiche l'écran de démarrage."""
        self.clear()
        self.display.image1Gray.text("Station Meteo", 150, 100, self.display.black)
        self.display.image1Gray.text("BME680 + ePaper", 130, 140, self.display.black)
        self.display.image1Gray.text("Initialisation...", 160, 180, self.display.black)
        self.update()

    def show_sleep_screen(self):
        """Affiche l'écran de veille."""
        self.clear()
        self.display.image1Gray.text("Mode veille...", 180, 120, self.display.black)
        self.display.image1Gray.text("Bouton pour reveil", 140, 160, self.display.black)
        self.update()
        self.in_sleep_mode = True

    def wake_up(self):
        """Réveille l'écran."""
        self.in_sleep_mode = False

    def show_time_input_screen(self, field_values, current_field_index, FIELDS):
        """Affiche l'écran de saisie de l'heure."""
        self.clear()
        y = 40
        for i, field in enumerate(FIELDS):
            if i == current_field_index:
                self.display.image1Gray.rect(30, y - 5, 200, 25, self.display.black)
            self.display.image1Gray.text(f"{field}: {field_values.get(field, '')}", 40, y, self.display.black)
            y += 30
        self.update()

    def show_menu(self, menu_items, current_index, title="Menu", space_used=0.0, line_count=0):
        """Affiche un menu."""
        self.clear()
        self.display.image1Gray.text(title, 20, 10, self.display.black)
        self.display.image1Gray.text(f"Espace: {space_used:.0f}%", self.WIDTH - 120, 10, self.display.black)
        self.display.image1Gray.text(f"Lignes: {line_count}", self.WIDTH - 120, 30, self.display.black)

        y = 50
        for i, item in enumerate(menu_items):
            if i == current_index:
                self.display.image1Gray.rect(10, y - 5, 300, 25, self.display.black)
                self.display.image1Gray.text("> " + item, 20, y, self.display.black)
            else:
                self.display.image1Gray.text(item, 30, y, self.display.black)
            y += 30
        self.update()

    def show_stats(self, stats, n_days):
        """Affiche les statistiques."""
        self.clear()
        self.display.image1Gray.text(f"Stats ({n_days}j)", 20, 10, self.display.black)
        y = 40
        for metric, stat in stats.items():
            if stat["min"] is not None:
                self.display.image1Gray.text(
                    f"{metric}: {stat['min']:.1f}-{stat['max']:.1f} (avg: {stat['avg']:.1f})",
                    20, y, self.display.black
                )
                y += 30
        self.update()
