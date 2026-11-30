# MISFIT-31 · el calibrador dibujado: dos puestos de condensador conmutado, extraídos · resultados

Prerregistro: [`MISFIT-31`](../../cells/preregistros/MISFIT-31_2026-11-29_calibrador_dibujado.md), sellado y subido antes
de correr (`d1fd0e4`). ngspice 44.2, PDK 8afc8346. Veredictos tal como salen del análisis sellado, subidos antes de
diagnosticar: parte física [`fisico.txt`](fisico.txt) (`382a0b0`), tanda [`m31.txt`](m31.txt) (`f11df69`). La sección
«Lectura» es posterior y no usa corridas nuevas.

## Lo aburrido primero

- **Tres predicciones falsas, las tres mías.** Dos dicen algo del circuito (G2 en el puesto fino en caliente, G5); la
  tercera (G6) falla por 0,003 puntos y hacia el lado bueno: predije más fuga de la que hay.
- **P1, P3 y G4 no eran a ciegas** (exploración de dibujo y humo, declarados en el prerregistro).
- **Las fases siguen siendo ideales** y el calibrador cuelga del macro por el nombre del nodo, sin cable ni LVS del
  conjunto. La masa de esta celda no tiene todavía su mutante de corte.
- Extracción de Magic solo de capacidades; sin ruido, sin desajuste, una colocación.
- La tanda tardó 3 h 45 min; yo había dicho una o dos horas.

## Qué se dibujó

Tipo `calseat` del generador (`generator/matrix.py`, tabla `generator/tables/r2cal.json`), celda `r2cal` de
18,4 × 11,6 µm con dos puestos: `FINE` (sin placa) y `COARSE` (placa de polisilicio de 3,2 × 1,85 µm bajo una placa de li
a masa). Tres pines de fase por puesto, raíles `X`, `VDD`, `GND`. Capacidad de cableado isla–masa extraída: 0,163 fF y
2,054 fF.

## Veredictos

Tanda **válida**: 28 de 28 decks en `salida 0`; el puesto con placa da 2,6 a 2,8 veces la carga del otro (testigo visto).

| # | Predicción | Veredicto |
|---|---|---|
| P1 | 0 violaciones en Magic y en los dos decks de KLayout, LVS coincide | **cumplida** |
| P2 | Dos referencias alteradas: el LVS no coincide | **cumplida** (las dos fallan en el emparejado de pines) |
| P3 | Cableado isla–masa 0,10..0,25 y 1,85..2,25 fF | **cumplida**: 0,163 y 2,054 fF |
| G1 | 24 decks sanos, regulares, contador en su flanco | **cumplida** |
| G2 | q igual en tres frecuencias dentro de ±3 %, 8 de 8 | **FALSA**: 7 de 8; puesto fino a ff 85: 4,45 % (el grueso ahí: 2,12 %) |
| G3 | Grueso dibujado: 1,00..1,20 veces el esquema | **cumplida**: 1,10 a 1,15 |
| G4 | Fino a tt 27: 0,8..1,6 fC | **cumplida**: 1,270 fC |
| G5 | Razón grueso / fino: menos de 5 % entre esquinas | **FALSA**: 2,56 a 2,77 (8 %) |
| G6 | Parados: ±0,5 % en tres esquinas; ff 85 entre −1,5 y −0,5 % | **FALSA**: ff 85 da −0,497 % (las otras: +0,21 / +0,06 / +0,22 %) |

**Regla aplicada:** P1, P2 y G1 se cumplen; G2 falla solo en el puesto fino → **se adopta `r2cal` con el puesto grueso
como calibrador; el fino queda como experimental.** G6 no falla por arriba, así que no bloquea la unión con el macro.

## Lectura

- **El dibujo se parece al esquema:** el puesto grueso da 3,16 a 3,76 fC por paquete, un 10 a 15 % más que el
  condensador ideal de MISFIT-30, que es lo que añaden los acoplos de la isla al nodo, al pozo y a las puertas. La
  linealidad es la misma: 0,25 a 0,60 % en tres esquinas.
- **El puesto fino hace lo que se buscaba fuera del caso caliente:** 63 a 78 paquetes por ciclo en vez de 24 a 28, y
  0,09 a 0,20 % entre frecuencias en tres esquinas.
- **A ff 85 y 195 kHz los dos puestos se desvían** (grueso +3,6 %, fino +7 % respecto a 50 MHz). En corriente
  equivalente son del orden de 17 a 24 pA de más, la misma magnitud en los dos puestos. Va por tiempo, no por paquete:
  es fuga, y pesa más cuanto menor es el paquete. **Sin atribuir:** no sé si es del calibrador o del error de la propia
  calibración ideal de MISFIT-29 en esa esquina (su ajuste da una fuga de signo contrario a las demás).
- **Corrección a MISFIT-30:** allí conjeturé que el calibrador parado fugaba unos 14 pA a ff 85. Con dos puestos
  parados el efecto es casi el mismo (−0,50 % frente a −0,44 %), no el doble. La conjetura no se sostiene tal como la
  escribí; lo que hay es un desvío de ese tamaño a ff 85 siempre que hay calibrador, sin causa asignada.
- **La razón entre puestos no vale como vigilancia fina:** cambia un 8 % entre esquinas, porque el puesto fino es casi
  todo unión y el grueso casi todo placa. Sí distingue una placa ausente (la razón sería cercana a 1).
- **Con el calibrador dibujado el lazo ya no se engancha siempre a enteros** (T × f = 24,6; 24,7; 24,8 a tt 27), así
  que el promedio sobre varios ciclos resuelve por debajo de un paquete en la mayoría de los casos; aún hay decks
  enganchados (ff 85, 195 kHz: 24,000).

## Observado, demostrado, conjetura

- **Observado (simulación con parásitos de capacidad):** la tabla.
- **Demostrado:** nada en silicio.
- **Conjetura:** que el exceso sobre el esquema venga de los acoplos de la isla; el origen del desvío a ff 85.

## Fallos míos en esta ronda

- G5: predije que dos condensadores de naturaleza distinta seguirían la esquina igual; lo había puesto en duda yo mismo
  en el prerregistro y aun así fijé 5 %.
- G6: doblé la fuga de MISFIT-30 sin haber comprobado que fuera del calibrador.
- Tiempo de tanda mal estimado por segunda vez en el día.

## Qué explicación aburrida no descarté

Que el desvío a ff 85 sea del control y no del calibrador: toda carga por paquete de este informe pasa por la
calibración con fuente ideal de MISFIT-29, y en esa esquina no tengo una segunda medida que la respalde.

## Qué no decide

El generador de fases en celdas; la unión física con el macro y su masa; el rango alto por encima de 200 nA; ruido y
desajuste.

## Corrección posterior (2026-11-30, al unir `r2cal` al macro en MISFIT-36)

El tamaño de `r2cal` que di arriba está mal: leí la caja de Magic (`BBOX -36 -640 1808 524`, en unidades de 5 nm) como
si fueran centésimas de micra. **La celda mide 9,22 × 5,82 µm**, no 18,4 × 11,6. Ningún veredicto dependía de ese
número.
