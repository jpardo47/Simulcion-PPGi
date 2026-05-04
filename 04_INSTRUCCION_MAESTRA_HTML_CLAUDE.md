# INSTRUCCIÓN MAESTRA PARA CLAUDE — SIMULACIÓN HTML 3D ULTRA-REALISTA DE DEDO CON PPG/PPGI
## Proyecto: Simulcion-PPGi
## Objetivo: generar un archivo HTML autocontenido, científicamente coherente y visualmente realista

---

## 1. PROPÓSITO DEL DOCUMENTO

Este documento es una instrucción maestra para que Claude genere un archivo HTML único, autocontenido, de alta fidelidad visual y física, orientado a simular un dedo humano en 3D con señal PPG/PPGI.

El resultado debe servir como una simulación interactiva muy realista, útil para visualizar anatomía interna, propagación óptica, matriz de detectores, respuesta temporal PPG, reconstrucción funcional e instrumentación física del sistema.

El HTML final no debe ser una demo superficial. Debe modelar con suficiente detalle la morfofisiología del dedo, la interacción luz-tejido, la contribución de cada capa a la señal, la electrónica de adquisición y una representación geométrica que permita refinar después la simulación hacia un nivel cercano a una herramienta didáctica o preingenieril.

Debe tomar como referencia la estructura conceptual ya existente en el repositorio, incluyendo el archivo `ppg-realista.html` y los tres documentos base de física, simulación y reconstrucción.

---

## 2. ALCANCE DEL HTML QUE DEBE GENERAR CLAUDE

Claude debe generar un HTML completo que contenga en un solo archivo:

- HTML semántico.
- CSS completo.
- JavaScript completo.
- Visualización 3D o pseudo-3D del dedo.
- Corte transversal interno animado.
- Matriz PPG 4×4 de detectores.
- LEDs emisores en 660 nm y 940 nm.
- Señales temporales AC/DC.
- Panel de reconstrucción funcional.
- Parámetros fisiológicos editables.
- Parámetros ópticos editables.
- Representación de la física del fotodiodo, TIA y ADC.
- Exportación o snapshot si es posible.

No debe depender de backend. Debe correr localmente en navegador moderno. Puede usar Canvas 2D, SVG o WebGL. Si usa librerías externas, deben ser mínimas y robustas. Lo ideal es usar JavaScript nativo con Canvas para máximo control visual.

---

## 3. GEOMETRÍA MACROSCÓPICA DEL DEDO

Claude debe representar el dedo como un volumen principal aproximadamente cilíndrico-elíptico, no como un cilindro perfecto. El repositorio usa como referencia un diámetro total cercano a 16 mm y una longitud cercana a 30 mm; eso debe mantenerse como escala base de la simulación.

La sección transversal no debe verse completamente circular: debe ser ligeramente ovoide, con aplanamiento palmar y leve curvatura dorsal. La yema debe ser más voluminosa distalmente, mientras la falange central debe mantener una silueta algo más compacta. Esto es importante porque cambia la distancia efectiva LED-detector y la distribución de trayectorias ópticas.

En vista lateral, el dedo debe mostrar:

- Superficie dorsal más convexa.
- Superficie palmar algo más plana.
- Uña en la región dorsal distal.
- Pulpejo con tejido blando más abundante en la región volar distal.
- Hueso centrado pero algo desplazado geométricamente respecto al máximo espesor de tejido blando.

La geometría interna debe poder visualizarse en dos modos:

1. Vista externa 3D/pseudo-3D.
2. Corte anatómico transversal dinámico en el centro del dedo.

---

## 4. CAPAS ANATÓMICAS Y MORFOFISIOLÓGICAS

Claude debe representar las capas desde superficial a profundo con distinción visual y física. Debe incluir como mínimo las siguientes regiones, con sus espesores y propiedades relativas basadas en los documentos del repositorio.

### 4.1 Epidermis

Espesor base: ~0.14 mm.

Debe verse como una capa delgada continua superficial. En la simulación visual no basta una sola línea; debe mostrarse como una envolvente de pocos píxeles con cierta translucidez, especialmente en la parte lateral y palmar.

Su importancia física es alta en visible por la melanina. Claude debe modelar que la epidermis afecta:

- absorción en 660 nm,
- pérdida de intensidad superficial,
- diferencia por fototipo,
- heterogeneidad del acoplamiento superficial.

Parámetros guía del repositorio:

- 660 nm: mu_a ≈ 0.23 mm^-1, mu_s ≈ 20 mm^-1, g ≈ 0.80, n ≈ 1.40.
- 940 nm: mu_a ≈ 0.06 mm^-1, mu_s ≈ 16 mm^-1, g ≈ 0.80, n ≈ 1.40.

Efecto sobre la onda PPG:

- incrementa el componente DC más que el AC,
- atenúa más la luz visible que la NIR,
- hace que el canal rojo sea más sensible a fototipo,
- reduce relación señal/ruido si el LED tiene poca potencia o si el contacto óptico es pobre.

Visualmente, la epidermis debe verse como una película externa ligeramente más brillante y fina, no como un bloque grueso.

### 4.2 Dermis

Espesor base: ~2.40 mm.

Debe modelarse como la principal región de colágeno, capilares superficiales y plexos microvasculares. Visualmente debe ser una capa rosada-beige con textura fina, no homogénea, incluyendo pequeñas modulaciones pseudoaleatorias de densidad.

Parámetros guía:

- 660 nm: mu_a ≈ 0.14 mm^-1, mu_s ≈ 14 mm^-1, g ≈ 0.80, n ≈ 1.50.
- 940 nm: mu_a ≈ 0.08 mm^-1, mu_s ≈ 9.70 mm^-1, g ≈ 0.80, n ≈ 1.50.

Efecto sobre PPG:

- contribuye al DC por volumen fijo,
- añade dispersión múltiple relevante,
- aporta modulación superficial si se simula PPGI o reflectancia,
- distribuye lateralmente la luz antes de alcanzar vasos más profundos.

La dermis debe verse con textura fibrosa muy tenue y pequeñas sombras vasculares superficiales.

### 4.3 Hipodermis

Espesor base: ~5.0 mm.

Debe representarse como tejido adiposo-subcutáneo con aspecto más amarillento o crema, menor densidad estructural aparente y compartimentos blandos.

Parámetros guía:

- 660 nm: mu_a ≈ 0.36 mm^-1, mu_s ≈ 11.9 mm^-1, g ≈ 0.80, n ≈ 1.44.
- 940 nm: mu_a ≈ 0.08 mm^-1, mu_s ≈ 8.9 mm^-1, g ≈ 0.80, n ≈ 1.44.

Efecto sobre PPG:

- aumenta trayectorias difusas largas,
- hace que el NIR penetre más profundamente,
- modifica el ancho espacial del campo de sensibilidad,
- si su espesor aumenta, puede disminuir la nitidez espacial de la reconstrucción.

Claude debe visualizar esta región con apariencia blanda y menos vascular que la dermis.

### 4.4 Tejido conjuntivo / muscular / tendinoso

Espesor guía: ~2.5 mm variables por posición.

Debe mostrarse como región más compacta y rojiza-parda, con vetas o bandas. En el dedo real no domina como un músculo grueso, pero sí existe tejido conectivo, poleas, tendones y microvasculatura asociada.

Parámetros guía:

- 660 nm: mu_a ≈ 0.28 mm^-1, mu_s ≈ 17 mm^-1, g ≈ 0.90, n ≈ 1.37.
- 940 nm: mu_a ≈ 0.16 mm^-1, mu_s ≈ 7.6 mm^-1, g ≈ 0.90, n ≈ 1.37.

Efecto sobre PPG:

- agrega fondo absorbente no pulsátil,
- altera la distribución de la fluencia,
- modula la sensibilidad de canales más profundos,
- introduce anisotropía direccional mayor por estructura fibrilar.

### 4.5 Arterias digitales

El repositorio establece dos arterias digitales laterales aproximadamente simétricas, con profundidad cercana a 5–6 mm desde la superficie y diámetro diastólico cercano a 2.0 mm, sistólico cercano a 2.4 mm.

Claude debe representarlas como dos vasos tubulares laterales al eje óseo, no centrados, y con pulsatilidad visible. Deben expandirse y contraerse suavemente según una forma de onda realista.

Parámetros guía de sangre arterial:

- 660 nm: mu_a ≈ 1.70 mm^-1, mu_s ≈ 732 mm^-1, g ≈ 0.94, n ≈ 1.40.
- 940 nm: mu_a ≈ 5.96 mm^-1, mu_s ≈ 700 mm^-1, g ≈ 0.96, n ≈ 1.40.

Efecto sobre la onda PPG:

- son la fuente principal del componente AC,
- el cambio de radio arterial produce modulación de volumen sanguíneo,
- cambian la absorbancia efectiva y la longitud de trayecto óptico local,
- son el principal origen del contraste pulsátil espacial.

La animación debe incluir:

- aumento de radio durante sístole,
- descenso posterior,
- insinuación de muesca dicrótica,
- posible pequeño retardo espacial entre lado izquierdo y derecho si se desea mayor realismo.

### 4.6 Venas digitales

El repositorio propone venas de ~1.0–1.5 mm a ~3–4 mm de profundidad, más superficiales que arterias y esencialmente no pulsátiles.

Claude debe colocarlas en posición dorsal/palmar o laterodorsal, con color azul oscuro o púrpura translúcido.

Parámetros guía:

- 660 nm: mu_a ≈ 3.84 mm^-1, mu_s ≈ 730 mm^-1, g ≈ 0.94, n ≈ 1.40.
- 940 nm: mu_a ≈ 5.50 mm^-1, mu_s ≈ 695 mm^-1, g ≈ 0.96, n ≈ 1.40.

Efecto sobre PPG:

- añaden absorción de fondo,
- incrementan el componente DC,
- pueden introducir deriva o componente venoso lento,
- reducen contraste si son muy dominantes en el trayecto óptico.

### 4.7 Hueso

Debe representarse como falange central de ~4–5 mm de diámetro, centrada en el eje o ligeramente desplazada según la vista anatómica.

Parámetros guía:

- 660 nm: mu_a ≈ 0.08 mm^-1, mu_s ≈ 22 mm^-1, g ≈ 0.90, n ≈ 1.37.
- 940 nm: mu_a ≈ 0.06 mm^-1, mu_s ≈ 19 mm^-1, g ≈ 0.90, n ≈ 1.37.

Efecto sobre PPG:

- bloquea trayectorias profundas directas,
- obliga a la luz a redistribuirse alrededor del eje óseo,
- genera zonas de menor sensibilidad detrás del hueso,
- limita la capacidad de reconstrucción anatómica profunda.

Visualmente debe verse como una región gris marfil, compacta, mate, con una posible diferenciación simple entre cortical y médula si se quiere más detalle.

---

## 5. FORMA DE ONDA PPG TEMPORAL

Claude debe usar como base una forma de onda fisiológica inspirada en el modelo del repositorio, no una simple senoide.

Debe incluir como mínimo:

- ascenso sistólico rápido,
- pico sistólico principal,
- descenso temprano,
- muesca dicrótica,
- onda diastólica secundaria tenue.

El repositorio sugiere una forma basada en suma de gaussianas:

- frecuencia cardiaca de referencia: 75 bpm,
- periodo ≈ 0.8 s,
- pico sistólico cerca de 0.20 T,
- muesca dícrota cerca de 0.50 T.

Claude debe modelar la onda con parámetros modificables: HR, PI, amplitud sistólica, amplitud dicrótica, rigidez arterial, amortiguamiento y ruido.

La señal resultante por canal debe seguir la relación general:

- señal = componente DC + componente AC pulsátil + ruido + deriva lenta.

Debe representarse al menos para:

- un canal promedio,
- un canal 660 nm,
- un canal 940 nm,
- y opcionalmente varios canales de la matriz 4×4.

---

## 6. CÓMO AFECTA CADA PARÁMETRO MORFOFISIOLÓGICO A LA PPG

Claude debe incluir un panel o tabla explicativa viva dentro de la simulación o como documentación embebida. Debe explicar, de forma operativa, cómo cambia la onda PPG cuando se modifica cada parámetro.

### Parámetros que deben poder modificar la simulación

- frecuencia cardiaca,
- perfusion index,
- SpO2,
- espesor de epidermis,
- fototipo / melanina,
- espesor de dermis,
- espesor de hipodermis,
- profundidad arterial,
- diámetro arterial basal,
- amplitud de pulsación,
- potencia LED,
- separación LED-detector,
- longitud de onda,
- ruido del detector,
- ganancia TIA,
- resolución ADC.

### Efectos que Claude debe programar explícitamente

1. Si aumenta melanina:
- baja más la intensidad en rojo que en NIR,
- aumenta absorción superficial,
- cae el margen dinámico del canal visible,
- empeora SNR si la potencia LED no sube.

2. Si aumenta espesor dérmico:
- sube dispersión,
- aumenta trayecto óptico efectivo,
- se suaviza espacialmente la sensibilidad,
- puede bajar amplitud pulsátil relativa en detectores alejados.

3. Si aumenta hipodermis:
- más difusión profunda,
- más ensanchamiento del patrón,
- peor localización espacial de la arteria.

4. Si la arteria está más profunda:
- disminuye AC en transmisión/reflexión según geometría,
- se necesita más potencia o mejor sensibilidad,
- el 940 nm gana relevancia relativa.

5. Si el diámetro arterial basal aumenta:
- cambia DC y AC,
- la arteria ocupa más volumen óptico,
- la zona de absorción pulsátil se ve más ancha.

6. Si aumenta amplitud de pulsación:
- sube AC,
- sube perfusion index,
- el mapa funcional muestra arterias más evidentes.

7. Si sube SpO2:
- cambia la relación entre absorción a 660 y 940 nm,
- el cociente R cambia,
- la estimación funcional por canal debe modificarse.

8. Si aumenta separación LED-detector:
- aumenta profundidad de muestreo,
- cae intensidad detectada,
- mejora sensibilidad a regiones profundas hasta cierto límite,
- empeora SNR.

9. Si baja ganancia del TIA:
- baja amplitud eléctrica,
- empeora cuantización útil del ADC.

10. Si baja resolución ADC:
- aumenta escalonado visible,
- empeora medición de AC pequeña.

---

## 7. FÍSICA ÓPTICA QUE CLAUDE DEBE IMPLEMENTAR O APROXIMAR

Claude no tiene que hacer una solución FEM real tipo COMSOL, pero sí debe aproximar la física usando una representación coherente con la ecuación de difusión y la Beer-Lambert modificada.

Debe respetar estos conceptos:

- la luz no viaja en línea recta pura dentro del tejido,
- existe absorción + dispersión,
- la fluencia se redistribuye espacialmente,
- el NIR penetra más profundo que el rojo y mucho más que el verde,
- la señal medida depende del trayecto efectivo,
- el componente pulsátil es una perturbación pequeña sobre un fondo grande.

Claude debe aproximar:

- una fuente LED como emisor gaussiano o cono difuso,
- un campo de fluencia que se atenúa radialmente dentro del tejido,
- perturbaciones mayores donde hay arterias y venas,
- detector como integración sobre un área activa,
- salida eléctrica como fotocorriente -> TIA -> ADC.

Puede usar una malla 2D del corte transversal para cálculo rápido y luego renderizarla en 3D/pseudo-3D.

---

## 8. MATRIZ PPG Y ARREGLO DE DETECTORES

Claude debe representar con mucha precisión la matriz física de detectores propuesta en el repositorio: 4×4, separación de 2.0 mm, área activa de 1.0 mm² por detector.

### Requisitos visuales

La matriz debe verse como un bloque físico real sobre la superficie del dedo o en un encapsulado de contacto. Cada detector debe verse como:

- una ventana sensible cuadrada o casi cuadrada,
- borde metálico o encapsulado oscuro,
- área activa central,
- serigrafía o pads si se quiere mayor realismo,
- ligera reflexión especular para parecer componente real.

### Requisitos geométricos

- 4 filas × 4 columnas.
- pitch ≈ 2.0 mm.
- índice lineal k = i*4 + j.
- área activa ≈ 1.0 mm².

### Requisitos funcionales

Cada detector debe mostrar:

- intensidad instantánea recibida,
- DC local,
- AC local,
- PI local,
- opcionalmente SpO2 local.

Claude debe hacer que la lectura cambie según la cercanía geométrica a la arteria y la distribución de fluencia. Los detectores más alineados con zonas vasculares deben mostrar mayor modulación pulsátil.

---

## 9. LEDS, FUENTES Y GEOMETRÍA ÓPTICA

Debe haber dos fuentes como mínimo:

- LED rojo 660 nm.
- LED NIR 940 nm.

Claude debe representarlos físicamente como emisores reales con:

- encapsulado,
- lente o cúpula,
- base soldada o módulo,
- halo lumínico coherente con longitud de onda,
- cono de emisión aproximado,
- potencia configurable.

La geometría recomendada en el documento es transmisión para dedo, es decir LED en un lado y detectores al otro, aunque también puede ofrecer un modo reflexión como alternancia.

La simulación debe permitir al menos:

- modo transmisión,
- modo reflexión,
- variar distancia fuente-detector,
- variar potencia óptica,
- alternar 660/940 por multiplexación temporal.

---

## 10. DETECTOR, FOTODIODO, TIA Y ADC

Claude debe representar la parte física electrónica, no solo la óptica.

### 10.1 Fotodiodo

Debe modelarse como detector de silicio con responsividad espectral aproximada entre 0.4 y 0.8 A/W en el rango 660–940 nm. El repositorio usa una responsividad típica ≈ 0.6 A/W como referencia.

Debe visualizarse como:

- encapsulado oscuro o negro,
- ventana sensible,
- área activa,
- orientación hacia el tejido o hacia la fuente según geometría.

### 10.2 Amplificador transimpedancia

Debe incluirse visualmente o al menos en el panel esquemático. El repositorio sugiere R_TIA ≈ 50 kΩ como valor típico, con rango práctico 10–100 kΩ o más según diseño.

Claude debe explicar y simular:

- fotocorriente I_ph = R_lambda * P_det,
- voltaje V_out = I_ph * R_TIA,
- saturación si V_out excede el rango,
- efecto de subir o bajar R_TIA sobre sensibilidad y ruido.

### 10.3 ADC

El repositorio usa como referencia ADC de 12 bits y 3.3 V, consistente con ESP32.

Claude debe mostrar:

- cuantización,
- valor ADC 0–4095,
- escalado visible de la señal,
- posible ruido de cuantización.

Si puede, incluir una vista tipo cadena:

LED -> tejido -> fotodiodo -> TIA -> filtro -> ADC -> buffer digital -> reconstrucción.

---

## 11. RECONSTRUCCIÓN FUNCIONAL DE IMAGEN

Claude debe incluir una reconstrucción funcional, no anatómica exacta. El repositorio deja claro que con 16 detectores y 2 longitudes de onda se puede reconstruir mapa funcional tipo perfusión/SpO2/DeltaMu_a, no una anatomía 3D precisa tipo TAC.

Debe incluir al menos tres paneles:

1. mapa 4×4 de intensidad o transmitancia,
2. mapa 4×4 de perfusión (PI),
3. mapa 4×4 de SpO2 o absorbancia diferencial.

Opcionalmente puede interpolar para visualización más suave, pero debe dejar claro que la resolución real viene de 4×4 canales.

Claude puede usar una aproximación tipo Tikhonov visual o una simplificación consistente de sensibilidad espacial. El objetivo visual es que el usuario vea cómo una región arterial pulsátil genera contraste funcional localizado.

---

## 12. DETALLES VISUALES “PIXEL A PIXEL” QUE DEBE CUIDAR

Claude debe construir la simulación con mucho cuidado visual. No basta con círculos planos. Debe parecer instrumento y tejido reales.

### Para el dedo

- borde externo suave con sombreado subsuperficial,
- gradiente dorsal-palmar,
- tono de piel configurable,
- microtextura tenue,
- brillo superficial bajo,
- uña semitransparente en dorsal distal,
- curvatura anatómica realista.

### Para el corte interno

- capas claramente visibles,
- arterias rojas semitranslúcidas con pulsación,
- venas azul púrpura menos pulsátiles,
- hueso opaco,
- dispersión mostrada como halo o mapa de fluencia,
- trayectorias ópticas sugeridas con líneas o campo difuso.

### Para la matriz y hardware

- pads, encapsulados, sombras, reflejos,
- LEDs con halo cromático creíble,
- detectores con respuesta individual,
- módulo físico anclado al dedo con geometría consistente.

### Para gráficas

- curvas limpias,
- AC y DC distinguibles,
- canal 660 y 940 diferenciados por color,
- ruido realista pequeño,
- marcadores de sístole y muesca dicrótica si es posible.

---

## 13. ARQUITECTURA DE SOFTWARE DEL HTML

Claude debe estructurar el código del HTML de forma modular, aunque esté en un solo archivo.

Se recomienda separar lógicamente en JavaScript:

- `state` global,
- `anatomyModel`,
- `opticalModel`,
- `detectorModel`,
- `electronicsModel`,
- `signalModel`,
- `reconstructionModel`,
- `render3D`,
- `renderCrossSection`,
- `renderCharts`,
- `renderDetectorGrid`,
- `uiControls`,
- `animationLoop`.

El bucle debe ser no bloqueante, con `requestAnimationFrame`.

---

## 14. CONTROLES DE INTERFAZ QUE CLAUDE DEBE INCLUIR

Debe incluir sliders, toggles o selectores para:

- HR,
- SpO2,
- PI,
- LED power,
- lambda 1,
- lambda 2,
- espesor epidermis,
- espesor dermis,
- espesor hipodermis,
- profundidad arterial,
- diámetro arterial basal,
- delta de pulsación,
- R_TIA,
- ADC bits,
- ruido,
- modo transmisión/reflexión,
- mostrar/ocultar fluencia,
- mostrar/ocultar trayectorias,
- mostrar/ocultar corte interno,
- pausar/reanudar simulación.

---

## 15. CÓMO DEBE INTERPRETAR CLAUDE LOS DOCUMENTOS DEL REPOSITORIO

Claude debe usar como base obligatoria los siguientes archivos ya existentes:

- `01_FISICA_REAL_DEDO.md` para anatomía, propiedades ópticas y geometría del dedo.
- `02_PLAN_SIMULACION_CODIGO.md` para estructura de simulación, arreglo de detectores, parámetros de hardware y organización funcional.
- `03_ECUACIONES_RECONSTRUCCION.md` para el marco matemático de señal, absorbancia, PPG, reconstrucción y cadena detector-electrónica.
- `ppg-realista.html` como antecedente visual a mejorar de forma significativa.

No debe ignorar los valores numéricos del repositorio. Debe conservar coherencia con:

- dedo ~16 mm diámetro,
- longitud ~30 mm,
- arterias laterales,
- hueso central,
- arreglo 4×4,
- 660/940 nm,
- TIA y ADC de referencia.

---

## 16. ENTREGABLE EXACTO QUE DEBE PRODUCIR CLAUDE

Claude debe producir un único archivo HTML final, listo para guardar y ejecutar, idealmente nombrado algo como:

- `ppg-ultra-realista-3d.html`

Ese archivo debe incluir:

- simulación visual detallada del dedo,
- corte anatómico,
- LEDs,
- matriz 4×4,
- señales temporales,
- panel electrónico,
- reconstrucción funcional,
- controles interactivos,
- documentación embebida mínima en comentarios.

El código debe ser legible, pero sobre todo funcional y visualmente sólido.

---

## 17. INSTRUCCIÓN FINAL DIRECTA PARA CLAUDE

Claude: genera el HTML completo, autocontenido, con calidad alta, basándote estrictamente en este documento y en los documentos del repositorio. No hagas una demo simple. Quiero una simulación visual y física muy detallada del dedo, internamente coherente con la anatomía, con la óptica, con la matriz de detectores y con la electrónica de adquisición.

La geometría debe verse realista, la pulsación debe sentirse fisiológica, la matriz debe comportarse como un arreglo verdadero de 16 canales, y la reconstrucción funcional debe mostrar cómo la señal deriva de la interacción entre luz, tejido, sangre y detector.

Prioriza realismo anatómico, coherencia óptica, claridad visual y estructura limpia del código.