# =============================================
# bsec_iaq.py - Couche IAQ BSEC-ready pour BME680
# =============================================
import math
import time


BSEC_LIBRARY_PATH = "C:/Users/evnnl/Downloads/bsec2-6-1-0_generic_release_22102024"
BSEC_CONFIG = "algo/bsec_IAQ/config/bme680/bme680_iaq_33v_3s_4d/bsec_iaq.c"
BSEC_SAMPLE_RATE = "BSEC_SAMPLE_RATE_LP"


def iaq_label(iaq):
    if iaq <= 50:
        return "Excellent"
    if iaq <= 100:
        return "Bon"
    if iaq <= 150:
        return "Moyen"
    if iaq <= 200:
        return "Mauvais"
    if iaq <= 300:
        return "Tres mauvais"
    return "Severe"


class IAQResult:
    def __init__(self, iaq=0, accuracy=0, source="APPROX", label=None, static_iaq=None, bvoc=None, eco2=None):
        self.iaq = int(max(0, min(500, iaq)))
        self.accuracy = int(max(0, min(3, accuracy)))
        self.source = source
        self.label = label or iaq_label(self.iaq)
        self.static_iaq = static_iaq
        self.bvoc = bvoc
        self.eco2 = eco2


class IAQCalculator:
    """Calcule l'IAQ.

    Si un module natif bsec_native est disponible dans le firmware MicroPython,
    il est utilise. Sinon, un estimateur robuste garde l'interface fonctionnelle.
    """

    def __init__(self):
        self.native = None
        self.source = "APPROX"
        self.gas_baseline = None
        self.min_gas = None
        self.max_gas = None
        self.samples = 0
        self.last_result = IAQResult(source=self.source)
        self._init_native()

    def _init_native(self):
        try:
            import bsec_native
            self.native = bsec_native
            if hasattr(self.native, "init"):
                self.native.init()
            self.source = "BSEC"
            self.last_result.source = "BSEC"
            print("BSEC natif disponible.")
        except Exception as e:
            self.native = None
            self.source = "APPROX"
            print("BSEC natif indisponible, estimation IAQ active: {}".format(e))

    def process(self, temp, humidity, pressure_hpa, gas_ohms, status=0):
        if self.native:
            native_result = self._process_native(temp, humidity, pressure_hpa, gas_ohms)
            if native_result:
                self.last_result = native_result
                return native_result

        result = self._process_fallback(temp, humidity, pressure_hpa, gas_ohms, status)
        self.last_result = result
        return result

    def _process_native(self, temp, humidity, pressure_hpa, gas_ohms):
        try:
            timestamp_ms = time.ticks_ms()
            out = self.native.process(temp, humidity, pressure_hpa * 100.0, gas_ohms, timestamp_ms)
            if isinstance(out, dict):
                return IAQResult(
                    iaq=out.get("iaq", 0),
                    accuracy=out.get("accuracy", out.get("iaq_accuracy", 0)),
                    source="BSEC",
                    label=out.get("label", None),
                    static_iaq=out.get("static_iaq", None),
                    bvoc=out.get("bvoc", None),
                    eco2=out.get("eco2", None),
                )
            if isinstance(out, tuple):
                iaq = out[0]
                accuracy = out[1] if len(out) > 1 else 0
                static_iaq = out[2] if len(out) > 2 else None
                return IAQResult(iaq=iaq, accuracy=accuracy, source="BSEC", static_iaq=static_iaq)
        except Exception as e:
            print("Erreur BSEC natif, fallback IAQ: {}".format(e))
            self.native = None
            self.source = "APPROX"
        return None

    def _process_fallback(self, temp, humidity, pressure_hpa, gas_ohms, status=0):
        self.samples += 1
        gas_ohms = max(1.0, float(gas_ohms))
        humidity = max(0.0, min(100.0, float(humidity)))

        if self.gas_baseline is None:
            self.gas_baseline = gas_ohms
            self.min_gas = gas_ohms
            self.max_gas = gas_ohms
        else:
            alpha = 0.02 if self.samples > 20 else 0.12
            self.gas_baseline = (1.0 - alpha) * self.gas_baseline + alpha * gas_ohms
            self.min_gas = min(self.min_gas, gas_ohms)
            self.max_gas = max(self.max_gas, gas_ohms)

        # Gaz bas par rapport au baseline => air moins bon.
        gas_ratio = gas_ohms / max(self.gas_baseline, 1.0)
        gas_penalty = max(0.0, min(320.0, -math.log(max(gas_ratio, 0.05)) * 180.0))
        gas_penalty *= min(1.0, max(0.15, self.samples / 30.0))

        # BSEC utilise l'humidite compensee; ici on cible 40 %RH comme zone de confort.
        humidity_penalty = abs(humidity - 40.0) * 2.5

        # Petite penalite si le statut gaz n'est pas exploitable.
        status_penalty = 0 if status else 20

        accuracy = self._fallback_accuracy()
        iaq = 25 + gas_penalty + humidity_penalty + status_penalty
        if accuracy < 2:
            iaq = min(iaq, 150)
            label = "Calib."
        else:
            label = None
        return IAQResult(iaq=iaq, accuracy=accuracy, source="APPROX", label=label)

    def _fallback_accuracy(self):
        if self.samples < 5:
            return 0
        if self.samples < 20:
            return 1
        if self.samples < 60:
            return 2
        return 3

    def status_text(self):
        if self.source == "BSEC":
            return "BSEC"
        return "APPROX A{}".format(self.last_result.accuracy)
