# MISFIT-35 · simulación de puertas del núcleo colocado y reglas en KLayout · resultados

Prerregistro: [`MISFIT-35`](../../cells/preregistros/MISFIT-35_2026-11-30_puertas_y_klayout.md), sellado antes de la
primera corrida (`bf379d2`), con una enmienda sellada antes de repetir la parte de KLayout (`402c071`). Veredictos tal
como salieron: primera corrida [`m35_p1.txt`](m35_p1.txt), enmienda [`m35.txt`](m35.txt).

## Lo aburrido primero

- **La primera corrida dejó la parte de KLayout inválida por un fallo de mi guion** (ruta del informe relativa; KLayout
  no pudo escribirlo). Enmienda 1: solo cambia esa ruta. No vi ningún recuento antes de enmendar. Es el precio de no
  hacer pasada de desarrollo: a cambio, las cuatro predicciones fueron a ciegas.
- **Simulación de puertas sin tiempos reales:** modelos funcionales y retardo unidad. Dice que el bloque colocado
  hace lo que el RTL; no dice nada de carreras ni de márgenes, que cubre el análisis estático del flujo.
- **Un cero de KLayout no tiene testigo aquí:** no pasé por los decks un dibujo con una violación conocida. Los decks
  sí procesaron geometría (729 operaciones con polígonos en el log de la tesela).
- La tesela es la de MISFIT-34; el calibrador aún no está en ella.

## Veredictos

| # | Predicción | Veredicto |
|---|---|---|
| V1 | Netlist de puertas del núcleo colocado: 6 de 6 (la di al 80 %) | **cumplida** |
| V2 | Con dos líneas de asiento cambiadas falla al menos una prueba | **cumplida**: falla la de las líneas de asiento |
| V3 | Deck de fabricación de KLayout: 0 en unidad, macro y tesela | **cumplida**: 0 / 0 / 0 |
| V4 | Apuesta sin base (50 %): deck completo con frente activado, 0 en los tres | **cumplida**: 0 / 0 / 0 |

## Lectura

- El hueco que dejó MISFIT-34 queda cerrado en lo funcional: el bloque colocado lee el lector 2 en sus tres rangos y
  maneja el registro de asiento como el RTL.
- La unidad del lector 2, su macro y la tesela pasan los dos decks de KLayout además de Magic. Estaba pendiente desde
  MISFIT-28.

## Qué explicación aburrida no descarté

Que el deck completo no esté mirando algo por cómo se le pasa la celda superior. Lo descartaría un mutante con una
violación conocida pasado por el mismo guion; no lo hice.

## Qué no decide

Tiempos reales del bloque con retardos extraídos; nada del calibrador.
