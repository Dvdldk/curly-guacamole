from Pico_ePaper_3_7 import EPD_3in7
import time

print("1. Début du test ePaper...")
try:
    epd = EPD_3in7()
    print("2. Initialisation OK")
    epd.EPD_3IN7_1Gray_init()  # Utilisez l'init 1Gray (plus simple)
    print("3. Init 1Gray OK")
    epd.image1Gray.fill(0xFF)  # Blanc
    epd.image1Gray.text("Test", 50, 100, epd.black)
    epd.EPD_3IN7_1Gray_Display(epd.buffer_1Gray)
    print("4. Affichage demandé - attendez 5 secondes...")
    time.sleep(5)
    print("5. Test terminé. L'écran devrait afficher 'Test'.")
except KeyboardInterrupt:
    print("❌ Interruption par l'utilisateur (Ctrl+C)")
except Exception as e:
    print(f"❌ Erreur: {e}")