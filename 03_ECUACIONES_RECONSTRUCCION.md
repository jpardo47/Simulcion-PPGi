# ECUACIONES MATEMÁTICAS COMPLETAS PARA RECONSTRUCCIÓN DE IMAGEN PPG
## Para Claude Code — Documento 3 de 3
## Referencia física y matemática exhaustiva

---

## SECCIÓN 1: PROPAGACIÓN DE LUZ EN TEJIDO BIOLÓGICO

### 1.1 Ecuación de Transporte Radiativo (RTE — exacta)
Ecuación gobernante completa del transporte de fotones:

  (1/c) * ∂L(r,ŝ,t)/∂t  +  ŝ·∇L(r,ŝ,t)  +  (μa + μs)·L(r,ŝ,t)
    =  μs · ∫_{4π} p(ŝ·ŝ') · L(r,ŝ',t) dΩ'  +  S(r,ŝ,t)

  Variables:
    r       = posicion [mm]
    ŝ       = direccion de propagacion (vector unitario)
    L       = radiancia [W mm^-2 sr^-1]
    c       = c_0 / n = velocidad de la luz en el medio [mm/s]
    μa      = coeficiente de absorcion [mm^-1]
    μs      = coeficiente de dispersion [mm^-1]
    p(ŝ·ŝ') = funcion de fase de dispersion
    S       = termino fuente [W mm^-3 sr^-1]

### 1.2 Aproximación de Difusión (P1 approximation)
Valida cuando μs >> μa (cumplido en NIR biológico, tipico μs/μa > 100):

  -(1/(3(μa + μs'))) · ∇²Φ(r)  +  μa · Φ(r)  =  Q(r)

  Donde:
    Φ(r) = ∫ L(r,ŝ) dΩ   = fluencia [W/mm^2]
    D    = 1 / (3(μa + μs'))  = coeficiente de difusion [mm]
    μs'  = μs · (1 - g)       = coeficiente de dispersion reducido [mm^-1]
    Q(r) = ∫ S(r,ŝ) dΩ       = fuente isotropica

  Reescrita como ecuacion de Helmholtz (conveniente para COMSOL):
    -D·∇²Φ + μa·Φ = Q
    equivalente a: ∇²Φ - k²·Φ = -Q/D   con k² = μa/D

  Condicion de borde de Robin (superficie tejido-aire):
    Φ + 2·A·D·(∂Φ/∂n̂) = 0
    A = (1 + R_eff) / (1 - R_eff)
    R_eff ≈ 0.0636·n + 0.668 + 0.710/n - 1.440/n^2   (n = indice refraccion)

  Fuente: COMSOL paper 2019 (comsol.com/paper/...63091)
          Chatterjee & Kyriacou 2019 (PMC6412556)

### 1.3 Función de Fase Henyey-Greenstein
  p(cos θ) = (1 - g²) / [4π · (1 + g² - 2g·cos θ)^(3/2)]

  Momentos:
    <cos θ> = g                         (anisotropia)
    <cos² θ> = (1 + 2g²) / 3

  Rango típico tejido: g = 0.80 – 0.96 (piel, sangre)

---

## SECCIÓN 2: COEFICIENTES ÓPTICOS Y CROMÓFOROS

### 2.1 Absorción de hemoglobina
  μa_blood = ε_HbO2 · C_HbO2 · ln(10) + ε_Hb · C_Hb · ln(10)  [mm^-1]

  Coeficientes de extinción molar a longitudes de onda clave:
    ε_HbO2 (660 nm) = 0.319 × 10^-4 m^2/mol   = 0.319 mM^-1 cm^-1
    ε_Hb   (660 nm) = 3.226 × 10^-4 m^2/mol   = 3.226 mM^-1 cm^-1
    ε_HbO2 (940 nm) = 1.168 mM^-1 cm^-1
    ε_Hb   (940 nm) = 0.665 mM^-1 cm^-1

  Concentracion total de hemoglobina:  C_total = C_HbO2 + C_Hb ≈ 2.3 mM (sangre)
  SpO2 = C_HbO2 / C_total × 100%

### 2.2 Absorción de melanina (epidermis)
  μa_mel(λ) = C_mel × (1.70 × 10^12) × λ^(-3.48)   [cm^-1]
  C_mel = fraccion de volumen de melanosomas (0.01–0.43)

### 2.3 Dispersión reducida (tejido genérico)
  μs'(λ) = a · (λ/λ_ref)^(-b)   [mm^-1]
  a, b dependen del tejido (a ≈ 1–4 mm^-1, b ≈ 0.5–2.0)

---

## SECCIÓN 3: LEY DE BEER-LAMBERT Y VARIANTES

### 3.1 Beer-Lambert clásica (medio homogeneo no dispersivo)
  T = I_det / I_ref = exp(-μa · d)
  A = -ln(I_det/I_ref) = μa · d

  T = transmitancia (adimensional, 0 < T ≤ 1)
  A = absorbancia (adimensional)
  d = trayecto geometrico [mm]

### 3.2 Beer-Lambert modificada para tejido (Delpy 1988)
  A_medida = ε·C·L·DPF + G

  L_eff = DPF × d   (trayecto optico efectivo)
  DPF = Differential Pathlength Factor ≈ 4–6 (tejido NIR)
  G   = factor de geometria (perdidas por dispersion en superficie)

  Fuente: PMC8553265; PMC4242038

### 3.3 Absorbancia pulsátil (componente AC)
  En cada latido, μa_blood(t) varía porque V_blood(t) varía:
  ΔA_k(t) = -log(I_k(t)/I_k_DC)
            ≈ Δμa_art(λ) · L_eff_k · A_normalized(t)

  Δμa_art(λ) = (μa_blood - μa_background) · ΔV_frac
  ΔV_frac = fraccion de cambio de volumen arterial = PI / DPF

---

## SECCIÓN 4: SEÑAL PPG — MODELO COMPLETO

### 4.1 Señal de intensidad en detector k
  I_k(t) = I_k_DC · exp(-Δμa_art · L_eff_k · A(t))
          ≈ I_k_DC · (1 - Δμa_art · L_eff_k · A(t))   (para PI pequeño)

  I_k_DC = I_0 · exp(-Σ_j μa_j · d_j)  (suma sobre todas las capas)

### 4.2 Componentes AC y DC en el detector
  DC_k(λ) = mean{I_k(t), t sobre ciclos completos}
  AC_k(λ) = I_k_max - I_k_min  (amplitud pico a pico)

  PI_k = AC_k / DC_k × 100%   [Perfusion Index en %]

### 4.3 Conversión a voltaje ADC
  P_k  = DC_k + AC_k(t)        [potencia optica, W]
  I_ph = R_λ · P_k              [fotocorriente, A]
  V_out = I_ph · R_TIA          [voltaje de salida, V]
  ADC_val = round(V_out / 3.3 × 4095)   [ESP32, 12 bits]

  R_λ (660 nm) ≈ 0.40 A/W  |  R_λ (940 nm) ≈ 0.65 A/W  (fotodiodo Si típico)
  R_TIA ≈ 50 kΩ (transimpedancia)

---

## SECCIÓN 5: RECONSTRUCCIÓN DE IMAGEN

### 5.1 Problema directo (forward problem)
  y = F(x) + ε
  y ∈ R^M  = mediciones (M = n_channels × n_wavelengths)
  x ∈ R^N  = mapa de propiedades opticas (N = n_voxels)
  F        = operador forward (transporte de luz)
  ε        = ruido de medicion

### 5.2 Linearización (aproximación de Born / Rytov)
Para pequeñas perturbaciones δx alrededor de un fondo x_0:
  δy ≈ J · δx

  J ∈ R^(M×N) = Jacobiana (matriz de sensibilidad)
  J_mk = ∂F_m/∂x_k  evaluada en x_0

  Forma analítica aproximada (Born):
  J_mk ≈ -[Φ_s^m(r_k) · Φ_d^m(r_k)] / [S_m · Φ_d^m(r_s)]

  Donde:
    Φ_s^m = fluencia desde fuente m
    Φ_d^m = fluencia desde detector m (propagacion inversa)
    r_k   = posicion del voxel k
    S_m   = potencia de la fuente m

### 5.3 Inversión regularizada (Tikhonov — más usada en DOT)
  Función de costo:
    J_cost(δx) = ||J·δx - δy||² + λ · ||L·δx||²

  Solución analytítica:
    δx_recon = (J^T J + λ L^T L)^{-1} J^T δy

  Algoritmo de implementación (Python):
    1. Calcular JTJ = J.T @ J                          [N×N]
    2. Calcular JTy = J.T @ delta_y                    [N]
    3. Elegir L: np.eye(N) o scipy.ndimage.laplace discreta
    4. LTL = L.T @ L                                   [N×N]
    5. Sistema a resolver: (JTJ + lam * LTL) @ x = JTy
    6. Usar: x_sol = np.linalg.solve(JTJ + lam*LTL, JTy)
       o:    scipy.sparse.linalg.cg() para N grande

  Elección de λ (parámetro de regularización):
    Metodo L-curve: calcular ||δx||² vs ||J·δx - δy||² para varios λ
    λ optimo = esquina de la L-curve
    Rango tipico: λ ∈ [10^-4, 10^0]

  Fuente: PMC4310238 (DOT Tikhonov); lib.tkk.fi tesis DOT

### 5.4 Reconstrucción de SpO2 por canal
  Paso 1: Calcular razón R_k para cada canal k:
    R_k = [ΔA_k(660)/A_k_DC(660)] / [ΔA_k(940)/A_k_DC(940)]

    donde:
    ΔA_k(λ) = -log(I_k_AC_pp(λ) / I_k_DC(λ))  = absorbancia pulsatil
    A_k_DC(λ)= -log(I_k_DC(λ) / I_ref(λ))      = absorbancia base

  Paso 2: SpO2_k a partir de R_k:
    SpO2_k = [ε_Hb(940) - R_k · ε_Hb(660)] /
             [(ε_Hb(940) - ε_HbO2(940)) + R_k · (ε_HbO2(660) - ε_Hb(660))]
    SpO2_k × 100 = [%]

    Numericamente con los epsilon dados en Sec 2.1:
    SpO2_k = (0.665 - R_k × 0.319) /
             ((0.665 - 1.168) + R_k × (0.319 - 3.226))
           = (0.665 - 0.319·R_k) / (-0.503 - 2.907·R_k)

  Paso 3: Armar imagen 4×4:
    SpO2_image[i,j] = SpO2_k  donde k = 4*i + j

  Fuente: Labfront PPG Biophysics; Senbiosys AC/DC guide

### 5.5 Mapa de Perfusión (Perfusion Index map)
  PI_k = peak_to_peak(I_k_AC) / mean(I_k_DC) × 100  [%]

  Para imagen:
  PI_image[i,j] = PI_k   reshape 4×4

  PI_k varía tipicamente 0.1–5% en condiciones normales.
  Alto PI → mas cercano a una arteria → region de mayor perfusion.

### 5.6 Profundidad efectiva de muestreo por canal
  La profundidad que "ve" el par fuente-detector k:
  z_eff_k ≈ 0.5 × sqrt(d_sd_k² + (3 × D)²)

  d_sd_k = separacion geometrica fuente-detector k
  D      = coeficiente de difusion promedio

  Canales cercanos → superficial | Canales alejados → mas profundo
  Esto permite tomografia aproximada sin solucion de DOT completa.

---

## SECCIÓN 6: PROCESAMIENTO DE SEÑAL (para MCU y Python)

### 6.1 Filtrado pasabanda para componente cardiaca
  Rango cardiaco tipico: 0.5–4.0 Hz (30–240 bpm)
  Filtro Butterworth orden 4, pasabanda [0.5, 4.0] Hz

  En Python:  scipy.signal.butter(4, [0.5, 4.0], btype='band', fs=250)
  En ESP32:   implementar con IIR de 2 polos (biquad) de bajo orden

### 6.2 Extracción de componentes AC y DC
  DC_k = filtrado paso bajo, fc < 0.1 Hz, o media deslizante (ventana 1-2 s)
  AC_k = DC_k restado o filtrado paso alto, fc = 0.5 Hz

### 6.3 Detección de picos sistólicos
  Buscar maximos locales en AC_k(t) con distancia minima 0.4 s (150 bpm max)
  Algoritmo: scipy.signal.find_peaks(ac, distance=0.4*fs, height=threshold)

### 6.4 Cálculo instantáneo de SpO2
  Para cada ventana de 4 latidos:
  1. Extraer amplitud pico-pico AC para λ1 y λ2
  2. Promediar DC sobre la ventana
  3. Calcular R = (AC_660/DC_660) / (AC_940/DC_940)
  4. SpO2 = formula sección 5.4

### 6.5 Reconstrucción de imagen (llamada periodica cada N latidos)
  1. Acumular delta_y = vector de DeltaA_k para todos los canales
  2. Llamar reconstruct_absorption_map(delta_y, lambda_reg)
  3. Calcular SpO2_image y PI_image
  4. Mostrar en GUI panel de imagen

---

## SECCIÓN 7: FORMATO DE INTERCAMBIO MCU ↔ PYTHON

### 7.1 Protocolo serial (115200 baud, 8N1)
  Cada muestra (a 250 Hz):
  "ADC_660,ADC_940\n"   → dos enteros 0–4095 separados por coma

  Comandos de Python a MCU:
  "SET_HR:75\n"     → cambiar frecuencia de simulacion interna
  "SET_LED:660\n"   → activar solo canal 660 nm
  "GET_PARAMS\n"    → solicitar parametros de configuracion

  MCU responde:
  "PARAMS:HR=75,SPO2=98,PI=2.0\n"

### 7.2 Modo simulado (sin MCU fisico)
  Si no hay serial disponible, ppg_signal.py genera los mismos datos
  con el mismo formato para que el resto de la GUI funcione identico.

---

## SECCIÓN 8: TABLA DE PARÁMETROS RÁPIDOS (para pruebas iniciales)

| Parámetro           | Valor inicial | Rango simulado | Unidad    |
|---------------------|---------------|----------------|-----------|
| Heart rate          | 75            | 40–180         | bpm       |
| SpO2                | 98            | 70–100         | %         |
| Perfusion index     | 2.0           | 0.1–10         | %         |
| LED power           | 1.0           | 0.1–10         | mW        |
| Wavelength 1        | 660           | 600–700        | nm        |
| Wavelength 2        | 940           | 850–1000       | nm        |
| Sample rate         | 250           | 50–1000        | Hz        |
| R_TIA               | 50000         | 1k–1M          | Ohm       |
| ADC bits            | 12            | 10–16          | bits      |
| Lambda regulariz.   | 0.01          | 1e-4 – 1.0     | --        |
| DPF                 | 5.0           | 4–6            | --        |
| Artery diameter DC  | 2.0           | 1.0–3.0        | mm        |
| Delta r pulso       | 0.20          | 0.05–0.4       | mm        |
| SNR señal           | 40            | 20–60          | dB        |

---

## SECCIÓN 9: RESPUESTA A ¿PODEMOS RECONSTRUIR LA IMAGEN?

### 9.1 ¿Qué tipo de imagen se puede reconstruir?
  CON un arreglo 4×4 de detectores + 2 longitudes de onda:
  - SÍ se puede: mapa 2D de perfusion (PI por canal) → 4×4 pixels
  - SÍ se puede: mapa 2D de SpO2 → 4×4 pixels  
  - SÍ se puede: mapa aproximado de Δμa (absorcion pulsatil) via Tikhonov
  - NO se puede: reconstruccion 3D detallada del vaso (subdeterminado)
  - NO se puede: imagen anatomica exacta (como TAC o MRI)

  La imagen obtenida es FUNCIONAL, no anatómica.
  Muestra DONDE hay mayor actividad pulsatil o absorcion.

### 9.2 Resolución espacial estimada
  Con separacion entre detectores de 2 mm y tejido NIR:
  Resolucion lateral ≈ 2–4 mm  (un pixel = 2 mm × 2 mm)
  Resolucion en profundidad ≈ 2–5 mm (depende de λ y d_sd)

### 9.3 Condición para que la reconstrucción funcione
  M >= N   no necesariamente (sistema subdeterminado)
  Pero con regularizacion y fisica como restriccion:
    M = 32 mediciones (16 canales × 2 λ)
    N ≈ 100–500 voxeles efectivos de imagen
  → La regularizacion hace el sistema tratable

---

## FUENTES REFERENCIADAS EN ESTE DOCUMENTO

1. Chatterjee & Kyriacou 2019. Monte Carlo PPG. Sensors 19(4):789.
   https://pmc.ncbi.nlm.nih.gov/articles/PMC6412556/
2. PMC8553265. Beer-Lambert law tissue diagnostics.
   https://pmc.ncbi.nlm.nih.gov/articles/PMC8553265/
3. PMC4242038. Modified Beer-Lambert blood flow.
   https://pmc.ncbi.nlm.nih.gov/articles/PMC4242038/
4. PMC4310238. DOT Image Reconstruction Tikhonov/RTE.
   https://pmc.ncbi.nlm.nih.gov/articles/PMC4310238/
5. COMSOL 2019. Light-tissue Helmholtz modeling.
   https://www.comsol.com/paper/light-tissue-interaction-modeling-using-comsol-multiphysics-for-multi-layered-soft-tissues-63091
6. PMC12989444 Tabla 1. Optical properties finger tissue.
   https://pmc.ncbi.nlm.nih.gov/articles/PMC12989444/table/t001/
7. lib.tkk.fi DOT Thesis. Tikhonov regularization for DOT.
   http://lib.tkk.fi/Diss/2011/isbn9789526043210/isbn9789526043210.pdf
8. PMC3072138. PPGI high resolution, lock-in pixel method.
   https://pmc.ncbi.nlm.nih.gov/articles/PMC3072138/
9. Labfront. PPG Theory and Biophysics.
   https://www.labfront.com/course-video/ppg-theory-and-biophysics
10. Espressif ESP32 ADC API.
    https://docs.espressif.com/projects/esp-idf/en/v4.4-rc1/esp32/api-reference/peripherals/adc.html
11. Analog Devices. Penetration Depth Biosensor Guide.
    https://www.analog.com/en/resources/technical-articles/penetration-depth-guide-for-biosensor-applications.html
12. ArXiv 2510.02073. PPGen Optical Tissue Properties Inference.
    https://arxiv.org/html/2510.02073v1
13. Senbiosys. Every photon counts (AC/DC PPG).
    https://www.senbiosys.com/wp-content/uploads/2021/03/Every-photon-counts.pdf
14. omlc.org. Skin Optics, Jacques 1998.
    https://omlc.org/news/jan98/skinoptics.html
