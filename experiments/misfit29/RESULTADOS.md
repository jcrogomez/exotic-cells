# MISFIT-29 · lector 2 unido a la matriz XC-20: el macro extraído entero · resultados

Prerregistro: [`MISFIT-29`](../../cells/preregistros/MISFIT-29_2026-11-29_lector2_con_matriz.md), sellado y subido antes
de correr, con una enmienda sellada antes de su corrida. ngspice 44.2, PDK 8afc8346. Veredictos tal como salen del
análisis sellado, subidos antes de diagnosticar: parte física `8ee3b40` y `ddb6b84`, parte eléctrica
[`m29.txt`](m29.txt) (commit `33bdb29`). Diagnóstico posterior (exploratorio): [`diag/`](diag/).

## Lo aburrido primero

- **Una predicción falsa, mía (D2):** predije que el LVS vería una masa cortada. No la ve: Magic une todas las masas por
  el sustrato. Es el punto ciego S2 de [MISFIT-04](../misfit04/RESULTADOS.md), que no usé al predecir. El veredicto se
  queda falso; la comprobación que lo sustituye (M1 a M3) se escribió después de verlo y vale como enmienda, no como
  primera pasada.
- **El control es MISFIT-28, que es una segunda pasada.** Las diferencias de carga que se dan aquí son contra esos logs.
- **El macro tiene 7 puestos, no 64.** La carga de 64 puestos sobre el nodo solo está probada en esquema
  ([noche del 26](../noche_1126/RESULTADOS.md)).
- Simulación sin ruido, una colocación, extracción de Magic solo de capacidades (sin resistencia de pistas), cerrojo
  arrancado con `.ic`. Los diodos extraídos se reescriben a mano (área y el diodo del pozo), como en MISFIT-16.
- **Humo declarado:** un deck (`humo/`, rango alto, tt 27, 2 µA, corriente que no está en la tanda) se corrió antes de
  sellar para comprobar que el generador producía un deck que simula. Vi que oscilaba; no cuenta como prueba.
- **Corrección a algo que dije:** el paso máximo del rango alto no es más fino que el que falló en MISFIT-28 sino más
  grueso, cerca de 1/50 del periodo. Por eso entró D9, que nunca se había hecho.

## Qué es el macro

`reader2_macro` = `reader2_unit` (bloque digital + `reader2fe`, MISFIT-28) encima de la matriz `xc20w` de 7 puestos
(MISFIT-16), **46,92 × 64,24 µm**. El nodo `x` baja en metal 2 hasta el raíl de la matriz y queda interno; la masa de
la matriz sube por una pila de vías a una tira de `VGND`. Pines: `VGND`, `VPWR`, `en`, `pre`, `src[1:0]`, `xa`, `xb`,
`SEL0..6`. Generador y guiones en [`instrument/reader2/macro/`](../../instrument/reader2/macro/). Extracción plana:
1281 dispositivos y 3889 condensadores ([`ext/r2mflat.pex.spice`](ext/r2mflat.pex.spice)).

## Veredictos

Tanda **válida**: 66 de 66 decks en `salida 0`; el testigo D8 se vio.

| # | Predicción | Veredicto |
|---|---|---|
| D1 | Macro con 0 violaciones y LVS coincidente | **cumplida** |
| D2 | Mutantes sin `x` y sin masa: LVS distinto | **FALSA**: sin `x` se detecta; sin masa, el LVS coincide |
| D3 | Dos líneas de selección cruzadas: el LVS lo marca | **cumplida** (falla el emparejado de pines) |
| D4 | 48 decks sanos y regulares, contador en 24, 24 lecturas dentro de ±3 % | **cumplida**: 48, 48, 24 y 24; errores entre −1,33 y +1,19 % |
| D5 | Puesto 6 frente a puesto 0: mismo periodo (1,0 % bajo, 0,5 % alto) | **cumplida**, 8 de 8: entre −0,24 y +0,09 % |
| D6 | 3,16 nA en un puesto sin seleccionar: ningún flanco | **cumplida**, 4 de 4 |
| D7 | Q frente a MISFIT-28: alto +0,1..+2,5 %, bajo ±1,0 % | **cumplida**: alto +0,33..+0,36 %, bajo −0,06..+0,12 % |
| D8 (testigo) | +2 fF en el nodo: Q alto +0,7..+1,6 % | **cumplida**: +1,10 y +1,03 % |
| D9 | Rango alto con paso tres veces menor: periodo dentro de 0,1 % | **cumplida**: −0,020 a +0,085 % |
| M1 | Copia sin tomas de sustrato propias: LVS coincide | **cumplida** |
| M2 | Masa de la matriz cortada, en esa copia: LVS distinto | **cumplida** |
| M3 | Masa de la parte analógica cortada, en esa copia: LVS distinto | **cumplida** |

**Regla aplicada:** se cumplen D1, D4, D5, D6 y M1 a M3 → **se adopta el macro** como forma del lector 2 con sus puestos.

## Lo que se ve

- **Unir la matriz por layout cuesta poco.** La carga por ciclo sube +0,33 a +0,36 % en rango alto frente a la unidad
  de MISFIT-28 con la matriz colgada en esquema; por el testigo (+2 fF ↔ +1,0..+1,1 %) eso equivale a unos 0,6 a 0,7 fF de
  bajada y vías. En rango bajo no se distingue (±0,12 %).
- **La calibración no cambia:** las 24 lecturas fuera de muestra quedan en el mismo margen que en MISFIT-28
  (−1,29..+1,23 % allí, −1,33..+1,19 % aquí). El peor punto vuelve a ser ss 85.
- **La posición del puesto no importa** a este nivel: el más lejano difiere del primero como mucho 0,24 %, del orden de
  la dispersión entre intervalos de un mismo deck.
- **D9 se cumple por poco en una esquina** (ss 85, +0,085 % con tope 0,1 %), igual que E0 en MISFIT-28. Los periodos
  valen a ese nivel, no mejor.

## Diagnóstico posterior (exploratorio, no cambia veredictos)

D6 solo cuenta flancos, y no hubo. Pero a ff 85 el nodo bajó de 1,800 a 1,655 V en los 0,78 ms del deck; en las otras
tres esquinas no bajó de 1,799 V. Tres decks en `diag/`:

- El mismo deck **sin** la fuente en el puesto: el nodo baja a 1,743 V. Así que 57 de los 145 mV son la fuga propia del
  lector y la matriz en caliente, ya conocida (en MISFIT-28 el deck sin corriente a ff 85 baja a 1,28 V en 20 ms sin
  llegar a disparar).
- Con la fuente y guardando la isla: la isla sube a 2,14 V y acaba en 1,93 V, 0,28 V por encima del nodo. La fuente
  ideal empuja la isla hasta que el diodo conduce hacia el nodo; lo que el nodo pierde de más (88 mV) es lo que se
  escapa por el interruptor abierto con esa tensión encima.
- **Conjetura, no medida:** con ~80 fF de nodo (Q de rango bajo sobre ~1 V), 88 mV en 0,78 ms son del orden de 10 pA de
  3160 pA. El número depende de una capacidad que no he medido aquí.

Lectura: el deck es más duro que el uso real (una celda de verdad no empuja su isla por encima del nodo), y aun así el
puesto sin seleccionar deja pasar una fracción pequeña. No sustituye a la regla que ya existe: el cero se mide con
todos los puestos abiertos, en la misma sesión.

## Observado, demostrado, conjetura

- **Observado (simulación con parásitos de capacidad):** todo lo de la tabla.
- **Demostrado:** nada en silicio. Que la masa del macro es continua lo sostiene M1 a M3 con sus dos mutantes, dentro
  de lo que el LVS de Magic sobre una copia sin tomas puede ver.
- **Conjetura:** la equivalencia en fF de la bajada del nodo; los 10 pA del puesto sin seleccionar.

## Fallos míos en esta ronda

- D2 predicha sin mirar el punto ciego ya anotado.
- De rebote: la masa de `reader2fe` no tuvo mutante en MISFIT-27 ni en MISFIT-28. Ahora lo tiene (M3).
- El campo `pins:` del resumen de `lvs.sh` sale vacío (el recuento está roto); es cosmético, el veredicto se lee de
  «Final result».
- Los decks se corrieron en orden alfabético, no en el que escribí en la orden; no afecta a nada.

## Qué explicación aburrida no descarté

Que el acuerdo con MISFIT-28 sea alto porque las dos tandas comparten casi todo: mismo netlist de la unidad, mismos
modelos, mismo simulador y los mismos diodos reescritos a mano. Lo que esta tanda añade de verdad es el dibujo de la
unión (bajada de `x`, masa, selección) y su extracción. Tampoco hay resistencia de pistas ni ruido.

## Qué no decide

64 puestos por layout; ruido; arranque sin `.ic`; alimentación distinta de 1,8 V con parásitos; reglas en KLayout para
el macro; la integración con el núcleo; las corrientes de calibración en el chip.

Los tres decks de `diag/` son `ais/bajo_ff85_oos_3.1623e-09/lec.sp` con una edición cada uno: `ais_ff85_isla` añade
medidas de la isla (fallan: el deck no guardaba ese nodo; el log se conserva), `ais_ff85_isla2` además guarda el nodo
`k_a_2632_248_`, y `ais_ff85_sin_fuente` pone la fuente `Ij` a 0.
