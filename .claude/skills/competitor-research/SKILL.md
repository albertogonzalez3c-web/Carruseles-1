---
name: competitor-research
description: Análisis de mercado y competencia para un cliente de la mentoría de Alberto González (coaches fitness). Úsala cuando pida "análisis de competencia", "creadores similares", "mejores piezas del nicho", "qué funciona en el mercado" o crear contenido a partir de eso para un cliente.
---

# Competitor research · Mentoría Alberto González

Objetivo: para UN cliente, encontrar qué están haciendo los creadores y anunciantes de su mismo nicho, qué piezas funcionan, qué hueco queda libre, y convertirlo en contenido propio del cliente (nunca copiado).

## 0 · Antes de nada
- Lee el sistema del cliente: `clientes/<cliente>/historia.md`, `partes/1-perfil.html`, `partes/3-contenido.html`, `contenido-diciembre.md` (o `landing-camsfit/`, `landing-adrian/`). Saca: nicho literal, país/idioma, público, método, palabra clave, formatos que usa, lo prohibido.
- Lista de nichos de los demás clientes: `clientes/_maestra/datos.json` (para no pisar a otro cliente).

## 1 · Fuentes que SÍ funcionan desde aquí
1. **Biblioteca de anuncios de Meta** (`mcp__ads_mcp_server__ads_library_search`, cargar con ToolSearch). Requiere `client_conversation_id` (20 caracteres, el mismo en toda la conversación) y `advertiser_job: "creative_insights_and_ideas"`.
   - Busca con 6–10 términos del nicho en el idioma del cliente ("perder grasa oficina", "recomposición corporal", "rebote dieta", "entrenador online hombres 40"…), `countries` = país del cliente (ES; US para latinos en EE. UU.; PL para Michał), `ad_active_status: "ACTIVE"`, `limit` 25–50.
   - Un anunciante con muchos anuncios activos y que lleva semanas = mensaje que le funciona. Agrupa por `page_name`, apunta títulos/textos y `ad_snapshot_url`.
   - No es scraping masivo: búsquedas puntuales y resumen.
2. **Instagram del cliente** (`ads_get_ig_accounts` / `ads_get_ig_media`): solo funciona si el cliente ha dado acceso a su cuenta de Instagram al Business de Alberto (AGLEZ GROUP) y aparece en `ads_get_ig_accounts` de la cuenta publicitaria "followme" (1554652003138715) o "AGLEZ US" (1057957433816789). Si no aparece, dilo y pide el acceso (ver abajo).
3. **Material que manda Alberto o el cliente**: capturas de perfiles de competidores, enlaces de reels, vídeos descargados (sacar fotogramas con ffmpeg), estadísticas del panel de Instagram, chats exportados.

## 2 · Lo que NO funciona (no lo intentes ni lo prometas)
- instagram.com y tiktok.com están bloqueados por la red de la sesión y piden login: no se pueden abrir perfiles ni reels de terceros.
- No hay métricas de reels de otros creadores. Para "mejores piezas" de un competidor orgánico: pedir capturas de su perfil ordenado o los enlaces de sus reels más vistos.

## 3 · Análisis (entregable)
Documento md + PDF (`python3 tools/md2html.py <md> <html> && node tools/print-pdf.js <html> <pdf>`) en la carpeta del cliente, `competencia-<mes>.md`:
1. **Mapa del mercado**: 5–10 competidores/anunciantes del nicho (nombre de página, país, promesa principal, formato dominante, cuánto tiempo lleva el anuncio, enlace snapshot). Sin opinar de personas, describir lo que hacen.
2. **Patrones que funcionan**: promesas repetidas, ganchos, formatos, ofertas (lead magnet, llamada, reto…), CTAs.
3. **Promesas quemadas** (que todo el mundo dice) y **hueco libre** que encaja con la historia y el método del cliente.
4. **Top 10 piezas de referencia** (con enlace) y por qué funcionan.
5. **Adaptación al cliente**: 15–20 piezas nuevas (gancho literal + 3 variantes para trial reels + guion corto + formato + CTA con su palabra clave), inspiradas en los patrones pero con su historia, su nicho y su forma de hablar. Nunca copiar textos, ni nombrar ni señalar a competidores en el contenido.
6. **Anuncios "sígueme"**: 3 guiones que compitan con lo que vimos, cumpliendo Meta (primera persona o "la mayoría", nunca "¿tienes…?", sin antes/después).

## Reglas
- No inventar cifras, casos ni testimonios del cliente: [corchetes].
- Respetar lo prohibido de cada cliente (salud sensible, pautas de bajada de peso, etc.).
- Lenguaje del cliente (España, español neutro para latinos EE. UU., inglés para Michał).

## Cómo dar acceso a Instagram de un cliente
El cliente, desde Meta Business Suite de su cuenta: Configuración → Socios (Partners) → Añadir → identificador del Business de Alberto (AGLEZ GROUP) → dar acceso a su cuenta de Instagram (contenido y estadísticas). Después Alberto, en su Business, asigna esa cuenta de Instagram a la cuenta publicitaria "followme". Luego `ads_get_ig_accounts` la mostrará.
