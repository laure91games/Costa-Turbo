# Costa Turbo

Juego de carreras de motos de agua en 3D para PC. Se juega en el navegador, sin instalar nada.

**Jugar:** <https://laure91games.github.io/Costa-Turbo/>

- Dos vueltas contra cinco rivales, o paseo libre
- Mañana, atardecer o temporal con lluvia
- Olas con física, rampas, trucos, turbo, choques con daños y caídas al agua
- Hombre o mujer, con tres conjuntos de playa cada uno
- Teclado o mando, tres calidades gráficas y contador de FPS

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

La web se sirve con GitHub Pages desde la raíz de la rama `main`. Cada cambio que se sube a esa rama se publica solo. No hay paso de compilación.

## Qué hay en cada carpeta

| Ruta | Contenido |
| --- | --- |
| `index.html` | Menú, marcador y estilos |
| `src/game.js` | Bucle del juego, carrera, cámara, espuma y mandos |
| `src/sim.js` | Física de la moto, choques, daños y rivales |
| `src/ocean.js` | Océano, estelas y espuma |
| `src/craft.js` | Moto, corredores, ropa y pelo |
| `src/fx.js` | Agua pulverizada y posproceso |
| `src/model.js` | Mallas en binario (generado, no se edita a mano) |
| `data` | Texturas, terreno y cielos |
| `lib` | three.js y tipografía |
| `tools/corredores` | Generadores de la moto, los cuerpos, la ropa y el pelo (Python, Blender y C) |
| `tools/mundo` | Generadores del terreno, las rocas y las plantas |
| `tools/pruebas` | Pruebas de física y capturas |

Los generadores de `tools` se incluyen como referencia. Tienen rutas fijas del equipo donde se crearon y necesitan los originales de Poly Haven y MakeHuman, que no están en el repositorio.

## Créditos

Los recursos de terceros y sus licencias están en [`CREDITOS.txt`](CREDITOS.txt).
