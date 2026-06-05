# =============================================
# sensor.py - Gestion du capteur BME680 pour ePaper
# =============================================
from pimoroni_i2c import PimoroniI2C
from breakout_bme68x import BreakoutBME68X
from config import I2C_SDA_PIN, I2C_SCL_PIN
from utils import handle_error, is_valid_sensor_value
from bsec_iaq import IAQCalculator


class DummyBME68X:
    """Capteur factice utilise si le vrai capteur ne repond pas."""

    def read(self):
        return (20.0, 101325.0, 50.0, 100000, 0, 0, 0)


class SensorManager:
    """Gere le BME680 Pimoroni et retourne (temp, hum, press, gas, iaq)."""

    def __init__(self):
        self.bme = None
        self.last_reading = None
        self.iaq = IAQCalculator()
        self.last_iaq_result = None
        self.init_sensor()

    def init_sensor(self):
        try:
            i2c = PimoroniI2C(sda=I2C_SDA_PIN, scl=I2C_SCL_PIN)
            self.bme = BreakoutBME68X(i2c)
            print("BME680 initialise avec succes !")
            test_data = self.read_raw_data()
            if test_data:
                print(
                    "Lecture test: Temp={:.1f}C, Hum={:.1f}%, Press={:.1f}hPa, IAQ={}".format(
                        test_data[0], test_data[1], test_data[2], test_data[4]
                    )
                )
        except Exception as e:
            print("Erreur BME680: {}".format(e))
            self.bme = DummyBME68X()
            handle_error(e, "Init BME680")

    def read_raw_data(self):
        """Lit les donnees et normalise les unites.

        Pimoroni BreakoutBME68X.read() renvoie:
        (temperature C, pressure Pa, humidity %RH, gas ohms, status, gas_index, meas_index)

        L'IAQ passe par IAQCalculator: BSEC natif si disponible, fallback sinon.
        """
        if not self.bme:
            return None
        try:
            data = self.bme.read()
            if not data:
                return None

            if isinstance(data, tuple):
                temp = data[0]
                press = data[1] / 100.0
                hum = data[2]
                gas = data[3]
                status = data[4] if len(data) > 4 else 0
                iaq_result = self.iaq.process(temp, hum, press, gas, status)
                self.last_iaq_result = iaq_result
                return (temp, hum, press, gas, iaq_result.iaq)

            if isinstance(data, dict):
                temp = data.get("temperature", 20.0)
                hum = data.get("humidity", 50.0)
                press = data.get("pressure", 1013.25)
                gas = data.get("gas", 100000)
                iaq_result = self.iaq.process(temp, hum, press, gas, 0)
                self.last_iaq_result = iaq_result
                iaq = data.get("iaq", iaq_result.iaq)
                return (temp, hum, press, gas, iaq)

            return None
        except Exception as e:
            handle_error(e, "Lecture BME680")
            return None

    def read_data(self):
        raw_data = self.read_raw_data()
        if not raw_data:
            return None
        temp, hum, press, gas, iaq = raw_data
        if not all([
            is_valid_sensor_value("temp", temp),
            is_valid_sensor_value("hum", hum),
            is_valid_sensor_value("press", press),
            is_valid_sensor_value("gas", gas),
            is_valid_sensor_value("iaq", iaq),
        ]):
            handle_error(
                "Donnees invalides: T={}C, H={}%, P={}hPa, IAQ={}".format(temp, hum, press, iaq),
                "Validation",
            )
            return None
        self.last_reading = (temp, hum, press, gas, iaq)
        return temp, hum, press, gas, iaq

    def get_last_reading(self):
        return self.last_reading

    def is_sensor_ready(self):
        return self.bme is not None

    def get_sensor_status(self):
        if self.bme and not isinstance(self.bme, DummyBME68X):
            return "OK", "Capteur BME680 fonctionnel ({})".format(self.iaq.status_text())
        return "ERREUR", "Capteur en mode factice"

    def get_all_metrics(self):
        data = self.read_data()
        if data:
            temp, hum, press, gas, iaq = data
            result = self.last_iaq_result
            return {
                "temperature": temp,
                "humidity": hum,
                "pressure": press,
                "iaq": iaq,
                "gas": gas,
                "iaq_accuracy": result.accuracy if result else 0,
                "iaq_source": result.source if result else "APPROX",
                "iaq_label": result.label if result else "",
            }
        return None
