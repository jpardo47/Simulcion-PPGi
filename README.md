# PPG Simulation Framework
## Simulación tipo COMSOL con GUI — Para Claude Code

---

## DESCRIPCION GENERAL
Este proyecto contiene tres documentos de planificacion exhaustiva y los archivos
base de codigo para construir una simulacion de PPG (fotopletismografia) con:
- Fisica real del dedo (capas tisulares, arterias, hueso, pulsacion)
- Propagacion de luz (ecuacion de difusion / aproximacion Helmholtz)
- Arreglo de detectores 4x4 (matriz PPG)
- Reconstruccion de imagen funcional (SpO2, perfusion, Deltamu_a)
- GUI completa con botones, sliders, visualizacion en tiempo real
- Panel de codigo MCU (ESP32 / STM32) editable y simulable

---

## ARCHIVOS DEL PROYECTO

| Archivo | Descripcion |
|---------|-------------|
| 01_FISICA_REAL_DEDO.md | Plan de fisica: capas, propiedades opticas, ecuaciones, tabla de coeficientes |
| 02_PLAN_SIMULACION_CODIGO.md | Arquitectura completa del software: modulos, clases, GUI, MCU bridge |
| 03_ECUACIONES_RECONSTRUCCION.md | Matematica completa: RTE, Beer-Lambert, Tikhonov, SpO2, Jacobiana |

---

## INSTRUCCIONES PARA CLAUDE CODE

### Paso 1: Leer los tres documentos en orden
1. 01_FISICA_REAL_DEDO.md       → entender la fisica y los parametros numericos
2. 02_PLAN_SIMULACION_CODIGO.md → entender la arquitectura del software
3. 03_ECUACIONES_RECONSTRUCCION.md → tener las ecuaciones exactas para implementar

### Paso 2: Crear la estructura de archivos
Crear exactamente la estructura descrita en el Documento 2, Seccion ESTRUCTURA DE ARCHIVOS.

### Paso 3: Implementar en este orden
1. physics/constants.py           (sin dependencias)
2. physics/tissue_model.py        (depende de constants)
3. physics/light_transport.py     (depende de tissue_model)
4. physics/ppg_signal.py          (depende de light_transport)
5. physics/reconstruction.py      (depende de constants)
6. utils/signal_processing.py     (depende de numpy/scipy)
7. mcu/serial_bridge.py           (depende de pyserial)
8. gui/panels/control_panel.py    (depende de tkinter)
9. gui/panels/simulation_panel.py (depende de matplotlib + tissue_model)
10. gui/panels/signal_panel.py    (depende de matplotlib + ppg_signal)
11. gui/panels/image_panel.py     (depende de matplotlib + reconstruction)
12. gui/panels/mcu_panel.py       (depende de serial_bridge)
13. gui/app.py                    (integra todos los paneles)
14. main.py                       (punto de entrada)

### Paso 4: Verificar los calculos criticos
- La matriz de tejido debe tener exactamente las propiedades de la Tabla
  en 01_FISICA_REAL_DEDO.md Sección 3.
- La solucion Tikhonov debe usar exactamente la formula de 03_ECUACIONES...md Sec 5.3
- El calculo de SpO2 debe usar los epsilon de la Sec 5.4 exactamente
- El modelo de pulsacion debe usar los parametros de la Sec 3 del Doc 01

### Paso 5: Prueba minima
python main.py
- Debe abrir la GUI sin errores
- Los botones Iniciar/Pausar/Detener deben funcionar
- Las graficas deben actualizarse en tiempo real (25 fps)
- El panel MCU debe mostrar datos simulados con formato correcto

---

## DEPENDENCIAS
pip install numpy scipy matplotlib pyserial ttkbootstrap numba

---

## NOTAS IMPORTANTES
- Usar tkinter (stdlib Python) para la GUI principal
- Usar matplotlib embebido en Tkinter para todas las graficas
- El loop de animacion debe usar tkinter.after(), NO time.sleep()
- La simulacion fisica puede correr en modo rapido (precalcular DC)
- Si no hay MCU serial, usar modo simulado automaticamente

---

## FUENTES PRINCIPALES (completas en cada documento)
1. Chatterjee & Kyriacou 2019 — propiedades opticas validadas del dedo
2. COMSOL 2019 — fisica Helmholtz para tejido multicapa
3. PMC4310238 — reconstruccion DOT con Tikhonov
4. PMC8553265 — Beer-Lambert modificado para tejido
5. PMC3072138 — PPGI imaging de alta resolucion
6. Espressif ESP32 — ADC 12-bit, firmware
