# Retención: cómo se escribe y se monta un corto que no se desliza

Para los canales nuevos de vídeos cortos (geografía y supervivencia; Shorts de YouTube y Reels de Facebook, el mismo
archivo de 1080 × 1920). Sale de tres sitios: lo medido con el rastreador (`rastreador/informes/`), las guías de
HyperFrames (vertical, explicativos e historia) y lo aprendido en los cortos de BusinessForMen
(`businessformen/cortos/README.md`, cuyas reglas de formato valen aquí también).

## Lo que dicen los datos

- **60–90 s.** En TikTok, los vídeos de 60–90 s llegan a 100.000 vistas el doble de veces que los de 30–60 s, en
  español, inglés y portugués. Los Shorts de geografía y supervivencia que más superan a su canal duran 45–90 s.
- **La pregunta sobre el mapa** («¿Por qué…?») es el formato con el que canales de menos de 2.500 suscriptores pasan de
  100.000 vistas en geografía. En supervivencia, el final contado en la primera frase («cayó 3.000 metros… y
  sobrevivió»).
- Muchos lo ven sin sonido: subtítulos quemados siempre, salvo cuando la pantalla ya escribe en grande lo que dice la
  voz (SOLA, NO LA VEN): ahí sobran y se quitan en ese tramo (`sin_subtitulos`).

## Las diez reglas

1. **El segundo 0 ya engancha.** El fotograma 0 es la miniatura: la frase del gancho escrita en grande sobre la imagen
   que la demuestra. La voz entra a los 0,1 s. Nada de logo, negro ni presentación.
2. **El gancho es una tensión, no un tema.** En 8 palabras o menos, algo que choca: un dato imposible, una pregunta sin
   respuesta obvia o el final por delante. «Este país mide 4.270 km… y a veces solo 90 de ancho», no «hoy hablamos de
   Chile».
3. **Un bucle abierto antes de los 10 s.** Se promete algo que solo llega al final: «tres razones, y la última es la
   que nadie cuenta», «su padre le había enseñado una regla». El espectador se queda para cerrarlo.
4. **Un reenganche cada 15–20 s.** Una frase que reabre la tensión cuando el vídeo podría bajar: «pero eso no
   explica…», «y entonces llegó lo peor», un número que sube. Va justo antes de los puntos donde se desliza.
5. **Guion sencillo, intriga alta.** Frases de 12 palabras o menos, una idea por frase, sin subordinadas, vocabulario
   de todos los días. En las historias, presente histórico («cae», «despierta»): se vive, no se recuerda. Cifras y
   nombres concretos; cada dato, contrastado.
6. **Algo cambia cada 1–2 s, en la palabra que lo dice.** Corte, cámara que vuela, rótulo que entra, cifra que cuenta.
   Ningún plano quieto más de 2 s; ninguna escena de más de 4,5 s sin un cambio dentro. La imagen cuenta lo mismo que
   la voz: quitando el sonido, se entiende.
7. **Sube la apuesta en cada tramo.** Cada paso es más grave, más grande o más raro que el anterior. Lo mejor no va al
   principio del cuerpo: va al final, antes de la respuesta.
8. **La recompensa al 75–90 %.** La respuesta o la regla, en una frase de 8 palabras o menos, con el momento visual más
   grande del vídeo (una sola vez) y medio segundo de silencio antes.
9. **Bucle al final.** La última frase empalma con la primera («…y por eso mide 4.270 km» → «Este país mide 4.270 km…»)
   y el último plano vuelve al primero. Sin tarjeta de cierre ni «suscríbete»: el bucle hace que se vea dos veces. Para
   la serie, una puerta abierta antes del bucle («y por eso Bolivia no tiene mar… pero esa es otra historia»).
10. **El sonido empuja.** Música presente y medida (graves bajo 150 Hz por debajo del 30 %), un efecto en cada golpe
    visual, la música se retira antes de la recompensa y vuelve en el bucle. Entrega a −14 LUFS.

## Esqueleto de cada nicho (unos 70 s, 170–190 palabras a 2,6 por segundo)

**Geografía («¿Por qué…?»).** El mapa es el protagonista y la cámara no corta: vuela de un sitio a otro.

| Tramo | Tiempo | Qué pasa |
| --- | --- | --- |
| Gancho | 0–4 s | la pregunta escrita sobre el mapa y el dato que choca, ya en pantalla |
| Escala | 4–12 s | el tamaño hecho físico: la forma del país sobre otro sitio conocido |
| Bucle abierto | 12–15 s | «tres razones…», la última, prometida |
| Razón 1, 2 y 3 | 15–55 s | una por mapa, cada una más sorprendente; un reenganche entre la 2 y la 3 |
| Respuesta | 55–63 s | en una frase, con el plano más grande |
| Puerta y bucle | 63–70 s | la pregunta siguiente de la serie y vuelta al primer plano |

**Supervivencia (historia real).** El final va delante; el viaje, en tiempo presente y contado por días.

| Tramo | Tiempo | Qué pasa |
| --- | --- | --- |
| Gancho | 0–4 s | quién, lo imposible y «sobrevivió» |
| El momento cero | 4–15 s | fecha, lugar y el instante en que todo se rompe |
| Sola | 15–25 s | lo que tiene y lo que no: el inventario del desastre |
| La regla (bucle abierto) | 25–30 s | «su padre le había enseñado una regla» |
| El calvario | 30–52 s | los días que pasan (contador), cada peligro peor que el anterior |
| La regla, revelada | 52–60 s | la regla y lo que hizo con ella |
| El rescate y el dato final | 60–68 s | quién la encuentra y la cifra que lo pone en su sitio |
| Bucle | 68–72 s | la última frase empalma con la primera |

## Revisión antes de entregar

- **P0:** el fotograma 0 se lee y engancha en el móvil; el bucle abierto llega antes de los 10 s; no hay un plano quieto
  de más de 2 s; los subtítulos van en la franja segura (1168–1320 px) y nada importante bajo 1330 px ni bajo la
  columna de botones de la derecha; cada dato, con su fuente en el guion.
  **El sonido no compite con la voz:** `python3 audio/revisar_mezcla.py <proyecto>` antes de renderizar, con 0 avisos
  (cada efecto, al menos 8 LU bajo la voz mientras habla; en una pausa, no más de 3 LU bajo su nivel medio).
- **P1:** reenganches cada 15–20 s; la recompensa es el plano más grande y llega con silencio antes; el último plano
  empalma con el primero; el sonido no tiene huecos. **Cada texto da tiempo a leerse:** 0,5 s más 0,3 s por palabra (1,5 s como
  mínimo), y la pregunta o la frase final, 2 s; lo mide `hf.sh check` (`line_unread`).
- **P2:** ningún recurso visual se repite dos veces seguidas; las curvas de movimiento según su papel
  (`docs/investigacion-edicion.md`).

## Qué medir (a las 48 h y a los 7 días)

- YouTube Studio: **vistos frente a deslizados** (el primer segundo), **porcentaje medio visto** (pasar del 100 % es que
  se vuelve a ver) y suscriptores por vídeo. Facebook: reproducciones de 3 s y tiempo medio.
- `python3 rastreador/youtube.py canal @canal`: qué vídeos superan la mediana del propio canal. Lo que funcione se repite
  (el formato, no el tema); lo que no, se desmonta (`rastreador/desmontar.py`) frente a uno que sí.
