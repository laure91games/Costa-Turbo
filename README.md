# Costa Turbo

Juego de carreras de motos de agua en 3D para PC, iPhone, iPad y Android. Se juega en el navegador, sin instalar nada, con el mismo enlace en todos.

**Jugar:** <https://laure91games.github.io/Costa-Turbo/>

- **Once circuitos**, cada uno en un lugar y con su tiempo fijo, con rampas, barreras que se rodean o se saltan y atajos
- **Carrera contra cinco rivales** que buscan el rebufo, adelantan, cierran la puerta y se equivocan. Su nivel sube si ganas y baja si te quedas atrás
- **Contrarreloj** de una vuelta, con clasificación en línea de hoy y de siempre
- **Tu usuario**: se pide un apodo antes de la primera partida; si quieres, entras con Google y las medallas, los tiempos y el piloto pasan del ordenador al móvil
- **Diez lugares reales**, levantados con mapas públicos: la costa de Nerja, el Guadalquivir en Sevilla, el puerto de Málaga, Punta Umbría, con su playa de mar y su playa de ría, la playa del Arenal de Burriana en pleno festival de música, la bahía de Santander con la península de la Magdalena, San Sebastián con la playa de la Concha, la ría de Vigo a la puesta de sol, con las Cíes al fondo, la ría de Bilbao de noche, del Zubizuri al Puente Colgante, y el Manzanares a su paso por Madrid, con el Vicente Calderón todavía en pie
- **Recorrido siempre a la vista**: corchera de flotadores a los dos lados (rojos a tu izquierda, amarillos a tu derecha), que no se desenfoca al correr, paneles de flechas en las curvas, la puerta siguiente iluminada y minimapa con rampas, atajos y rivales
- **Vista del circuito** antes de cada salida, con los puntos de interés marcados, y vuelo por los sitios más reconocibles
- Física propia: turbina que se llena y se vacía, casco que cantea y muerde el agua, pantocazos contra las olas, estelas que mueven a las demás motos, choques con daños y caídas
- El agua que levanta cada moto, rivales incluidas, nace como láminas que se rompen en hilos y gotas y deja espuma donde cae
- Hombre o mujer, con tres conjuntos de playa cada uno; parpadean, miran y sonríen, y la camisa y la coleta se mueven con el viento
- Salpicaduras y gotas en la cámara
- Teclado, mando o pantalla táctil; tres calidades gráficas y contador de FPS
- Modo Ultra para PC con motor gráfico propio sobre WebGPU (Three.js no dibuja nada en él)

![Costa Turbo](data/portada.webp)

## Cómo funciona la carrera

| Circuito | Tiempo | Vuelta | Vueltas |
| --- | --- | --- | --- |
| 1. Las calas | Amanecer | 1,5 km | 3 |
| 2. Nerja | Pleno día | 2,9 km | 2 |
| 3. Sevilla | Atardecer | 2,1 km | 2 |
| 4. Málaga | Tormenta | 2,3 km | 2 |
| 5. Punta Umbría | Mañana | 3,4 km | 2 |
| 6. Burriana | Anochecer | 2,7 km | 2 |
| 7. Santander | Nubes y claros | 4,1 km | 2 |
| 8. San Sebastián | Última hora de la tarde | 3,8 km | 2 |
| 9. Ría de Vigo | Puesta de sol | 4,1 km | 2 |
| 10. Ría de Bilbao | Noche, recién llovido | 4,2 km | 2 |
| 11. Madrid | Hora dorada | 4,4 km | 2 |

- No hay turbo: se gana con la trazada, el rebufo, los saltos y los atajos.
- La tobera es la que gira la moto: sin gas apenas dobla. Freno y giro a la vez, derrape.
- Las barreras naranjas se rodean, o se saltan por su rampa.
- El arco amarillo marca un atajo.
- Si aceleras justo antes del «¡Ya!», sales con la turbina llena.

## Cómo funciona el contrarreloj

Pasa entre las boyas y caza segundos antes de que el reloj llegue a cero. Tu marca son los segundos que te sobran al cruzar la meta. El tiempo de cada fase no se puede cambiar, así que todas las marcas se consiguen con la misma mar.

| Fase | Puertas | Reloj al salir | Plata | Oro |
| --- | --- | --- | --- | --- |
| 1. Las calas | 19 | 10 s | 10 s | 17 s |
| 2. Nerja | 25 | 28 s | 14 s | 25 s |
| 3. Sevilla | 19 | 22 s | 9 s | 17 s |
| 4. Málaga | 21 | 12 s | 18 s | 27 s |
| 5. Punta Umbría | 25 | 26 s | 10 s | 19 s |
| 6. Burriana | 25 | 24 s | 11 s | 17 s |
| 7. Santander | 27 | 36 s | 12 s | 21 s |
| 8. San Sebastián | 26 | 38 s | 11 s | 20 s |
| 9. Ría de Vigo | 27 | 36 s | 12 s | 21 s |
| 10. Ría de Bilbao | 27 | 62 s | 13 s | 23 s |
| 11. Madrid | 28 | 48 s | 14 s | 24 s |

El bronce es por llegar.

En el mapa del menú cada fase tiene tres medallas: la de la carrera (cinta de cuadros, para los tres primeros), la del crono (cinta roja, según el tiempo que te sobra) y la de la clasificación en línea (cinta azul, para los tres primeros puestos). Si estás en la clasificación pero fuera del podio, se ve tu puesto.

| Qué | Tiempo |
| --- | --- |
| Pasar una puerta | +1,5 s |
| Bandera azul | +1 s |
| Bandera verde o globo | +5 s |
| Cinco puertas seguidas | +3 s |
| Saltarse una puerta | −3 s |

## Los lugares reales

| Lugar | Qué se ve desde el agua |
| --- | --- |
| Nerja | Balcón de Europa, iglesia de El Salvador, las playas de Calahonda, El Chorrillo, Carabeo y Carabeillo, el edificio Carabeo 60, el Cototo, Burriana y el chiringuito Ayo, con la sierra detrás |
| Sevilla | Puente de Triana, calle Betis, Maestranza, Torre del Oro, Giralda, puente de San Telmo y Torre Sevilla |
| Málaga | Muelle Uno, el cubo del Pompidou, la Farola, el Palmeral, la catedral, la Alcazaba, Gibralfaro y el puerto comercial |
| Punta Umbría | Playa de la Ría, puerto deportivo de La Canaleta, espigón con su baliza, playa del mar, Torre Almenara, la canoa y las marismas de la isla de Saltés, con Huelva al fondo |
| Burriana | Playa del Arenal con tres escenarios, miles de personas bailando, noria, globo cautivo, camping y puestos de comida, los espigones, el Far Negre y el puerto, con las sierras detrás |
| Santander | Palacio de la Magdalena y sus caballerizas, playas de la Magdalena y Bikini, embarcadero real, faro de la Cerda, isla de la Torre, la Horadada, isla de Mouro, el Camello y el Gran Casino del Sardinero |
| San Sebastián | Playas de la Concha y Ondarreta, ayuntamiento, La Perla, palacio de Miramar, monte Igueldo con su torreón, isla de Santa Clara, monte Urgull con el Sagrado Corazón, el puerto y el Club Náutico |
| Ría de Vigo | Puente de Rande con su ampliación, monte de A Guía con la ermita y el Cristo, las bateas, que hacen de eslalon, marina Dávila, los astilleros de Teis, el puerto de contenedores, la playa de Rande, Domaio y, a poniente, las islas Cíes con el sol encima |
| Ría de Bilbao | De noche: Zubizuri y torres Isozaki, puente de La Salve, museo Guggenheim, pasarela Pedro Arrupe, torre Iberdrola, puente de Deusto entreabierto, palacio Euskalduna, puente Euskalduna, San Mamés encendido, los diques y la grúa Carola, Zorrozaurre con sus naves pintadas y el Puente Colgante, con la barquilla cruzando de verdad mientras pasas por debajo |
| Madrid | El Manzanares, con el Palacio Real, la Almudena y el Campo del Moro en lo alto, la ermita de la Virgen del Puerto, San Francisco el Grande, los puentes del Rey, de Segovia, de San Isidro y de Toledo, la pasarela de Arganzuela y el Vicente Calderón antes del derribo; el atajo pasa por la M-30 inundada, bajo la tribuna |

![Nerja](data/portada_nerja.webp)
![Sevilla](data/portada_sevilla.webp)
![Málaga](data/portada_malaga.webp)
![Punta Umbría](data/portada_umbria.webp)
![Burriana](data/portada_burriana.webp)

![Santander](data/portada_santander.webp)

![San Sebastián](data/portada_donostia.webp)

![Ría de Vigo](data/portada_vigo.webp)

![Ría de Bilbao](data/portada_bilbao.webp)

![Madrid](data/portada_madrid.webp)

En la ría de Vigo hay cinco kilómetros entre A Guía y Rande: el circuito junta los dos trozos reales, a tres cuartos de su tamaño en planta, y acerca las Cíes para que se vean bien en el horizonte.

En Bilbao pasa algo parecido: el Puente Colgante está a diez kilómetros del Guggenheim. El mapa une el centro y Portugalete a cuatro quintos de su tamaño en planta, con las alturas reales, y ensancha la ría para que quepan los dos sentidos del circuito. El puente de Deusto está entreabierto, aunque el de verdad ya no se abre.

En Madrid, el Manzanares es bastante más ancho que el de verdad, para que quepan seis motos en cada sentido, y va lleno. La planta está a unas tres cuartas partes de su tamaño, con las alturas reales; el Palacio y la Almudena quedan algo más cerca del río. El Calderón está como en 2011, sin escudos ni publicidad.

El relieve, la costa, las calles y los edificios salen de datos públicos. Los monumentos están modelados a mano y simplificados, y el fondo del agua es inventado: no sirve para navegar. En Punta Umbría, el tramo final del espigón mide la mitad de lo real, para que la vuelta no sea eterna, y los chalets están repartidos por las manzanas reales, porque el plano público no los trae. En Burriana, la costa, los espigones, el puerto, las calles y el paseo salen del plano; el relieve de la playa, las casas y la silueta de las sierras son aproximados, y todo el festival (escenarios, público, noria y música) es decorado propio, sin marcas ni relación con ningún festival.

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
| S + giro | Derrapar |
| Espacio | Truco en el aire |
| S en el aire | Levantar el morro |
| C | Cambiar de cámara |
| R | Recolocar la moto |
| G | Contador de FPS |
| H | Ocultar el marcador |
| F | Pantalla completa |
| Esc o P | Pausa |

### En el móvil

| Gesto | Qué hace |
| --- | --- |
| Arrastrar el pulgar izquierdo | girar; la moto acelera sola |
| Freno | frenar; girando a la vez, derrapar; en el aire, levantar el morro |
| Truco | truco en el aire |

Se puede jugar en horizontal o en vertical. En Android va a pantalla completa; en el iPhone, añade la página a la pantalla de inicio. Hacen falta iOS 16.4 o Android con Chrome actualizado.

## El modo Ultra

En un PC con WebGPU, la calidad **Ultra** cambia de motor: el juego deja de dibujar con Three.js y usa uno propio, escrito para este juego (`src/u`). Las calidades Alta y Media, los móviles y los navegadores sin WebGPU siguen con la versión WebGL. Si no se ha elegido calidad, Ultra se estrena solo en gráficas dedicadas recientes.

Three.js se sigue cargando porque la física, las mallas y las matrices del juego usan sus clases como datos; el motor las lee y hace el resto:

- **Mar:** el oleaje pequeño sale de tres espectros completos pasados a relieve por transformada de Fourier en la gráfica. Las 14 olas grandes son las mismas que nota la física.
- **Espuma y estela:** dibujo de encaje igualado (con cobertura *c* tapa justo *c* de la superficie), burbujas hundidas que tiñen el agua de turquesa y rompiente en la orilla.
- **Gotas:** hasta 196.000 a la vez, calculadas en la gráfica; nacen agrupadas en hilos sobre las láminas que levanta el casco.
- **Luz:** sombras de contacto y luz rebotada en pantalla, tres mapas de sombra, reflejo del cielo según la rugosidad, haces de sol en el aire y focos de los escenarios.
- **Personas:** piel que deja pasar la luz, tela mate y pelo con brillo propio.
- **Imagen:** suavizado temporal con reescalado, desenfoque con la velocidad real de cada objeto y color por fase.

Los sombreadores se escriben en GLSL y WGSL en `tools/ultra` y se convierten con `tools/ultra/hazlo.sh`. **Si se cambia un sombreador de la versión WebGL hay que volver a pasarlo**, porque el motor los reconoce por su huella.

## Usuarios y progreso

- Sin cuenta, todo se guarda en el navegador. Con Google, además, en la nube: cada equipo manda lo suyo y la base se queda siempre con lo mejor de cada fase.
- `src/cuenta.js` lleva la sesión (OAuth con PKCE contra Supabase) y la sincronización; `src/usuario.js`, el panel del menú.
- `tools/cuentas/cuentas.sql` tiene las tablas y las funciones. Las tablas están cerradas: solo se llega a ellas por las funciones, y cada una comprueba quién llama. `tools/cuentas/prueba.mjs` las prueba en un Postgres local.
- [`privacidad.html`](privacidad.html) explica qué se guarda y cómo borrarlo, que también se puede hacer desde el propio menú.

## Contador

`src/contador.js` cuenta visitas y partidas sin nombres: usa un número al azar de cada navegador que no se puede unir a un apodo ni a una cuenta. Aparte, y nunca junto a ese número, manda las partidas de cada apodo (fase, modo, si se acaba, puesto y duración), que solo ve el autor. Las dos cosas se pueden desactivar en [`privacidad.html`](privacidad.html).

## Publicación

La web se sirve con GitHub Pages desde la raíz de la rama `main`. Cada cambio que se sube a esa rama se publica solo. No hay paso de compilación, pero antes de subir cambios en `src` hay que ejecutar `python tools/versiones.py` para que los navegadores no mezclen archivos viejos y nuevos.

## Qué hay en cada carpeta

| Ruta | Contenido |
| --- | --- |
| `index.html` | Menú, marcador y estilos |
| `src/game.js` | Bucle del juego, carrera, cámara, espuma y mandos |
| `src/disp.js`, `src/tactil.js` | Detección de teléfonos, sus calidades gráficas y los mandos táctiles |
| `src/vuelo.js` | Vuelo de presentación del circuito antes de la salida |
| `src/crono.js` | Reglas del contrarreloj: puertas, objetos, rachas y medallas |
| `src/boyas.js` | Boyas de las puertas |
| `src/balizas.js` | Corchera, paneles de curva y luces de la puerta siguiente |
| `src/festival.js`, `src/musica.js` | Festival de Burriana: escenarios, pantallas, focos, público, noria, fuegos artificiales y su música sintetizada |
| `src/pista.js` | Barreras y arco del atajo |
| `src/premios.js` | Banderas y globos |
| `src/ranking.js` | Clasificación en línea |
| `src/sim.js` | Física de la moto, choques, daños, trazada y rivales |
| `src/ocean.js` | Océano, estelas y espuma |
| `src/craft.js` | Moto, corredores, ropa y pelo |
| `src/rocion.js` | Agua que levanta cada moto: cortinas del casco, chorro, pantocazos, caídas y espuma |
| `src/fx.js` | Gotas, jirones de lámina, neblina, lluvia y posproceso |
| `src/land.js`, `src/world.js` | Terreno, plantas, recorridos y datos de cada prueba y lugar |
| `src/ciudad.js` | Edificios, muelles y palmeras de los lugares reales, con materiales fotografiados y módulos de fachada |
| `src/arboles.js` | Árboles de cerca: tronco y racimos de hojas en 3D |
| `src/balcon.js` | El Balcón de Europa: plaza, mirador, pabellón acristalado, arcos, hotel y paseo al pie |
| `src/gente.js` | Gente de la playa y del paseo: esqueletos en textura, tres niveles de detalle y sombras |
| `src/monumentos.js` | Balcón de Europa, puente de Triana, Torre del Oro, Farola y demás |
| `src/model.js` | Mallas en binario (generado, no se edita a mano) |
| `data` | Texturas, terreno y cielos |
| `src/u/motor.js` | Motor Ultra: texturas, mallas, materiales y tuberías sobre WebGPU |
| `src/u/ultra.js` | Motor Ultra: pases de cada cuadro, mar, estelas, gotas, cielo y revelado |
| `src/u/wgsl.js` | Sombreadores del motor Ultra (generado con `tools/ultra`, no se edita a mano) |
| `lib` | three.js y tipografía |
| `tools/playa` | Gente de la playa: cuerpos, cabezas, movimientos capturados, niveles de detalle y texturas |
| `tools/personas` | Preparación de las personas de Microsoft Rocketbox: postura, gestos, ropa y texturas |
| `tools/corredores` | Generadores de la moto, la ropa y el pelo (Python, Blender y C) |
| `tools/mundo` | Generadores del terreno, las rocas y las plantas |
| `src/costa.js` | Costa de una sola pieza: acantilados y rocas fundidos en una malla cerrada, con tres niveles de detalle |
| `src/norte.js` | Monumentos, paseos, playas y barcos de Santander y San Sebastián |
| `src/vigo.js` | Puente de Rande, ermita de A Guía, bateas, marina, astilleros y puerto de la ría de Vigo |
| `src/bilbao.js` | Zubizuri, torres Isozaki, La Salve, museo Guggenheim, torre Iberdrola, puentes de Deusto y Euskalduna, palacio Euskalduna, San Mamés, grúa Carola, naves de Zorrozaurre, Puente Colgante, gabarras y tráfico de Bilbao |
| `src/madrid.js` | Puentes y presas del Manzanares, Vicente Calderón, Palacio Real, Almudena, San Francisco el Grande, ermita de la Virgen del Puerto y pasarelas de Madrid Río |
| `src/ritmo.js` | En ordenador: cuadros a intervalos iguales de la pantalla y resolución interna según lo que tarda la gráfica. Se prueba con `tools/pruebas/ritmo.mjs` |
| `src/noche.js` | Mapa de luz de las farolas y motas de luz: farolas, ventanas lejanas, coches y pilotos |
| `tools/lugares` | Generadores de Nerja, Sevilla, Málaga, Punta Umbría, Santander, San Sebastián, la ría de Vigo y la ría de Bilbao a partir de OpenStreetMap y del modelo de elevaciones del IGN |
| `tools/burriana` | Generador de Burriana a partir del plano de OpenStreetMap, su cielo y el público del festival |
| `tools/lugares/tx` | Preparación de los materiales de fachadas y suelos, las ventanas y puertas, y los árboles de cerca |
| `tools/movil` | Copias reducidas de las texturas para teléfonos (`data/m`) |
| `tools/pruebas` | Pruebas de física y capturas |

La clasificación se guarda en Supabase. La clave que aparece en `src/ranking.js` es pública y solo permite dos cosas: leer la lista y enviar una marca, que la base de datos comprueba antes de aceptar. Los circuitos están en `PRUEBA`, en `src/world.js`, y su `id` es la fila que usa la clasificación. Si cambias el recorrido, los segundos de salida o las puertas de uno, dale un `id` nuevo y añade su fila a la tabla `ct_pruebas` de la base de datos.

Los generadores de `tools` se incluyen como referencia. Tienen rutas fijas del equipo donde se crearon y necesitan los originales de Poly Haven, ambientCG, Microsoft Rocketbox, MakeHuman, OpenStreetMap y el IGN, que no están en el repositorio.

## Derechos

© 2026 laure91games. Todos los derechos reservados. El código está a la vista, pero no es software libre: sin permiso por escrito no se puede publicar una copia ni usar partes del juego en otro proyecto. El material de terceros sigue con su propia licencia. Lee el aviso completo en [`LICENSE`](LICENSE).

## Créditos

Mapas de Nerja, Sevilla, Málaga, Punta Umbría, Burriana, Santander, San Sebastián, la ría de Vigo y la ría de Bilbao: © colaboradores de [OpenStreetMap](https://www.openstreetmap.org/copyright), licencia ODbL. Elevaciones: MDT05 y MDT25 CC BY 4.0 [scne.es](https://www.scne.es), Instituto Geográfico Nacional. La costa de Nerja (arena, peñascos y vegetación) está digitalizada sobre la ortofoto PNOA CC BY 4.0 scne.es, y el color del suelo de Nerja, Santander, San Sebastián y la ría de Vigo es una versión tratada de esa misma ortofoto.

En Madrid, los edificios y sus alturas son de la cartografía del Ayuntamiento de Madrid y el suelo sale de la ortofoto PNOA. Los demás recursos de terceros y sus licencias están en [`CREDITOS.txt`](CREDITOS.txt).
