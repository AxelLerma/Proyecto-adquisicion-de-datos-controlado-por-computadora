import pyvisa
import numpy as np
import matplotlib.pyplot as plt
import time
import os
import yagmail

# ==========================================================
# 1. DETECTAR SI HAY OSCILOSCOPIO
# ==========================================================
rm = pyvisa.ResourceManager()
resources = rm.list_resources()

osc = None
osc_connected = False

print("Recursos detectados:", resources)

# Intentamos identificar un osciloscopio válido (evitar ASRL)
for r in resources:
    if r.startswith("ASRL"): # descartar puertos seriales
        continue
    
    try:
        test = rm.open_resource(r)
        idn = test.query("*IDN?")
        
        # Marcas compatibles
        marcas = ["TEK", "RIGOL", "KEYSIGHT", "AGILENT", "SIGLENT"]
        if any(marca in idn.upper() for marca in marcas):
            osc = test
            osc.timeout = 10000
            osc_connected = True
            print("Osciloscopio detectado:", r)
            break
        else:
            test.close()
    except:
        pass

if not osc_connected:
    print("⚠️ No se detectó un osciloscopio real. Se usará señal simulada.")

# ==========================================================
# 2. CAPTURAR 10 FORMAS DE ONDA (o simuladas)
# ==========================================================
formas_onda = []
print("Iniciando captura de 10 formas de onda...")

for i in range(10):
    try:
        time.sleep(1)
        if osc_connected:
            # Obtención de datos reales del osciloscopio
            traza = osc.query("CURVE?")
            datos = np.array(traza.strip().split(','), dtype=float)
        else:
            # Señal senoidal simulada con un poco de ruido (NumPy)
            t = np.linspace(0, 1, 1200)
            datos = np.sin(2 * np.pi * 60 * t) + 0.05 * np.random.randn(len(t))
        
        formas_onda.append(datos)
        print(f"Captura {i+1}/10 lista.")
        time.sleep(1)
        
    except Exception as e:
        print(f"Error en la captura {i+1}: {e}")
        break

if osc_connected:
    osc.close()

# ==========================================================
# 3. GENERACIÓN DE GRÁFICO (Matplotlib)
# ==========================================================
img_file = "grafica_2d.png"
if os.path.exists(img_file):
    os.remove(img_file)

plt.figure(figsize=(10, 5))
plt.plot(formas_onda[0], label="Captura 1") # Graficamos la primera captura como ejemplo
plt.title("Forma de onda (2D)")
plt.xlabel("Muestras")
plt.ylabel("Voltaje (V)")
plt.legend()
plt.grid(True)
plt.savefig(img_file)
print(f"Imagen 2D guardada como: {img_file}")

# ==========================================================
# 4. GUARDAR ARCHIVOS (CSV)
# ==========================================================
csv_file = "formas_onda.csv"
if os.path.exists(csv_file):
    os.remove(csv_file)

# Crear matriz y guardar en CSV mediante NumPy
matriz = np.array(formas_onda)
np.savetxt(csv_file, matriz, delimiter=",")
print("Datos guardados en:", csv_file)

# ==========================================================
# 5. ENVIAR ARCHIVOS POR CORREO (Yagmail)
# ==========================================================
print("Enviando archivos por correo...")
try:
    # Nota: Debes usar una "Contraseña de aplicación" de Google en lugar de tu clave normal
    yag = yagmail.SMTP("osciloscopioinfind@gmail.com", "SECRET") 
    
    yag.send(
        to="dj.alatorrechagolla@ugto.mx",
        subject="Proyecto Final - archivos del osciloscopio",
        contents="Adjunto encontrarás los archivos generados por el sistema de adquisición.",
        attachments=[csv_file, img_file]
    )
    print("Correo enviado con éxito.")
except Exception as e:
    print(f"Error al enviar el correo: {e}")