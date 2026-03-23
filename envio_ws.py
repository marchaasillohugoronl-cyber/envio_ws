from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
import time
import urllib.parse
import polars as pl

# =========================
#  Leer CSV
# =========================

df = pl.read_csv("numeros.csv")

# =========================
#  Configurar Brave
# =========================

options = webdriver.ChromeOptions()
options.binary_location = "/usr/bin/brave"
options.add_argument("--user-data-dir=/home/hugo/selenium-brave")
options.add_argument("--start-maximized")

driver = webdriver.Chrome(options=options)
wait = WebDriverWait(driver, 40)

# =========================
#  Abrir WhatsApp
# =========================

driver.get("https://web.whatsapp.com")
print("[+] Escanea QR y presiona ENTER cuando veas tus chats")
input()

# =========================
#  Envío de mensajes
# =========================

for row in df.iter_rows(named=True):

    numero = str(row["numero"])
    nombre = row["nombre"]
    alumno = row.get("alumno", "su hijo(a)")

    # Prefijo Perú
    if not numero.startswith("51"):
        numero = "51" + numero

    mensaje = f"Hola {nombre}, {alumno} tiene una notificación pendiente."
    mensaje_encoded = urllib.parse.quote(mensaje)

    try:
        print(f"[***] Enviando a {numero}...")

        url = f"https://web.whatsapp.com/send?phone={numero}&text={mensaje_encoded}"
        driver.get(url)

        #  Esperar carga inicial
        time.sleep(6)

       #  Detectar botón "continuar en chat"
        try:
            continuar = WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable((By.XPATH, '//a[contains(@href,"send")]'))
            )
            continuar.click()
            time.sleep(5)
        except:
            pass

        #  Esperar caja de texto REAL
        box = wait.until(
            EC.element_to_be_clickable((By.XPATH, '//div[@contenteditable="true"]'))
        )

        time.sleep(2)

        #  CLICK en la caja (importante)
        box.click()

        #  PRESIONAR ENTER (envía el mensaje)
        box.send_keys(Keys.ENTER)

        print(f"[✔] Enviado a {numero}")
        time.sleep(5)

    except Exception as e:
        print(f"[X] Error con {numero}: {e}")

# =========================
#  Cerrar
# =========================
driver.quit()
