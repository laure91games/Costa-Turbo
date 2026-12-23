# Costa Turbo

Juego de carreras de motos de agua en 3D para PC. Se juega en el navegador, sin instalar nada.

**Jugar:** <https://laure91games.github.io/Costa-Turbo/>

- **Nueve pruebas contrarreloj de una vuelta**, cada una con su recorrido y su tiempo fijo: tres al amanecer, tres al atardecer y tres con tormenta
- **Tres lugares reales**, levantados con datos de altura y edificios de verdad: la costa de Nerja, el Guadalquivir en Sevilla y el puerto de Málaga
- **Clasificación en línea** de cada prueba, de hoy y de siempre
- Carrera de dos vueltas contra cinco rivales, o paseo libre, en el lugar y con el tiempo que elijas: amanecer, mañana, atardecer o tormenta
- Olas con física, rampas, trucos, turbo, choques con daños y caídas al agua
- Hombre o mujer, con tres conjuntos de playa cada uno; parpadean, miran y sonríen, y la camisa y la coleta se mueven con el viento
- Salpicaduras y gotas en la cámara
- Teclado o mando, tres calidades gráficas y contador de FPS

![Costa Turbo](data/portada.webp)

## Cómo funciona el contrarreloj

Pasa entre las boyas y caza segundos antes de que el reloj llegue a cero. Tu marca son los segundos que te sobran al cruzar la meta. El tiempo de cada prueba no se puede cambiar, así que todas las marcas se consiguen con la misma mar.

| Prueba | Tiempo | Largo | Puertas | Reloj al salir | Plata | Oro |
| --- | --- | --- | --- | --- | --- | --- |
| 1. Las calas | Amanecer | 2,4 km | 23 | 30 s | 18 s | 35 s |
| 2. Los islotes | Atardecer | 2,0 km | 23 | 20 s | 20 s | 40 s |
| 3. El levante | Tormenta | 1,7 km | 17 | 24 s | 18 s | 38 s |
| 4. Mar abierto | Amanecer | 2,0 km | 22 | 16 s | 20 s | 44 s |
| 5. El laberinto | Atardecer | 1,7 km | 20 | 14 s | 20 s | 40 s |
| 6. La gran travesía | Tormenta | 3,3 km | 27 | 35 s | 22 s | 45 s |
| 7. Nerja | Amanecer | 3,5 km | 27 | 30 s | 22 s | 45 s |
| 8. Sevilla | Atardecer | 3,6 km | 25 | 38 s | 20 s | 42 s |
| 9. Málaga | Tormenta | 3,6 km | 23 | 42 s | 20 s | 42 s |

El bronce es por llegar.

| Qué | Tiempo |
| --- | --- |
| Pasar una puerta | +1,5 s |
| Flotador a rayas | +1 s |
| Cronómetro dorado | +5 s |
| Cinco puertas seguidas | +3 s |
| Saltarse una puerta | −3 s |

## Los lugares reales

| Lugar | Qué se ve desde el agua |
| --- | --- |
| Nerja | Balcón de Europa, iglesia de El Salvador, playa Carabeo con el Cototo, Burriana y el chiringuito Ayo, con la sierra detrás |
| Sevilla | Puente de Triana, calle Betis, Maestranza, Torre del Oro, Giralda, puente de San Telmo y Torre Sevilla |
| Málaga | Muelle Uno, el cubo del Pompidou, la Farola, el Palmeral, la catedral, la Alcazaba, Gibralfaro y el puerto comercial |

![Nerja](data/portada_nerja.webp)
![Sevilla](data/portada_sevilla.webp)
![Málaga](data/portada_malaga.webp)

El relieve, la costa, las calles y los edificios salen de datos públicos. Los monumentos están modelados a mano y simplificados, y el fondo del agua es inventado: no sirve para navegar.

## Probarlo en tu ordenador

El juego necesita un servidor local, porque el navegador no carga los módulos al abrir el archivo directamente.

```
python -m http.server 8000
```

Después abre <http://localhost:8000> en Chrome o Edge, con la aceleración gráfica activada.

## Controles

| Tecla | Acción |
| --- | --- |
| W A S D o flechas | Pilotar |
| Mayús | Turbo |
| S + giro | Derrapar y cargar turbo |
| Espacio | Truco en el aire |
| S en el aire | Levantar el morro |
| C | Cambiar de cámara |
| R | Recolocar la moto |
| G | Contador de FPS |
| H | Ocultar el marcador |
| F | Pantalla completa |
| Esc o P | Pausa |

## Publicación

La web se sirve con GitHub Pages desde la raíz de la rama `main`. Cada cambio que se sube a esa rama se publica solo. No hay paso de compilación, pero antes de subir cambios en `src` hay que ejecutar `python tools/versiones.py` para que los navegadores no mezclen archivos viejos y nuevos.

## Qué hay en cada carpeta

| Ruta | Contenido |
| --- | --- |
| `index.html` | Menú, marcador y estilos |
| `src/game.js` | Bucle del juego, carrera, cámara, espuma y mandos |
| `src/crono.js` | Reglas del contrarreloj: puertas, objetos, rachas y medallas |
| `src/premios.js` | Flotadores y cronómetros |
| `src/ranking.js` | Clasificación en línea |
| `src/sim.js` | Física de la moto, choques, daños y rivales |
| `src/ocean.js` | Océano, estelas y espuma |
| `src/craft.js` | Moto, corredores, ropa y pelo |
| `src/fx.js` | Agua pulverizada y posproceso |
| `src/land.js`, `src/world.js` | Terreno, plantas, recorridos y datos de cada prueba y lugar |
| `src/ciudad.js` | Edificios, muelles y palmeras de los lugares reales, con materiales fotografiados y módulos de fachada |
| `src/arboles.js` | Árboles de cerca: tronco y racimos de hojas en 3D |
| `src/monumentos.js` | Balcón de Europa, puente de Triana, Torre del Oro, Farola y demás |
| `src/model.js` | Mallas en binario (generado, no se edita a mano) |
| `data` | Texturas, terreno y cielos |
| `lib` | three.js y tipografía |
| `tools/personas` | Preparación de las personas de Microsoft Rocketbox: postura, gestos, ropa y texturas |
| `tools/corredores` | Generadores de la moto, la ropa y el pelo (Python, Blender y C) |
| `tools/mundo` | Generadores del terreno, las rocas y las plantas |
| `tools/lugares` | Generadores de Nerja, Sevilla y Málaga a partir de OpenStreetMap y del modelo de elevaciones del IGN |
| `tools/lugares/tx` | Preparación de los materiales de fachadas y suelos, las ventanas y puertas, y los árboles de cerca |
| `tools/pruebas` | Pruebas de física y capturas |

La clasificación se guarda en Supabase. La clave que aparece en `src/ranking.js` es pública y solo permite dos cosas: leer la lista y enviar una marca, que la base de datos comprueba antes de aceptar. Si cambias el recorrido, los segundos de salida o las puertas de una prueba (`PRUEBA` en `src/world.js`), hay que cambiar también su fila en la tabla `ct_pruebas` de la base de datos.

Los generadores de `tools` se incluyen como referencia. Tienen rutas fijas del equipo donde se crearon y necesitan los originales de Poly Haven, ambientCG, Microsoft Rocketbox, MakeHuman, OpenStreetMap y el IGN, que no están en el repositorio.

## Créditos

Mapas de Nerja, Sevilla y Málaga: © colaboradores de [OpenStreetMap](https://www.openstreetmap.org/copyright), licencia ODbL. Elevaciones: MDT05 y MDT25 CC BY 4.0 [scne.es](https://www.scne.es), Instituto Geográfico Nacional.

Los demás recursos de terceros y sus licencias están en [`CREDITOS.txt`](CREDITOS.txt).
