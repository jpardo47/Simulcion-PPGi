# PLAN DE SIMULACIÓN TIPO COMSOL EN PYTHON (GUI completa)
## Para Claude Code — Documento 2 de 3
## Proyecto: PPG Simulation Framework con interfaz gráfica

---

## OBJETIVO GENERAL
Crear una simulación en Python que:
1. Modele un dedo con física óptica real (capas, arterias, hueso)
2. Simule la propagacion de luz y la señal PPG en multiples detectores
3. Reconstruya una imagen funcional 2D a partir de las señales
4. Tenga una GUI con botones, visualizaciones en tiempo real y zona de código MCU
5. El código MCU (ESP32/STM32) se puede editar y simular en la GUI

---

## ESTRUCTURA DE ARCHIVOS DEL PROYECTO

ppg_simulation/
├── main.py                    # Punto de entrada, lanza la GUI
├── gui/
│   ├── __init__.py
│   ├── app.py                 # Clase principal de la aplicacion tkinter
│   ├── panels/
│   │   ├── __init__.py
│   │   ├── control_panel.py   # Panel izquierdo: botones y parametros
│   │   ├── simulation_panel.py # Panel central: visualizacion 3D/2D del dedo
│   │   ├── signal_panel.py    # Panel derecho: señales PPG en tiempo real
│   │   ├── image_panel.py     # Panel inferior: imagen reconstruida 2D
│   │   └── mcu_panel.py       # Panel MCU: editor de codigo y output serial
├── physics/
│   ├── __init__.py
│   ├── tissue_model.py        # Geometria y propiedades opticas del dedo
│   ├── light_transport.py     # Ecuacion de difusion + Monte Carlo simplificado
│   ├── ppg_signal.py          # Generacion de señal PPG (AC/DC, pulsacion)
│   ├── detector_array.py      # Matriz de detectores 4x4, ADC conversion
│   └── reconstruction.py     # Reconstruccion de imagen (Tikhonov, SpO2)
├── mcu/
│   ├── __init__.py
│   ├── esp32_firmware_template.ino   # Template de firmware ESP32 (Arduino)
│   ├── stm32_firmware_template.c     # Template de firmware STM32 (HAL)
│   └── serial_bridge.py              # Bridge Python <-> MCU via serial (pyserial)
├── utils/
│   ├── __init__.py
│   ├── constants.py           # Constantes opticas, geometria, parametros
│   └── signal_processing.py   # Filtros, FFT, deteccion de picos
├── requirements.txt
└── README.md

---

## DEPENDENCIAS (requirements.txt)
numpy>=1.24
scipy>=1.11
matplotlib>=3.7
tkinter                  # stdlib Python, no instalar aparte
pyserial>=3.5            # Comunicacion con ESP32/STM32 real
ttkbootstrap>=1.10       # Tkinter temas modernos (optional, mejora UI)
numba>=0.57              # Aceleracion numerica (Monte Carlo)

---

## ARCHIVO: physics/constants.py
# Todas las constantes opticas del tejido (valores reales de literatura)

TISSUE_OPTICAL_PROPS = {
    # nombre: {mua_660, mus_660, g_660, n_660, mua_940, mus_940, g_940, n_940, thickness_mm}
    "epidermis": {
        "mua": [0.23, 0.06], "mus": [20.00, 16.00], "g": [0.80, 0.80],
        "n": [1.40, 1.40], "thickness": 0.14
    },
    "dermis": {
        "mua": [0.14, 0.08], "mus": [14.00, 9.70], "g": [0.80, 0.80],
        "n": [1.50, 1.50], "thickness": 2.40
    },
    "hypodermis": {
        "mua": [0.36, 0.08], "mus": [11.90, 8.90], "g": [0.80, 0.80],
        "n": [1.44, 1.44], "thickness": 5.00
    },
    "muscle": {
        "mua": [0.28, 0.16], "mus": [17.00, 7.60], "g": [0.90, 0.90],
        "n": [1.37, 1.37], "thickness": 2.50
    },
    "artery_oxygenated": {
        "mua": [1.70, 5.96], "mus": [732.0, 700.0], "g": [0.94, 0.96],
        "n": [1.40, 1.40], "diameter": 2.0   # mm, cambia con el pulso
    },
    "vein_deoxygenated": {
        "mua": [3.84, 5.50], "mus": [730.0, 695.0], "g": [0.94, 0.96],
        "n": [1.40, 1.40], "diameter": 1.5
    },
    "bone": {
        "mua": [0.08, 0.06], "mus": [22.00, 19.00], "g": [0.90, 0.90],
        "n": [1.37, 1.37], "diameter": 5.0
    }
}

# Geometria del dedo
FINGER = {
    "total_diameter_mm": 16.0,
    "length_mm": 30.0,
    "artery_offset_mm": 3.0,    # distancia lateral del eje central
    "artery_depth_mm": 5.5,     # profundidad desde superficie
    "vein_depth_mm": 3.5,
    "bone_diameter_mm": 5.0,
}

# Coeficientes de extincion molar [mM^-1 cm^-1]
EXTINCTION = {
    "HbO2_660nm": 0.319,
    "Hb_660nm":   3.226,
    "HbO2_940nm": 1.168,
    "Hb_940nm":   0.665,
}

# Matriz de detectores 4x4
DETECTOR_ARRAY = {
    "rows": 4, "cols": 4,
    "pitch_mm": 2.0,             # separacion entre detectores
    "active_area_mm2": 1.0,      # area activa de cada fotodiodo
    "responsivity_AW": 0.6,      # responsividad tipica Si a 800 nm [A/W]
    "R_TIA_ohm": 50000,          # resistencia transimpedancia [Ohm]
    "adc_bits": 12,
    "adc_vref": 3.3              # voltaje de referencia ESP32
}

# Parametros de pulsacion
PULSE = {
    "heart_rate_bpm": 75,
    "perfusion_index": 0.02,     # 2%
    "spo2_percent": 98,
    "r_dc_mm": 1.0,
    "delta_r_mm": 0.20,
}

---

## ARCHIVO: physics/tissue_model.py
# Clase que construye la geometria multicapa del dedo

class FingerTissueModel:
    """
    Construye un modelo cilindrico del dedo con las siguientes capas:
    epidermis, dermis, hipodermis, musculo, arterias (x2), venas (x2), hueso
    La geometria es un cilindro voxelizado de NxNxM voxeles.
    """

    def __init__(self, nx=50, ny=50, nz=60, wavelength_idx=0):
        """
        nx, ny = dimensiones transversales (representan diametro del dedo)
        nz = dimension longitudinal (longitud del dedo)
        wavelength_idx: 0 = 660 nm, 1 = 940 nm
        """
        pass  # CLAUDE CODE: implementar

    def build_geometry(self):
        """
        Retorna:
          mu_a_map  [nx, ny, nz]: coeficiente de absorcion por voxel
          mu_sp_map [nx, ny, nz]: coef. dispersion reducido por voxel
          n_map     [nx, ny, nz]: indice de refraccion por voxel
          tissue_labels [nx,ny,nz]: etiqueta de tejido (int, para visualizacion)

        Algoritmo:
        1. Crear cilindro de radio R_finger con centro en (nx/2, ny/2)
        2. Asignar epidermis como anillo externo (espesor proporcional a escala)
        3. Dermis como siguiente anillo
        4. Hipodermis siguiente
        5. Musculo como region intermedia
        6. Dos arterias: cilindros a posicion (artery_offset_mm, +-y_pos, z_center)
        7. Dos venas: cilindros mas superficiales
        8. Hueso: cilindro central
        9. Para arterias: variar radio con el tiempo usando modelo de pulso
        """
        pass  # CLAUDE CODE: implementar usando TISSUE_OPTICAL_PROPS y FINGER

    def update_artery_radius(self, t):
        """
        Actualiza el radio de las arterias en el tiempo t [s]
        usando la forma de onda sintetica del pulso PPG.
        Debe llamarse en cada paso de tiempo de la simulacion.
        """
        pass  # CLAUDE CODE: implementar

    def get_pulse_waveform(self, t_array):
        """
        Genera la forma de onda sintetica del pulso PPG normalizada.
        A(t) = exp(-alpha1*(t-t_sys)^2) + beta*exp(-alpha2*(t-t_not)^2)

        f_HR = heart_rate / 60
        T = 1/f_HR
        t_sys = 0.20 * T  (pico sistolico)
        t_not = 0.50 * T  (muesca dicrota)
        alpha1 = 50, alpha2 = 200, beta = 0.15

        Retorna: A_normalized en [0, 1]
        """
        pass  # CLAUDE CODE: implementar

---

## ARCHIVO: physics/light_transport.py
# Propagacion de luz usando la ecuacion de difusion (FDM o FEM simplificado)
# Equivalent to COMSOL Helmholtz/Diffusion physics

class LightTransportSolver:
    """
    Resuelve la ecuacion de difusion del transporte de luz en tejido:
      -D * nabla^2(Phi) + mu_a * Phi = S

    D = 1 / (3 * (mu_a + mu_sp))

    Implementacion: Diferencias Finitas en 2D (corte transversal del dedo)
    o en 3D simplificado.

    ALTERNATIVA COMSOL: este modulo define exactamente lo que va en
    el modulo "Heat Transfer" o "Helmholtz Equation" de COMSOL:
      - Coeficiente de difusion D(x,y,z) variable segun tejido
      - Termino de absorcion mu_a(x,y,z) variable
      - Fuente puntual o gaussiana en posicion del LED
    """

    def __init__(self, tissue_model: FingerTissueModel):
        pass  # CLAUDE CODE: implementar

    def build_diffusion_matrix(self):
        """
        Construye la matriz del sistema para FDM:
        (A_laplacian * D + diag(mu_a)) * Phi_vec = S_vec

        Usar scipy.sparse para eficiencia.
        Condiciones de borde tipo Robin (parcialmente reflectante en superficie).
        """
        pass  # CLAUDE CODE: implementar con scipy.sparse

    def solve(self, source_position, source_power_mW=1.0):
        """
        Resuelve el sistema para una fuente en 'source_position'.
        Retorna: Phi [nx, ny, nz] = fluencia [W/mm^2]
        """
        pass  # CLAUDE CODE: implementar con scipy.sparse.linalg.spsolve

    def compute_detector_signals(self, Phi_map, detector_positions):
        """
        Calcula la señal en cada detector integrando Phi sobre el area activa.
        Retorna: signals [n_detectors] = potencia optica [W]
        """
        pass  # CLAUDE CODE: implementar

    def compute_jacobian(self, source_position, detector_positions):
        """
        Calcula la matriz de sensibilidad J [M x N]:
        J_ij = Phi_source_i(r_j) * Phi_detector_i(r_j) / integral(Phi_s * Phi_d)

        M = n_sources * n_detectors * n_wavelengths
        N = n_voxels

        NOTA: Esta es la operacion mas costosa. Pre-calcular y cachear.
        """
        pass  # CLAUDE CODE: implementar

---

## ARCHIVO: physics/ppg_signal.py

class PPGSignalGenerator:
    """
    Genera señales PPG sinteticas con ruido realista.
    Para cada canal de detector y longitud de onda:
      s_k(t) = I_k_DC + I_k_AC(t) + noise_k(t)
    """

    def __init__(self, tissue_model, solver, detector_array):
        pass

    def generate_timeseries(self, duration_s=5.0, fs=250):
        """
        Simula duration_s segundos a frecuencia de muestreo fs [Hz].
        En cada paso:
          1. Actualizar geometria arterial con pulso
          2. Resolver ecuacion de difusion
          3. Calcular señal en cada detector
          4. Agregar ruido gaussiano (SNR = 40 dB)

        Retorna:
          signals [n_detectors, n_wavelengths, n_samples]: señal en ADC counts
          time    [n_samples]: eje temporal

        NOTA: Para velocidad, precalcular DC y modular con AC proporcional.
        """
        pass  # CLAUDE CODE: implementar

---

## ARCHIVO: physics/reconstruction.py

class ImageReconstructor:
    """
    Reconstruye imagen 2D funcional a partir de mediciones multicanal.
    Implementa:
      1. Reconstruccion de mapa de absorcion Deltamu_a (Tikhonov)
      2. Mapa de SpO2 por canal
      3. Mapa de Perfusion Index por canal
    """

    def __init__(self, jacobian, detector_array_config):
        pass

    def reconstruct_absorption_map(self, delta_y, lambda_reg=0.01):
        """
        Solucion: x = (J^T J + lambda L^T L)^-1 J^T delta_y

        delta_y = vector de mediciones (cambio en absorbancia pulsatil)
        lambda_reg = parametro de regularizacion
        L = identidad (Tikhonov orden 0) o Laplaciano discreto

        Retorna: mapa 2D de Deltamu_a reconstruido
        """
        pass  # CLAUDE CODE: implementar con np.linalg.solve o scipy

    def compute_spo2_map(self, ac_660, dc_660, ac_940, dc_940):
        """
        SpO2 por canal segun formula clasica de pulsioximetria:
        R_k = (DeltaA_k(660)/A_k_DC(660)) / (DeltaA_k(940)/A_k_DC(940))
        SpO2_k = formula con coef. de extincion de HbO2 y Hb

        Retorna: matriz 4x4 de SpO2 [%]
        """
        pass  # CLAUDE CODE: implementar con EXTINCTION constants

    def compute_perfusion_map(self, signals):
        """
        PI_k = I_k_AC_pp / I_k_DC
        Retorna: matriz 4x4 de Perfusion Index [%]
        """
        pass  # CLAUDE CODE: implementar

---

## ARCHIVO: mcu/esp32_firmware_template.ino
# Template Arduino para ESP32 — leer PPG desde fotodiodo

```cpp
// ============================================================
// ESP32 PPG FIRMWARE TEMPLATE
// Compatible con simulacion PPG Python
// ============================================================
// SEÑAL: fotodiodo -> opamp transimpedancia -> ADC GPIO34 (ADC1_CH6)
// LED control: GPIO25 (660nm) y GPIO26 (940nm) via PWM / switching

#include <Arduino.h>

#define PIN_LED_660     25    // LED rojo 660nm
#define PIN_LED_940     26    // LED NIR 940nm
#define PIN_PD          34    // Fotodiodo (ADC1 - no conflicto WiFi)
#define SAMPLE_RATE_HZ  250
#define WINDOW_SIZE     250   // 1 segundo de señal

// === ZONA DE CODIGO DE USUARIO ===
// Aqui el usuario puede agregar su procesamiento de señal
void user_signal_processing(int* raw_samples_660, int* raw_samples_940, int n) {
    // EJEMPLO: calcular AC y DC simples
    // long sum660 = 0, sum940 = 0;
    // for (int i = 0; i < n; i++) { sum660 += raw_samples_660[i]; }
    // int dc660 = sum660 / n;
    // ...
    // INSERTAR CODIGO DEL USUARIO AQUI
}
// === FIN ZONA DE CODIGO DE USUARIO ===

int buf660[WINDOW_SIZE], buf940[WINDOW_SIZE];
int buf_idx = 0;
unsigned long last_sample_us = 0;
unsigned long sample_period_us = 1000000 / SAMPLE_RATE_HZ;

void setup() {
    Serial.begin(115200);
    pinMode(PIN_LED_660, OUTPUT);
    pinMode(PIN_LED_940, OUTPUT);
    analogReadResolution(12);          // 12-bit: 0-4095
    analogSetAttenuation(ADC_11db);    // rango 0-3.3V
    Serial.println("PPG_SIM_READY");
}

void loop() {
    unsigned long now = micros();
    if (now - last_sample_us >= sample_period_us) {
        last_sample_us = now;

        // Medir canal 660 nm
        digitalWrite(PIN_LED_660, HIGH);
        delayMicroseconds(200);
        int adc660 = analogRead(PIN_PD);
        digitalWrite(PIN_LED_660, LOW);

        // Medir canal 940 nm
        digitalWrite(PIN_LED_940, HIGH);
        delayMicroseconds(200);
        int adc940 = analogRead(PIN_PD);
        digitalWrite(PIN_LED_940, LOW);

        buf660[buf_idx] = adc660;
        buf940[buf_idx] = adc940;
        buf_idx++;

        // Enviar muestra por serial (formato CSV para Python)
        Serial.print(adc660); Serial.print(","); Serial.println(adc940);

        if (buf_idx >= WINDOW_SIZE) {
            buf_idx = 0;
            user_signal_processing(buf660, buf940, WINDOW_SIZE);
        }
    }
}
```

---

## ARCHIVO: mcu/serial_bridge.py
# Puente Python <-> ESP32/STM32 via pyserial

import serial
import threading
import queue

class MCUSerialBridge:
    """
    Conecta la simulacion Python con un MCU real via puerto serial.
    Si no hay MCU conectado, usa los datos simulados.

    Protocolo: CSV por serial "adc660,adc940\n" a 115200 baud
    """

    def __init__(self, port=None, baud=115200):
        self.port = port     # ej: 'COM3' o '/dev/ttyUSB0'
        self.baud = baud
        self.data_queue = queue.Queue(maxsize=2000)
        self.connected = False
        self._thread = None

    def connect(self):
        """Intenta conectar con el MCU. Si falla, modo simulacion."""
        pass  # CLAUDE CODE: implementar con try/except pyserial

    def start_reading(self):
        """Inicia hilo de lectura serial en background."""
        pass  # CLAUDE CODE: implementar thread daemon

    def get_latest(self, n_samples):
        """Retorna los ultimos n_samples del buffer."""
        pass  # CLAUDE CODE: implementar

    def send_command(self, cmd: str):
        """Envia comando al MCU (ej: cambiar frecuencia LED, SPO2 target)."""
        pass  # CLAUDE CODE: implementar

---

## ARCHIVO: gui/app.py
# Aplicacion principal Tkinter

import tkinter as tk
from tkinter import ttk
import matplotlib
matplotlib.use("TkAgg")
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

class PPGSimulatorApp:
    """
    Ventana principal de la simulacion PPG.
    Layout:
    +------------------+---------------------------+------------------+
    |   CONTROL PANEL  |    SIMULATION VIEW        |  SIGNAL PANEL    |
    |  (izquierda)     |    (centro, 3D dedo)      |  (derecha, PPG)  |
    |  - Botones       |    - Capas coloreadas      |  - Canal 660nm   |
    |  - Sliders       |    - Arterias pulsando     |  - Canal 940nm   |
    |  - Parametros    |    - Detectores overlay    |  - AC/DC ratio   |
    +------------------+---------------------------+------------------+
    |           IMAGE RECONSTRUCTION PANEL                            |
    |           (abajo, mapa 2D SpO2 / perfusion / Deltamu_a)        |
    +------------------+---------------------------+------------------+
    |           MCU CODE PANEL                                        |
    |           (editor de codigo, output serial simulado)            |
    +------------------------------------------------------------------+
    """

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("PPG Simulation Framework — Fisica Real del Dedo")
        self.root.geometry("1400x900")
        self._setup_styles()
        self._build_layout()
        self._init_physics()
        self._start_simulation_loop()

    def _setup_styles(self):
        """Aplicar tema oscuro / colores cientificos"""
        pass  # CLAUDE CODE: implementar con ttk.Style

    def _build_layout(self):
        """Crear todos los paneles usando grid o pack"""
        pass  # CLAUDE CODE: crear frames principales y subpaneles

    def _init_physics(self):
        """Inicializar modelos fisicos"""
        pass  # CLAUDE CODE: instanciar FingerTissueModel, LightTransportSolver, etc.

    def _start_simulation_loop(self):
        """Loop de actualizacion con after() de tkinter"""
        pass  # CLAUDE CODE: llamar self.root.after(40, self._update) cada 40ms (25 fps)

    def _update(self):
        """Actualizar un paso de simulacion y refrescar GUI"""
        pass  # CLAUDE CODE: step physics, update plots, schedule next frame

---

## ARCHIVO: gui/panels/control_panel.py
# Panel de controles (izquierda)

CONTROLES REQUERIDOS (implementar como widgets):
  [SLIDER]  Heart Rate: 40–180 bpm (default 75)
  [SLIDER]  SpO2: 70–100% (default 98)
  [SLIDER]  Perfusion Index: 0.1–10% (default 2%)
  [SLIDER]  Wavelength 1: 600–700 nm (default 660)
  [SLIDER]  Wavelength 2: 850–1000 nm (default 940)
  [SLIDER]  Lambda regulacion: 0.0001–1.0 (log-scale)
  [SLIDER]  LED Power: 0.1–10 mW

  [BOTON]   ▶ Iniciar Simulacion
  [BOTON]   ⏸ Pausar
  [BOTON]   ⏹ Detener y Resetear
  [BOTON]   📷 Capturar Snapshot (guardar imagen)
  [BOTON]   💾 Exportar Señales CSV
  [BOTON]   🔌 Conectar MCU (abrir dialogo serial port)
  [BOTON]   ⚡ Cargar Firmware MCU
  [BOTON]   🔬 Ver Propiedades Tejido (popup tabla)
  [BOTON]   📐 Modo: Transmision / Reflexion (toggle)
  [BOTON]   🗺️ Ver Jacobiana (visualizar matriz sensibilidad)

  [CHECKBOX] Mostrar trayecto de fotones
  [CHECKBOX] Mostrar arterias en 3D
  [CHECKBOX] Ruido realista
  [DROPDOWN] Reconstruccion: Tikhonov / ADMM / TV
  [DROPDOWN] Mapa a mostrar: SpO2 / Perfusion / DeltaMu_a

---

## ARCHIVO: gui/panels/mcu_panel.py
# Editor de codigo para MCU + consola serial

class MCUPanel(tk.Frame):
    """
    Dos sub-paneles:
    1. EDITOR: Text widget con syntax highlighting (o simplemente monospace)
       - Carga el template esp32_firmware_template.ino
       - El usuario puede editar la funcion user_signal_processing()
       - Boton 'Aplicar codigo': parsea la funcion y la compila a Python equivalente
         para ejecutarla en la simulacion (transpiler simple ESP32 C -> Python)

    2. CONSOLA: Text widget de solo lectura
       - Muestra datos del serial si hay MCU conectado
       - Muestra datos simulados con formato identico si no hay MCU
       - Formato: "660_ADC, 940_ADC" por linea a 250 Hz

    NOTA para Claude Code:
    El 'transpiler' no necesita ser completo. Basta con que permita al usuario
    cambiar los calculos de DC, AC, PI y SpO2 en la funcion de procesamiento.
    Implementar como exec() de Python con la logica del usuario traducida manualmente.
    """

    CODE_ZONE_HEADER = """
# ============ ZONA DE CODIGO MCU (Python equivalente) ============
# Esta funcion se ejecuta en la simulacion como si fuera el MCU
# Inputs:  raw_660 [array], raw_940 [array], fs [Hz]
# Outputs: dict con claves 'dc_660', 'ac_660', 'dc_940', 'ac_940', 'spo2', 'pi'

def user_mcu_code(raw_660, raw_940, fs):
    # === TU CODIGO AQUI ===
    import numpy as np
    dc_660 = np.mean(raw_660)
    dc_940 = np.mean(raw_940)
    ac_660 = np.max(raw_660) - np.min(raw_660)
    ac_940 = np.max(raw_940) - np.min(raw_940)
    R = (ac_660/dc_660) / (ac_940/dc_940)
    spo2 = (0.665 - R*0.319) / ((0.665-1.168) + R*(0.319-3.226)) * 100  # formula aprox
    pi = ac_660 / dc_660 * 100
    return {'dc_660': dc_660, 'ac_660': ac_660,
            'dc_940': dc_940, 'ac_940': ac_940,
            'spo2': max(0, min(100, spo2)), 'pi': pi}
# ================================================================
"""

---

## ARCHIVO: gui/panels/simulation_panel.py
# Visualizacion 3D/2D del dedo

VISUALIZACIONES REQUERIDAS:
  1. CORTE TRANSVERSAL 2D (principal):
     - Imagen de mapa de tejido coloreado (epidermis=beige, dermis=rosa, etc.)
     - Arterias marcadas como circulos rojos pulsantes (animados)
     - Venas como circulos azules
     - Hueso como circulo gris central
     - Overlay de fluencia de luz (colormap hot/jet)
     - Marcadores de posicion de detectores (puntos blancos)
     - Actualizar en tiempo real (25 fps)

  2. PERFIL LONGITUDINAL (secundario, toggle):
     - Vista lateral del dedo con capas
     - Trayectorias de fotones (si checkbox activo)

  Implementacion: matplotlib en Tkinter (FigureCanvasTkAgg)
  Un imshow() para el mapa de fluencia, patches para geometria

---

## ARCHIVO: gui/panels/image_panel.py
# Panel de imagen reconstruida 2D

VISUALIZACIONES REQUERIDAS (3 subplots lado a lado):
  1. MAPA SpO2: imshow 4×4 con colormap RdYlGn (rojo<90%, verde>95%)
     - Colorbar con escala 70–100%
     - Etiquetas de canal con valor numerico

  2. MAPA PERFUSION: imshow 4×4 con colormap hot
     - Perfusion Index [%] por canal

  3. MAPA Deltamu_a RECONSTRUIDO: imshow con escala de absorcion
     - Resolucion interpolada (upsampling x4 con cubic) para visualizacion
     - Indica donde esta la mayor absorcion (arteria)

  Nota: estos mapas son la "imagen" reconstruida a partir de las señales
  transmitida (LED) y recibida (cada canal detector).

---

## NOTAS CRITICAS PARA CLAUDE CODE

1. La simulacion en Python NO necesita ser identica a COMSOL;
   debe usar la misma fisica (ecuacion de difusion) pero en forma discreta (FDM).

2. La GUI debe tener loop de animacion no bloqueante (usar after() de tkinter,
   NO time.sleep() en el hilo principal).

3. Para velocidad: pre-calcular la matriz de difusion estatica y solo actualizar
   el termino de absorcion de las arterias en cada frame.

4. El panel MCU ejecuta la funcion Python del usuario via exec() en un sandbox
   con solo numpy disponible.

5. Si pyserial no puede conectar, la simulacion sigue funcionando con datos sinteticos.

6. Usar matplotlib para TODAS las graficas embebidas en Tkinter.

7. Guardar estado de simulacion en dict global para que todos los paneles puedan
   leer/escribir parametros sin acoplamiento directo.
