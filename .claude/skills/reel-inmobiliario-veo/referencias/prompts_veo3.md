# Prompts de Veo 3 – Reel "Open House"

## Fórmula de cada prompt
`[Tipo de plano + movimiento de cámara] + [sujeto/acción] + [lugar y detalles] + [luz y hora] + [estilo] + [audio] + [restricciones]`

- Pide formato vertical 9:16 si tu plataforma lo permite (Flow / Gemini / Vertex). Si solo da 16:9, el script de montaje recorta al centro: deja el sujeto centrado.
- Duración: 8 s por clip; en el montaje se usan 1–5 s de cada uno.
- Cierra cada prompt con: `No text, no subtitles, no logos, no watermarks.` (los textos se ponen en el montaje).
- En tomas sin agente pide `Audio: soft ambient sound only, no music, no voices.` para que el ruido no estorbe la mezcla.
- Si Veo permite una imagen de referencia del personaje (ingredientes / imagen a video), úsala en todas las tomas del agente.

## Bloque del agente (pégalo idéntico en cada toma donde aparece)
> AGENT: a confident Latina real estate agent in her mid-30s, long dark brown wavy hair, warm smile, wearing a fitted olive-green sleeveless blouse, high-waisted light beige tailored trousers and nude heels, small gold earrings, natural makeup.

## Bloque de la casa (pégalo en exteriores e interiores para que sea la misma casa)
> HOUSE: a two-story modern family home with light stone and beige stucco facade, dark grey window frames, a grey wooden front door under a stone arch, manicured front lawn, low hedges and a concrete walkway; interiors with warm wide-plank wood floors, white walls, tall windows and white shaker kitchen cabinets with quartz countertops.

## Estilo común
> Style: premium real estate commercial, shot on a gimbal-stabilized cinema camera, 24mm lens, crisp HDR, warm natural color grade, realistic, high detail.

## Guion base (≈50 s)
Reemplaza los marcadores. Las líneas de las tomas con el agente hablando se generan **dentro de Veo** (diálogo entre comillas). Las líneas marcadas como **VO** son voz en off: grábalas o genéralas aparte (por ejemplo con ElevenLabs) y ponlas en `voz` del proyecto.

| # | Bloque | Texto |
|---|---|---|
| A | Hook (toma 1) | "Vivir en [ZONA] no se trata de dónde vives… sino de todo lo que tienes a tu alrededor." |
| B | Interior (toma 6) | "Empieza tus mañanas en una casa con más de [ÁREA] metros cuadrados." |
| C | Terraza (toma 7) | "Luego sal a tomar el café aquí, o camina hasta [PARQUE/LAGO]." |
| D | Zona (VO, tomas 8–11) | "A minutos de centros comerciales, restaurantes y [LUGAR ICÓNICO]… todo en una de las zonas más buscadas de [CIUDAD]." |
| E | Cocina (toma 12) | "Y viene con cocina abierta, [N] habitaciones y espacio de sobra para recibir a los tuyos." |
| F | CTA (toma 19) | "Oportunidades como esta no esperan. Contáctame hoy y agenda tu visita." |

## Lista de tomas y prompts

**Toma 1 – Hook, agente caminando a cámara (5–6 s, con audio)**
```
Vertical 9:16. Medium-wide tracking shot, gimbal camera moving slowly backward as AGENT walks toward the camera along the front walkway of HOUSE, smiling and talking directly to the camera with natural hand gestures. Late afternoon golden sunlight, soft shadows. She says in Spanish, warm and confident: "Vivir en [ZONA] no se trata de dónde vives… sino de todo lo que tienes a tu alrededor." Audio: her voice clear, light birdsong, no music. Style: premium real estate commercial, gimbal-stabilized cinema camera, 24mm lens, crisp HDR, warm natural grade, realistic. No text, no subtitles, no logos, no watermarks.
```

**Toma 2 – Dron FPV en espiral sobre la casa (1–2 s útiles, transición spin)**
```
Vertical 9:16. FPV drone shot diving fast from high above while spinning 360 degrees around the roof of HOUSE, revealing the green backyard and the neighborhood, strong motion blur at the edges. Bright midday sun, blue sky with soft clouds. Audio: whoosh of the drone, no music, no voices. Realistic, high detail. No text, no logos, no watermarks.
```

**Toma 3 – Fachada heroica (1–2 s)**
```
Vertical 9:16. Low-angle wide shot of the front facade of HOUSE with the driveway and lawn in the foreground, slow push-in, sun flare peeking over the roofline. Blue sky. Audio: soft ambient sound only. Premium real estate style, crisp HDR. No text, no logos, no watermarks.
```

**Toma 4 – Patio trasero (1–2 s)**
```
Vertical 9:16. Wide shot of the large green backyard and the rear facade of HOUSE with a covered patio, slow lateral dolly to the right, fluffy clouds, late morning light. Audio: soft ambient birds only. Realistic, premium real estate style. No text, no logos, no watermarks.
```

**Toma 5 – Arco de piedra y puerta (1–2 s, transición whip)**
```
Vertical 9:16. Smooth gimbal push-in toward the stone arch entrance and grey wooden front door of HOUSE, potted plants and wall lantern beside it, soft daylight. Audio: soft ambient only. Premium real estate style. No text, no logos, no watermarks.
```

**Toma 6 – Agente en la sala vacía "empieza tus mañanas" (4–5 s, con audio)**
```
Vertical 9:16. Wide gimbal shot inside the bright empty living room of HOUSE, morning sunlight streaming through tall windows onto the wood floor, ceiling fan turning slowly. AGENT walks toward the camera, opens her arms to present the space and says in Spanish with a smile: "Empieza tus mañanas en una casa con más de [ÁREA] metros cuadrados." Camera moves slowly backward. Audio: her voice clear, slight room echo, no music. Realistic, premium real estate style. No text, no subtitles, no logos, no watermarks.
```

**Toma 7 – Agente en la terraza cubierta (4 s, con audio)**
```
Vertical 9:16. Medium shot on the covered back porch of HOUSE with white French doors open behind her. AGENT steps out, gestures toward the yard and says in Spanish: "Luego sal a tomar el café aquí, o camina hasta [PARQUE/LAGO]." Soft morning light, gimbal moving slowly backward. Audio: her voice, light birdsong, no music. Realistic. No text, no subtitles, no logos, no watermarks.
```

**Toma 8 – Dron sobre lago/parque con lancha (2–3 s)**
```
Vertical 9:16. Aerial top-down drone shot following a white speedboat cutting across a turquoise-green lake, leaving a long white wake, wooded shoreline and private docks below. Sunny day. Audio: distant boat engine and water, no music. Realistic, cinematic. No text, no logos, no watermarks.
```

**Toma 9 – Dron sobre zona de entretenimiento (2 s)**
```
Vertical 9:16. Aerial drone shot slowly flying forward over a modern golf driving range with green netting and colorful targets next to a large parking lot and suburban buildings, clear afternoon light. Audio: soft wind, no music. Realistic, cinematic. No text, no logos, no watermarks.
```

**Toma 10 – Dron sobre centro comercial (2 s)**
```
Vertical 9:16. Aerial drone shot gliding over a large open-air shopping center with rooftops, palm trees or green areas, busy parking lots and people walking, golden hour light. Audio: soft wind and distant city ambience, no music. Realistic, cinematic. No text, no logos, no watermarks.
```

**Toma 11 – FPV rápido hacia un edificio icónico (1 s, transición zoom)**
```
Vertical 9:16. Fast FPV drone dive straight toward the glass facade of a modern mall building, accelerating with strong radial motion blur, then tilting up to reveal a mixed-use district with apartments, restaurants and a sports field. Sunny day. Audio: drone whoosh only. Realistic. No text, no logos, no watermarks.
```

**Toma 12 – Agente en la cocina (4–5 s, con audio)**
```
Vertical 9:16. Medium-wide shot in the open kitchen of HOUSE: white shaker cabinets, quartz island with pendant lights, stainless-steel appliances. AGENT walks along the island touching the countertop and says in Spanish: "Y viene con cocina abierta, [N] habitaciones y espacio de sobra para recibir a los tuyos." Soft daylight, gimbal moving backward. Audio: her voice, no music. Realistic, premium real estate style. No text, no subtitles, no logos, no watermarks.
```

**Toma 13 – Detalle de la isla (1–2 s)**
```
Vertical 9:16. Slow gimbal orbit around the kitchen island of HOUSE with two black lantern pendant lights, quartz countertop and bar stools, warm afternoon light, shallow depth of field. Audio: soft ambient only. No people. No text, no logos, no watermarks.
```

**Toma 14 – Pasillo FPV (1 s, transición zoom)**
```
Vertical 9:16. Fast indoor FPV drone flight through the bright hallway of HOUSE toward a sunlit room, strong motion blur at the edges. Audio: soft whoosh only. No people. No text, no logos, no watermarks.
```

**Toma 15 – Habitación principal con sol en franjas (2 s)**
```
Vertical 9:16. Wide gimbal shot slowly moving into an empty primary bedroom of HOUSE with a white ceiling fan, tray ceiling and three windows, sunlight casting stripes of light from the blinds across the wood floor. Audio: soft ambient only. No people. No text, no logos, no watermarks.
```

**Toma 16 – Comedor con techo artesonado (2 s)**
```
Vertical 9:16. Slow gimbal push-in into a dining room of HOUSE with a white coffered ceiling, wainscoting walls, a linear chandelier, an elegant table and a cream rug, warm natural light. Audio: soft ambient only. No people. No text, no logos, no watermarks.
```

**Toma 17 – Baño principal (2 s)**
```
Vertical 9:16. Smooth gimbal shot revealing a primary bathroom of HOUSE with a soaking tub under a window and a frameless glass walk-in shower, soft daylight, clean white and beige tones. Audio: soft ambient only. No people. No text, no logos, no watermarks.
```

**Toma 18 – Diferencial: cargador de carro eléctrico (1,5 s)**
```
Vertical 9:16. Close-up slow push-in on a modern wall-mounted electric vehicle charger in a clean white garage, with a coiled bright yellow charging cable hanging below, soft side light, shallow depth of field. Audio: soft electrical hum only. No text, no logos, no watermarks.
```
(Cámbialo por el diferencial real: piscina, chimenea, terraza en la azotea, gimnasio…)

**Toma 19 – CTA del agente frente a la casa (5–6 s, con audio)**
```
Vertical 9:16. Medium-wide tracking shot, gimbal moving backward as AGENT walks out of the front door of HOUSE along the walkway toward the camera, smiling, and says in Spanish with energy: "Oportunidades como esta no esperan. Contáctame hoy y agenda tu visita." She ends with a friendly inviting hand gesture. Late afternoon warm light. Audio: her voice clear, light birdsong, no music. Realistic, premium real estate style. No text, no subtitles, no logos, no watermarks.
```

## Orden de montaje sugerido (≈55 s)
1 (5,5 s, spin) → 2 (1,2) → 3 (1,0) → 4 (1,0) → 5 (1,0, whip) → 6 (4,5) → 7 (4,0, whip) → 8 (2,5) → 9 (2,0) → 10 (2,0) → 11 (1,0, zoom) → 12 (5,0) → 13 (1,5) → 14 (0,8, zoom) → 15 (1,8) → 16 (1,8) → 17 (1,8) → 18 (1,5) → 19 (6,0)
