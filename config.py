# =============================================
# config.py - Configuration pour ePaper 3.7" + BME680
# =============================================

# --- Intervalles (ms) ---
DISPLAY_INTERVAL = 30000    # 30 secondes (rafraîchissement lent pour ePaper)
SAVE_INTERVAL = 300000      # 5 minutes
SLEEP_TIMEOUT = 60000       # 1 minute d'inactivité
CACHE_INTERVAL = 60000      # 1 minute
STATS_INTERVAL = 600000     # 10 minutes

# --- Chemins des fichiers ---
DATA_FILE = "data.csv"
BACKUP_FILE = "data_backup.csv"
TEMP_FILE = "data_temp.csv"

# --- Stockage ---
MAX_FLASH_USAGE = 0.7
FLASH_SIZE = 2 * 1024 * 1024
MAX_FILE_SIZE = int(MAX_FLASH_USAGE * FLASH_SIZE)

# --- CSV ---
CSV_HEADER = "timestamp,temperature,humidity,pressure,gas,iaq\n"
LINE_FORMAT = "{},{:.2f},{:.2f},{:.2f},{},{}\n"

# --- Écran ePaper 3.7" ---
WIDTH = 480
HEIGHT = 280

# --- Broches SPI pour l'ePaper ---
SPI_SCK_PIN = 10   # GP10 (broche 14)
SPI_MOSI_PIN = 11  # GP11 (broche 15)
SPI_CS_PIN = 17    # GP17 (broche 22)
SPI_DC_PIN = 16    # GP16 (broche 21)
SPI_RST_PIN = 19   # GP19 (broche 25)
SPI_BUSY_PIN = 18  # GP18 (broche 24)

# --- Broches I2C pour le BME680 ---
I2C_SDA_PIN = 0    # GP0 (broche 1)
I2C_SCL_PIN = 1    # GP1 (broche 2)

# --- Broches des boutons ---
BUTTON_PINS = {
    "A": 12,  # GP12 (broche 16)
    "B": 13,  # GP13 (broche 17)
    "X": 14,  # GP14 (broche 18)
    "Y": 15   # GP15 (broche 19)
}

# --- Plages des capteurs ---
SENSOR_RANGES = {
    "temp": (0, 50),      # °C
    "hum": (0, 100),      # %
    "press": (800, 1200), # hPa
    "gas": (0, 1000000),  # Ω
    "iaq": (0, 500)       # Indice qualité air
}

# --- Unités ---
UNITS = {
    "temperature": "C",
    "humidity": "%",
    "pressure": "hPa",
    "iaq": "",
    "gas": "Ohm"
}

# --- Noms affichables ---
METRIC_NAMES = {
    "temperature": "Temperature",
    "humidity": "Humidite",
    "pressure": "Pression",
    "iaq": "IAQ",
    "gas": "Gaz"
}

# --- Couleurs pour ePaper (0=blanc, 1=noir) ---
COLORS = {
    "BG": 0,               # Fond blanc
    "TEXT": 1,             # Texte noir
    "TITLE": 1,            # Titre noir
    "SUBTITLE": 1,        # Sous-titre noir
    "SUCCESS": 1,         # Succès
    "WARNING": 1,         # Avertissement
    "ERROR": 1,           # Erreur
    "INFO": 1,            # Info
    "GRAY_LIGHT": 0,      # Gris clair → blanc
    "MENU_SELECTED": 1,   # Sélectionné
    "MENU_UNSELECTED": 0, # Non sélectionné
}

# --- Couleurs IAQ (0=blanc, 1=noir) ---
IAQ_COLORS = {
    (0, 50): 0,     # Bon (vert → blanc)
    (51, 100): 0,   # Bon
    (101, 150): 1,  # Moyen (jaune → noir)
    (151, 200): 1,  # Mauvais
    (201, 250): 1,
    (251, 350): 1,
    (351, 500): 1,
}

# --- Tailles de texte ---
TEXT_SCALES = {
    "title": 3,
    "subtitle": 2,
    "label": 2,
    "value": 2,
    "small": 1,
}

# --- Marges et espacements ---
LAYOUT = {
    "margin_top": 10,
    "margin_left": 20,
    "margin_right": 20,
    "margin_bottom": 10,
    "line_spacing": 50,
    "bar_height": 30,
    "padding": 10,
}

# --- Configuration des histogrammes (AJOUTEZ CES LIGNES) ---
HISTOGRAM_HEIGHT = 80        # Hauteur de la zone de l'histogramme
VALUE_DISPLAY_HEIGHT = 30     # Hauteur de la zone d'affichage de la valeur
HISTOGRAM_BAR_WIDTH = 4       # Largeur de chaque barre
HISTOGRAM_BAR_SPACING = 1    # Espacement entre les barres
HISTOGRAM_MAX_BARS = 50       # Nombre maximum de barres à afficher