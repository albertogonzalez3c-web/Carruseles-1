# Brief: 50 piezas de contenido de diciembre por cliente (mentoría Alberto González)

Alberto quiere, para cada cliente, **50 propuestas de contenido para diciembre 2026** + **un orden diario de stories**, en PDF. Las va a leer él y las entrega como suyas: tienen que parecer revisadas a mano, una a una, para ESE cliente. Originales, auténticas, nada genérico ni con olor a IA.

## Antes de escribir (obligatorio, por cliente)
Lee en su carpeta: `historia.md` (si existe), `partes/1-perfil.html`, `partes/2-oferta.html`, `partes/3-contenido.html` (nicho exacto, método, ángulos, familias, formatos, palabra clave, CTA), y `index.html`. Usa SU nicho literal, SU método, SUS casos reales, SUS frases, SU palabra clave, SU país/idioma/moneda. Mira también las capturas/material de entrada si hay. Referencia de estilo y nivel: `clientes/xavier-garcia/guiones-semana-2.md` y `guiones-semanas-3-5.md` (no copies temas).

## Qué tiene que tener el documento
1. **Cabecera corta**: el foco de diciembre para este cliente en 3–4 líneas (por qué estas piezas, qué buscamos este mes), y una tabla resumen de las 50 (nº · semana · formato · título · ángulo).
2. **Orden de stories del día a día** (1 página): secuencia tipo diaria por bloques (p. ej. mañana conexión/rutina, mediodía valor, tarde prueba social/rol entrenador, noche CTA suave) adaptada a su vida real y su nicho, con 2–3 ejemplos concretos por bloque, y qué días meter secuencia de venta con su palabra clave. Si tiene WhatsApp Estados en su sistema, una línea sobre eso.
3. **Las 50 piezas**, repartidas en las 4–5 semanas de diciembre (1–31 dic), formatos variados según lo que use ese cliente (voz en off, yapping, green screen, rol de entrenador, casos/prueba, carruseles conexión y valor — mínimo 3 carruseles/semana alternando, tendencias, YouTube si lo trabaja, reacciones si aplica). Calendario real de diciembre: puente de la Constitución (6–8, España), Navidad, cenas de empresa, Nochebuena/Nochevieja, Reyes (5–6 ene), "no esperes a enero", propósitos, comidas familiares, vacaciones, menos tiempo, frío. Para EE. UU./latinos: Thanksgiving ya pasó, Christmas, New Year, Las Posadas/Guadalupe (12 dic) si encaja con su público, español neutro y USD. Para Polonia (Michał): en inglés, contexto polaco (Wigilia, Sylwester).
   Cada pieza con este formato:
   ```
   ### 07 · Semana 2 · VOZ EN OFF — "Título"
   **Ángulo:** (familia + lo que siente el espectador, en sus palabras)
   **Mensaje central:** una frase
   **Ganchos:** 1… 2… 3… (3 variantes para trial reels; en carruseles: portada + 2 alternativas)
   **Guion:** 5–9 frases cortas, como habla ESE cliente, con algo aplicable hoy (en carrusel: slide a slide)
   **Cierre / CTA:** (su CTA y palabra clave en ~1 de cada 3)
   **Pie de post:** 1–3 líneas
   ```
   Si una pieza sirve de anuncio "sígueme", márcala "(apta anuncio)" y que su gancho cumpla Meta (primera persona o "la mayoría", nunca "¿tienes…?" ni atribuir rasgos/salud al espectador).
   Datos: solo estudios reales y conocidos, con fuente breve; si dudas, no pongas el dato. Datos personales o de clientes que no estén en su material: entre [corchetes] para que los rellene. NUNCA inventar casos, testimonios, cifras de clientes ni hechos de su vida. No decir qué clips usar. Nada sensible (salud de terceros, familia, menores) más allá de lo que ya publica. Respeta prohibiciones específicas de cada cliente que estén en su material (p. ej. Carlos Jimena: nada de pautas de bajada de peso, no nombrar a otros preparadores; Michał: péptidos/TRT no en anuncios).
   Variedad real: que no haya dos piezas con la misma idea; mezcla conexión, valor, autoridad, prueba, polémica sana, día a día, objeciones convertidas en contenido.

## Archivos (por cliente)
- `<carpeta>/contenido-diciembre.md`
- `<carpeta>/<Nombre>-contenido-diciembre.pdf`: `python3 tools/md2html.py <md> <scratch>/<x>.html && node tools/print-pdf.js <scratch>/<x>.html <pdf>` (ejecuta node desde la raíz del repo; `require('playwright')` funciona). Scratch: `/tmp/claude-0/-home-user-Carruseles-1/84eb04a3-ddae-53cb-914f-f909d54e0bc5/scratchpad/`. Comprueba con `pdftotext` que salen las 50.
No hagas commit ni publiques.
