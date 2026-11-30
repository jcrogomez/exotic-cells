# MISFIT-35 · dos huecos baratos de la tesela: simulación de puertas del núcleo colocado y reglas en KLayout · prerregistro

Estado: **congelado antes de la primera corrida** (esta vez no hay pasada de desarrollo: los guiones no se han
ejecutado). Icarus con cocotb, KLayout de `hpretl/iic-osic-tools:2025.07`, PDK 8afc8346. Nada es silicio.

## Preguntas

1. El núcleo colocado en [MISFIT-34](../../experiments/misfit34/RESULTADOS.md) (su netlist de puertas, no el RTL)
   ¿pasa las pruebas del lector 2 en el segundo puesto y del registro de asiento?
2. La unidad del lector 2, su macro y la tesela ¿pasan las reglas en KLayout, además de en Magic? Estaba pendiente
   desde MISFIT-28.

## Qué se corre (`experiments/misfit35/corre.sh`)

1. **Puertas** (`instrument/misfit35/run_gl.sh`): el netlist `misfit33_core.nl.v` de la corrida de MISFIT-34, con los
   modelos funcionales de las celdas del PDK y retardo unidad, el envoltorio del lector 2 y su lazo de modelo.
   Pruebas: `test_reader2.py` de MISFIT-33 sin cambios (3) y `test_gl.py` (3: registro de asiento, mapa viejo,
   escritura ignorada en ocupado, sin mirar dentro del bloque). Mutante: dos líneas de asiento cambiadas en el banco.
2. **KLayout** (`instrument/misfit35/klayout.sh`): el deck de fabricación (`sky130A_mr.drc`, frente, fondo y rejilla)
   y el deck completo con sus reglas de frente activadas, como hace `generator/run.sh`, sobre `reader2_unit`,
   `reader2_macro` (los GDS de MISFIT-29) y `tt_um_misfit34`.

## Lo que ya se sabe (no es a ciegas)

- Las mismas pruebas pasan en RTL (MISFIT-33).
- El precheck de MISFIT-34 ya pasó sus comprobaciones de KLayout sobre la tesela (frente, fondo, rejilla), con otra
  versión del deck y de KLayout. V3 en la tesela es casi una repetición.
- Las matrices generadas pasan los dos decks con 0 (MISFIT-11). Los dos decks nunca se han pasado sobre un bloque con
  celdas estándar en este repo: **V4 es una apuesta sin base**; el deck completo puede marcar cosas dentro de las
  celdas de librería.

## Puntos ciegos declarados

- Retardo unidad y modelos funcionales: no hay tiempos reales (sin SDF). Una carrera o una violación de tiempos no se
  vería aquí; eso lo cubre el análisis estático del flujo (0 violaciones en MISFIT-34).
- El lazo del lector 2 es un modelo; nada eléctrico.

## Predicciones

| # | Predicción |
|---|---|
| V1 | Netlist de puertas: 6 de 6. La doy al 80 %: el RTL pasa, pero una simulación de puertas puede tropezar con valores indefinidos al arrancar |
| V2 | Con el mutante falla al menos una prueba |
| V3 | Deck de fabricación: 0 en unidad, macro y tesela |
| V4 | Apuesta sin base (50 %): deck completo con frente activado, 0 en los tres |

## Reglas

- **V1 falsa:** se mira qué prueba falla antes de tocar nada; si es un indefinido de arranque del banco y no del
  bloque, se documenta y se corrige el banco con enmienda. Si es del bloque, la tesela de MISFIT-34 queda en duda.
- **V3 falsa:** hay una regla que Magic no ve; se localiza y se dice en qué celda.
- **V4 falsa:** se cuenta por categoría y por celda. Violaciones dentro de celdas de librería sin tocar no son del
  diseño, pero se listan; las que caigan en dibujo propio sí cuentan.
- **Corrida inválida si** falta el resultado de las pruebas o algún informe de KLayout.
- Sin tope programado: son corridas de minutos; si alguna pasa de 30 min la corto a mano y lo digo.

## Incertidumbre, separada

- **Epistémica:** sin tiempos reales; sin simulación con los macros de verdad.
- **De cálculo:** una colocación.

## Qué no decide

Nada del calibrador, que es lo siguiente; ni acoplos, ni ruido.

## Enmienda 1 (2026-11-30, tras la primera corrida; el texto de arriba no se toca)

**Qué pasó.** La primera corrida (commit siguiente al sellado, tal como salió) dio V1 y V2 cumplidas y la parte de
KLayout **inválida**: los dos decks corrieron enteros pero no pudieron escribir su informe (`Unable to open file:
/mr.lyrdb (errno=13)`). Mi guion daba la ruta del informe relativa y KLayout la resuelve junto al GDS de entrada, que
estaba montado solo para lectura. No he visto ningún recuento de violaciones: los logs no lo imprimen.

**Qué cambia.** Solo `instrument/misfit35/klayout.sh`: la ruta del informe pasa a ser absoluta (`/work/…`). Mismos
decks, mismos GDS, mismas predicciones V3 y V4, mismas reglas. Las pruebas de puertas no se repiten: valen las de la
primera corrida. Los informes vacíos de la primera corrida se conservan como `kl_*_p1/`.
