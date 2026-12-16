---
name: reel-inmobiliario-veo
description: Crea reels verticales de propiedades en venta estilo "Open House" (agente que presenta caminando, banner fijo con fecha y horario, ficha con dirección y precio, palabras clave gigantes de colores, tomas de dron/FPV de la zona y transiciones con desenfoque de giro, barrido y zoom). Úsala cuando pidan un video inmobiliario, de casa en venta, open house, propuesta para una inmobiliaria o agente, o prompts de Veo 3 para tomas de una propiedad, y para montar esas tomas en el reel final.
---

# Reel inmobiliario estilo "Open House" con Veo 3

Esta habilidad reproduce un modelo de edición analizado de un reel real de 60 s (9:16, 30 fps). Tiene dos fases:
1. **Preproducción:** guion de voz + lista de tomas + prompts de Veo 3 (`referencias/prompts_veo3.md`).
2. **Montaje:** `scripts/montar_reel.py` une las tomas, aplica transiciones, gráficos fijos, subtítulos cinéticos, voz y música.

## 1. ADN del estilo (respétalo siempre)

| Elemento | Cómo es |
|---|---|
| Formato | Vertical 1080×1920, 45–60 s, 18–25 tomas, ritmo de 1,5–5 s por toma |
| Gráfico superior fijo | Tarjeta azul marino (#1F2B45) con borde dorado (#D4AF6A): línea pequeña con la fecha en mayúsculas espaciadas, título serif grande "OPEN HOUSE" (o el texto de la campaña) y una píldora dorada con el horario |
| Gráfico inferior fijo | Ficha marino con dirección (sans bold), ciudad (pequeño) y **precio en serif dorado** a la derecha |
| Presentador(a) | Agente que camina hacia la cámara hablando a cámara (gimbal retrocediendo), en exterior al inicio y al final, y en 2–3 momentos dentro de la casa con los brazos abiertos o señalando |
| Subtítulos | Por grupos de 2–4 palabras: texto pequeño blanco + **una palabra clave gigante** (negra, degradado amarillo/verde/azul/cian, sombra suave) en el centro, y a veces una palabra en itálica debajo. Las cifras (m², precio) también van gigantes |
| Tomas de zona | Dron y FPV: lago o parque, centros comerciales, campo de golf, distrito comercial, vías. Muestran "lo que tienes alrededor" |
| Interiores | Gimbal lento por sala, cocina, habitaciones con luz de sol en franjas, comedor, baño; un plano de detalle de un diferencial (cargador de carro eléctrico, chimenea, terraza) |
| Transiciones | Corte seco en el beat la mayoría de las veces, y en los cambios de bloque **giro con desenfoque (spin)**, **barrido (whip)** o **zoom con desenfoque** de 0,2–0,3 s |
| Audio | Voz en off/a cámara del agente + música corporativa-pop con ritmo marcado (100–120 BPM) debajo de la voz |
| Estructura | Hook con el agente (0–5 s) → giro de dron sobre la casa → fachada y patio → interior con el agente "empieza tu mañana…" → bloque de la zona en dron (10–15 s) → recorrido interior rápido → diferencial → CTA del agente frente a la casa "contáctame" |

## 2. Flujo de trabajo

1. Pide (o asume y declara) los datos: dirección, ciudad, precio, área, habitaciones/baños, 3–4 lugares cercanos, diferenciales, fecha y horario del open house, nombre y aspecto del agente, idioma del video.
2. Escribe el guion de voz de 110–140 palabras (≈50 s) siguiendo la estructura. Frases cortas; la primera debe ser un hook sobre la zona o el estilo de vida.
3. Genera la lista de tomas y los prompts con la fórmula de `referencias/prompts_veo3.md`. Repite **literalmente** el bloque de descripción del agente en cada toma donde aparece, para mantener la coherencia del personaje.
4. Cuando el usuario tenga los clips, llena `plantilla_proyecto.json` (orden, recortes, transiciones, qué tomas conservan audio) y ejecuta:
   ```bash
   python3 .claude/skills/reel-inmobiliario-veo/scripts/montar_reel.py proyecto.json
   ```
   - `subtitulos: "auto"` transcribe la voz con faster-whisper y elige la palabra clave de cada grupo (prioriza `palabras_clave`).
   - Cada toma acepta `inicio`, `duracion` (segundos de la toma original), `velocidad`, `transicion` (`corte`, `spin`, `whip`, `zoom`; se aplica a la salida de esa toma y la entrada de la siguiente), `audio` (true para conservar su sonido, p. ej. el agente hablando en Veo) y `volumen`.
   - La música se atenúa sola cuando habla la voz (sidechain).
5. Revisa fotogramas del resultado (cada 3 s) y verifica que los subtítulos no tapen la cara del agente; ajusta `altura_subtitulos` (0–1) si hace falta.

## 3. Reglas
- No inventes datos de la propiedad (precio, área, ubicación). Si faltan, usa marcadores `[PRECIO]` y dilo.
- Si es una **propuesta** para un cliente, marca el video como demostración y avisa que las imágenes son generadas con IA (no deben publicarse como la propiedad real si no lo son).
- Veo 3 genera clips de hasta 8 s: planea cada toma de 4–8 s y recorta en el montaje.
- Prompts de Veo en inglés (mejor adherencia); los diálogos van entre comillas en el idioma del video.

## 4. Versión creativa (más impacto que la referencia)
`scripts/ejemplo_creativo/` tiene el montaje que se hizo con 5 clips de Veo y sirve de modelo para piezas premium:
- `musica.py`: música original procedural a 120 BPM (vi-IV-I-V), con risers, whooshes e impactos en los cortes (`python3 musica.py salida.wav 6.0,13.5,21.5,29.5`). Corta las tomas en múltiplos de 0,5 s para que caigan en el beat.
- `componer.py`: compositor por fotograma con banner animado con brillo, ficha que se revela con barrido (y se actualiza con un "pop" al decir el dato), subtítulos 3D palabra por palabra, contador animado de m², fichas con íconos de "lo que tienes cerca" en la toma de dron, rótulos numerados de cada espacio en el recorrido interior, transiciones spin/zoom/whip con destellos de luz y separación RGB, pulso de cámara al ritmo, grano y viñeta, y tarjeta final con CTA, botón pulsante y partículas doradas.
- Si Veo pronuncia literalmente un marcador como "[ZONA]", corta esas palabras del audio (en tomas con el agente a cámara, disimula el salto con un punch-in de zoom).
