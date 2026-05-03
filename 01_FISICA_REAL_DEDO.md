# PLAN MAESTRO DE FÍSICA REAL DEL DEDO PARA SIMULACIÓN PPG
## Para Claude Code — Documento 1 de 3
## Autor: Investigación exhaustiva sobre PPG y simulación tipo COMSOL

---

## 1. ANATOMÍA Y CAPAS DEL DEDO (superficial → profundo)

El modelo del dedo se construye como un cilindro de diámetro ~16 mm y longitud ~30 mm,
con capas concéntricas (de afuera hacia adentro):

### Capa 1: Epidermis
- Espesor: 0.14 mm
- Contiene: queratinocitos, melanocitos (melanina: absorción dominante en visible)
- mu_a (660 nm) = 0.23 mm^-1 | mu_s (660 nm) = 20.00 mm^-1 | g = 0.80 | n = 1.40
- mu_a (940 nm) = 0.06 mm^-1 | mu_s (940 nm) = 16.00 mm^-1 | g = 0.80 | n = 1.40
- Fuente: Chatterjee & Kyriacou 2019, Sensors 19(4):789; PMC12989444 Tabla 1

### Capa 2: Dermis
- Espesor: 2.40 mm
- Contiene: colágeno, plexo capilar superficial y profundo (oxy/deoxyhemoglobina)
- mu_a (660 nm) = 0.14 mm^-1 | mu_s (660 nm) = 14.00 mm^-1 | g = 0.80 | n = 1.50
- mu_a (940 nm) = 0.08 mm^-1 | mu_s (940 nm) =  9.70 mm^-1 | g = 0.80 | n = 1.50
- Fuente: PMC12989444 Tabla 1

### Capa 3: Hipodermis (tejido subcutáneo)
- Espesor: 5.00 mm
- Contiene: adipocitos, vasos linfáticos, nervios periféricos
- mu_a (660 nm) = 0.36 mm^-1 | mu_s (660 nm) = 11.90 mm^-1 | g = 0.80 | n = 1.44
- mu_a (940 nm) = 0.08 mm^-1 | mu_s (940 nm) =  8.90 mm^-1 | g = 0.80 | n = 1.44
- Fuente: PMC12989444 Tabla 1

### Capa 4: Músculo / Tejido conjuntivo tendinoso
- Espesor: ~2.50 mm (variable según posición en dedo)
- Contiene: fibras musculares, mioglobina, capilares musculares
- mu_a (660 nm) = 0.28 mm^-1 | mu_s (660 nm) = 17.00 mm^-1 | g = 0.90 | n = 1.37
- mu_a (940 nm) = 0.16 mm^-1 | mu_s (940 nm) =  7.60 mm^-1 | g = 0.90 | n = 1.37
- Fuente: Jacques 1998 (omlc.org/news/jan98/skinoptics.html)

### Capa 5: Arterias digitales (x2, posicion lateral simetrica)
- Diametro diastolico: 2.0 mm | Diametro sistolico: 2.4 mm (pulsacion ~10% radio)
- Posicion: laterales al eje central, profundidad ~5–6 mm desde superficie
- Contenido: sangre oxigenada (SpO2 ~ 97-99%)
  mu_a (660 nm) = 1.70 mm^-1 | mu_s (660 nm) = 732.0 mm^-1 | g = 0.94 | n = 1.40
  mu_a (940 nm) = 5.96 mm^-1 | mu_s (940 nm) = 700.0 mm^-1 | g = 0.96 | n = 1.40
- PULSACION: r(t) = r_dc + delta_r * A(t)
  r_dc = 1.0 mm, delta_r = 0.20 mm, A(t) = forma de onda PPG normalizada
- Fuente: PMC12989444 Tabla 1; Chatterjee & Kyriacou 2019

### Capa 6: Venas digitales (x2-4, dorsal y palmar)
- Diametro: ~1.0–1.5 mm | No pulsatiles (flujo venoso lento y constante)
- Posicion: mas superficiales que arterias (~3–4 mm de profundidad)
- Contenido: sangre desoxigenada (SpO2 ~ 70-75%)
  mu_a (660 nm) = 3.84 mm^-1 | mu_s (660 nm) = 730.0 mm^-1 | g = 0.94 | n = 1.40
  mu_a (940 nm) = 5.50 mm^-1 | mu_s (940 nm) = 695.0 mm^-1 | g = 0.96 | n = 1.40
- Fuente: Estimado de coeficientes de extincion Hb/HbO2 clasicos

### Capa 7: Hueso (falange)
- Geometria: cilindro central, diametro ~4.0–5.0 mm
- Posicion: eje central del dedo
- mu_a (660 nm) = 0.08 mm^-1 | mu_s (660 nm) = 22.0 mm^-1 | g = 0.90 | n = 1.37
- mu_a (940 nm) = 0.06 mm^-1 | mu_s (940 nm) = 19.0 mm^-1 | g = 0.90 | n = 1.37
- Fuente: Chatterjee & Kyriacou 2019 (propiedades de hueso craneal adaptadas)

---

## 2. FISICA DE PROPAGACION DE LUZ EN TEJIDO

### 2.1 Ecuacion de Transporte Radiativo (ecuacion gobernante exacta)
  (1/c) dL/dt + s_hat · grad(L) + (mu_a + mu_s) L 
      = mu_s * integral[ p(s_hat · s_hat') * L(s_hat') dOmega' ] + S

  L     = radiancia [W cm^-2 sr^-1]
  c     = c0 / n = velocidad de la luz en el medio
  mu_a  = coeficiente de absorcion [mm^-1]
  mu_s  = coeficiente de dispersion [mm^-1]
  p(.)  = funcion de fase (Henyey-Greenstein)
  S     = termino fuente

### 2.2 Aproximacion de difusion (valida cuando mu_s >> mu_a — cumplido en NIR)
  - Divida D = 1 / (3 * (mu_a + mu_s'))
    donde mu_s' = mu_s * (1 - g)  [coef. dispersion reducido]
  - Ecuacion de difusion (estado estacionario):
    -D * nabla^2(Phi) + mu_a * Phi = S_isotropica
  - En COMSOL: usar modulo "Helmholtz equation"
    con k^2 = -mu_a/D, coef. difusion = D
  - Fuente: COMSOL Paper 2019 (comsol.com/paper/...63091)

### 2.3 Funcion de fase Henyey-Greenstein
  p(cos_theta) = (1 - g^2) / (4*pi * (1 + g^2 - 2*g*cos_theta)^(3/2))
  g = 0 → isotropico | g ≈ 0.9 → muy frontal

### 2.4 Ley de Beer-Lambert MODIFICADA para tejido dispersivo
  A_medida = epsilon_HbO2 * C_HbO2 * L_eff + epsilon_Hb * C_Hb * L_eff + A_background
  L_eff = DPF * d_geometrico    (DPF = Differential Pathlength Factor ≈ 4–6 en tejido)
  A = -log10(I_det / I_ref)
  Fuente: PMC8553265; PMC4242038

### 2.5 Componentes AC y DC de la senal PPG
  I(t) = I_DC + I_AC(t)
  I_DC  = I0 * exp(-mu_a_tissue * d_eff)        [tejido estatico]
  I_AC(t) = I_DC * DeltaV_blood(t) * (mu_a_blood - mu_a_tissue)  [pulso]

  Perfusion Index:  PI = I_AC_pp / I_DC  (tipico 0.5–5%)
  Razon AC/DC:      R(lambda) = (AC_lambda/DC_lambda)_660 / (AC_lambda/DC_lambda)_940
  Fuente: Senbiosys photon counting guide

### 2.6 Modelo de fotodetector (conversion optica -> electrica)
  Fotocorriente:     I_ph = R_lambda * P_det      [A]
  Voltaje de salida: V_out = I_ph * R_TIA         [V]
  Digitalizacion:    ADC_val = (V_out / 3.3) * 4095  (12-bit, ESP32)

  R_lambda = responsividad espectral ≈ 0.4–0.8 A/W (Si, 660-940 nm)
  R_TIA    = resistencia de transimpedancia ≈ 10–100 kOhm
  Fuente: ESP32 ADC Espressif docs; ESP32IO.com tutorials

### 2.7 Profundidad de penetracion por longitud de onda
  delta = 1 / mu_eff    donde mu_eff = sqrt(3 * mu_a * (mu_a + mu_s'))

  Verde 530 nm:   delta ≈ 0.2–0.5 mm  → solo capilar superficial
  Rojo  660 nm:   delta ≈ 0.5–2.0 mm  → dermis y plexo superficial
  NIR   940 nm:   delta ≈ 2.0–5.0 mm  → hipodermis y arteria digital
  Fuente: Analog Devices Penetration Depth Guide

---

## 3. MODELO DE PULSACION ARTERIAL (temporal)

  r_art(t) = r_dc + delta_r * A(t)
  r_dc = 1.0 mm,  delta_r = 0.20 mm

  Forma de onda sintetica (inspirada en PPGen / HAI paper arXiv 2510.02073):
  A(t) = exp(-alpha1*(t-t_sys)^2) + beta * exp(-alpha2*(t-t_not)^2)

  f_HR = 75 bpm = 1.25 Hz
  T_ciclo = 0.8 s
  t_sys  = 0.20 * T_ciclo   = 0.16 s  (pico sistolico)
  t_not  = 0.50 * T_ciclo   = 0.40 s  (muesca dicrota)
  alpha1 = 50.0,  alpha2 = 200.0,  beta = 0.15

  Volumen sanguineo:
  V_blood(t) = V_dc * (1 + PI * A_normalized(t))
  PI ≈ 0.02  (2% de perfusion index tipico)

---

## 4. CONFIGURACION DEL ARREGLO SENSOR (MATRIZ PPG)

### 4.1 Configuracion recomendada (simulacion y prototipo)
  Modo: TRANSMISION (LED dorso → detectors palma) — mas sencillo para dedo
  Alternativa: REFLEXION (LED y detectores en mismo lado — mejor para brazo)

### 4.2 Arreglo de detectores 4x4 (16 canales)
  Posicion: superficie palmar del dedo
  Grid:     4 filas x 4 columnas
  Separacion entre detectores: 2.0 mm
  Area activa por detector:    1.0 mm^2
  Longitudes de onda: lambda1 = 660 nm, lambda2 = 940 nm (dos LEDs)

  Coordenadas detector(i,j):  x = i*2.0 mm,  y = j*2.0 mm   (i,j en {0,1,2,3})
  Indice lineal:               k = i*4 + j  (0 ... 15)

### 4.3 Senal por canal
  s_k(t) = I_k_DC + I_k_AC(t) + noise_k(t)
  I_k_AC(t) ∝ A(t) * (mu_a_blood - mu_a_background) * sensitivity_k
  SNR tipico: 30–50 dB en PPG de calidad

---

## 5. ECUACIONES PARA RECONSTRUCCION DE IMAGEN

### 5.1 Transmitancia y absorbancia por canal
  T_k = I_k_det / I_k_ref       (transmitancia normalizada)
  A_k = -log10(T_k)             (absorbancia)

  Variacion pulsatil:
  DeltaA_k(t) = -log(I_k(t) / I_k_DC) ≈ Deltaμa_art * L_eff_k * A_normalized(t)

### 5.2 Problema directo (forward model linealizado)
  y = J * x + epsilon

  y ∈ R^M  = vector de mediciones (M = 16 canales × 2 lambdas = 32)
  x ∈ R^N  = vector de propiedades opticas a recuperar (N = voxeles)
  J ∈ R^(MxN) = matriz de sensibilidad (Jacobiana)
  J_ij ≈ Phi_source_i(r_j) * Phi_detector_i(r_j) / norma

### 5.3 Problema inverso (Tikhonov regularizado)
  Minimizar:  ||J*x - y||^2 + lambda * ||L*x||^2
  Solucion:   x_recon = (J^T J + lambda L^T L)^-1 J^T y

  lambda = parametro de regularizacion (tipico 0.001–0.1, elegir por L-curve)
  L = operador de regularizacion:
      L = I           → Tikhonov orden 0 (suavidad global)
      L = Laplaciano  → Tikhonov orden 2 (suavidad espacial)
  Fuente: PMC4310238; lib.tkk.fi tesis DOT; mathematics.pitt.edu

### 5.4 Imagen de SpO2 por canal (mapa espacial)
  R_k = (DeltaA_k(660) / A_k_DC(660)) / (DeltaA_k(940) / A_k_DC(940))

  SpO2_k = (epsilon_Hb(940) - R_k * epsilon_Hb(660)) /
           ((epsilon_Hb(940) - epsilon_HbO2(940)) + R_k*(epsilon_HbO2(660) - epsilon_Hb(660)))

  Valores de epsilon [mM^-1 cm^-1]:
    epsilon_HbO2(660) = 0.319   epsilon_Hb(660) = 3.226
    epsilon_HbO2(940) = 1.168   epsilon_Hb(940) = 0.665

  Resultado: imagen de 4x4 pixels con SpO2 por canal → mapa de oxigenacion

### 5.5 Mapa de amplitud pulsatil (perfusion index map)
  PI_k = I_k_AC_pp / I_k_DC    para cada canal k
  Reorganizar PI_k en grid 4×4 → mapa 2D de perfusion relativa

---

## 6. FUENTES Y REFERENCIAS COMPLETAS

1. Chatterjee S., Kyriacou P.A. (2019). Monte Carlo Analysis of Optical Interactions in
   Reflectance and Transmittance Finger PPG. Sensors 19(4):789.
   https://pmc.ncbi.nlm.nih.gov/articles/PMC6412556/

2. PMC12989444 Tabla 1. Propiedades opticas tejido: epidermis, dermis, hipodermis, arterias.
   https://pmc.ncbi.nlm.nih.gov/articles/PMC12989444/table/t001/

3. Jacques S.L. (1998). Skin Optics. Oregon Medical Laser Center.
   https://omlc.org/news/jan98/skinoptics.html

4. Tuchin V.V. et al. (2021). Beer-Lambert law for optical tissue diagnostics.
   J. Biomed. Opt. 26(10):100901. https://pmc.ncbi.nlm.nih.gov/articles/PMC8553265/

5. Prahl S.A. (2014). Modified Beer-Lambert law for blood flow.
   https://pmc.ncbi.nlm.nih.gov/articles/PMC4242038/

6. COMSOL Multiphysics. Light-tissue Interaction Modeling for Multi-layered Soft Tissues.
   https://www.comsol.com/paper/light-tissue-interaction-modeling-using-comsol-multiphysics-for-multi-layered-soft-tissues-63091

7. Analog Devices. Penetration Depth Guide for Biosensor Applications.
   https://www.analog.com/en/resources/technical-articles/penetration-depth-guide-for-biosensor-applications.html

8. Kamshilin A.A. et al. (2011). PPG imaging of high spatial resolution.
   Opt. Express 19(7). https://pmc.ncbi.nlm.nih.gov/articles/PMC3072138/

9. PMC4310238. DOT Image Reconstruction (Tikhonov / Radiative Transfer).
   https://pmc.ncbi.nlm.nih.gov/articles/PMC4310238/

10. Espressif Systems. ESP32 ADC API Reference.
    https://docs.espressif.com/projects/esp-idf/en/v4.4-rc1/esp32/api-reference/peripherals/adc.html

11. Arridge S.R., Schweiger M. et al. DOT forward/inverse modelling.
    lib.tkk.fi/Diss/2011/isbn9789526043210/isbn9789526043210.pdf

12. ArXiv 2510.02073. PPGen: Inferring Optical Tissue Properties from PPG.
    https://arxiv.org/html/2510.02073v1

13. Zemax OpticStudio. How to model human skin and PPG sensors.
    https://optics.ansys.com/hc/en-us/articles/42661763516563

14. Sensors 84. AC/DC Ratio and Light-blocking Structure.
    https://sensors.myu-group.co.jp/sm_pdf/SM1738.pdf

15. Senbiosys. Every Photon Counts — AC/DC PPG.
    https://www.senbiosys.com/wp-content/uploads/2021/03/Every-photon-counts.pdf
