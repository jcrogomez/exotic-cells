# MISFIT-28 · lector 2 con histéresis, unidad extraída · resultados

Prerregistro: [`MISFIT-28`](../../cells/preregistros/MISFIT-28_2026-11-28_lector2_histeresis.md), sellado y subido antes
de la tanda, con dos enmiendas selladas antes de sus corridas. ngspice 44.2, PDK 8afc8346. Veredictos tal como salen del
análisis sellado, subidos antes de diagnosticar: primera pasada [`m28.txt`](m28.txt) (commit `da96690`), enmienda 1
[`m28e.txt`](m28e.txt) (commit `dd03517`). Diagnóstico (exploratorio): [`diag/diag.txt`](diag/diag.txt),
[`diag/testigos_paso.txt`](diag/testigos_paso.txt).

## Lo aburrido primero

- **La primera pasada dio dos predicciones falsas, y el fallo era del simulador.** Queda escrito abajo y sus veredictos
  no se tocan. El resultado que se usa es el de la enmienda 1, que es una segunda pasada: vale menos que una primera.
- **El paso de la enmienda (0,1 µs) lo elegí después de ver que el deck que fallaba pasaba con él.** Lo que cuenta como
  prueba son los otros 59 decks, que no se habían corrido con ese paso, y el control de convergencia E0.
- **E0 se cumple por poco:** la mayor diferencia de periodo entre paso 0,1 µs y 0,03 µs es 0,097 %, con el tope en
  0,1 %. Es del orden de la dispersión entre intervalos de un mismo deck (0,1–0,3 %). Los periodos de esta tanda valen
  a ese nivel, no mejor.
- **Tres decks de 31,6 pA llegaron al tope de 4 h** que yo había calculado mal. Enmienda 2, solo del tope: se repitieron
  sin cambios; los logs cortados se conservan (`lec_tope14400.log`). El guion que debía relanzarlos solo falló en dos
  de los tres (leía mal el final del log) y los lancé a mano con la misma regla.
- Simulación sin ruido, una colocación, extracción de Magic solo de capacidades, cerrojo arrancado con `.ic`.
- Rango alto, sin corriente, ritmo máximo, testigos y parte física se leen de la primera pasada; no se repitieron.

## Qué cambia en el circuito

`reader2_loop.v`, versión 2: la segunda etapa del comparador pasa de `inv_1` a `inv_4` y un `inv_1` devuelve la salida
de la tercera sobre la de la segunda. Dos celdas empujan el mismo nodo (`c2`), a propósito. Para que el flujo lo deje
pasar, la comprobación de síntesis baja a aviso en todo el bloque (`ERROR_ON_SYNTH_CHECKS: false`); se compensa
comprobando que el único nodo con dos conductores es `c2` (C10).

## Primera pasada (paso máximo 1 µs en rango bajo): veredictos como salieron

C2, C3, C5 a C11 cumplidas. **C1 falsa** (63 de 64) y **C4 falsa** (39 de 40) por el mismo deck: rango bajo, ff −40,
316 pA: 13 flancos buenos, el 14 cruza 0,3 V y no 0,9 V, y no hay más. Por la regla escrita, con eso el lazo no se
adoptaba.

**Diagnóstico.** El deck repetido guardando ondas reproduce el paro. En el flanco 14, ngspice acepta un paso entero de
1 µs sobre el disparo: en un solo punto q y qb pasan de 0 / 1,8 V a 0,725 / 0,725 V y el nodo sube 32 mV, sin que q haya
pasado nunca de 0,725 V. Es el equilibrio inestable del cerrojo, alcanzado por un salto que el circuito no puede dar en
tiempo continuo. El mismo deck con paso máximo 0,1 µs da 26 flancos completos y acaba la cuenta.

## Enmienda 1 (rango bajo con paso máximo ≤ 0,1 µs): resultado

Tanda **válida**: los 90 decks en `salida 0` y los dos testigos marcados.

| # | Predicción | Veredicto |
|---|---|---|
| C1 | 64 decks: 18 flancos a tres alturas, ningún pulso a medias | **cumplida**, 64 de 64 |
| C2 | Cada intervalo dentro de ±3 % de su media | **cumplida**: entre −1,0 y +0,7 % |
| C3 | 24 fuera de muestra dentro de ±3 % | **cumplida**: entre −1,29 y +1,23 % |
| C4 | Contador, 40 decks de rango bajo | **cumplida**, 40 de 40 |
| C5 | Desajuste, 10 chips × 2 corrientes | **cumplida**, 20 de 20 |
| C6 | Sin corriente a ff 85, ningún flanco | **cumplida** |
| C7 | `xa` tras el flanco 256 a 10 µA | **cumplida** a tt 27 (24,9 ns) y ss 85 (26,7 ns) |
| C8 | Testigos: la medida ve los fallos de MISFIT-26 | **cumplida** |
| C9 | Q dentro de ±10 % del bloque de MISFIT-26 | **cumplida**: −1,1 a +1,1 % |
| C10 | Cierre físico, lazo intacto, tres mutantes, doble conductor solo en `c2` | **cumplida** |
| C11 | Reposo: q ≤ 0,2 V antes de `en` | **cumplida**, 64 de 64 |
| E0 | Periodo igual a paso 0,03 µs dentro de 0,1 %, cuatro esquinas | **cumplida**: −0,084 a +0,097 % |

- **Observado:** Q de 81,5 a 95,9 fC en rango bajo y de 177,9 a 202,6 fC en rango alto. El nodo baja como mucho a
  0,66–0,80 V. Bloque de 2170 µm² con las 18 celdas del lazo intactas; unidad con 0 violaciones, LVS coincidente.
- **Fuera del rango, por abajo:** a 31,6 pA el oscilador sigue dando 18 flancos limpios en las cuatro esquinas, pero la
  lectura con la calibración del rango se va +11,0 % a ss 85 (fuga de −6,1 pA frente a 31,6 pA). No cuenta en C3; dice
  dónde deja de valer el modelo de tres puntos, no dónde deja de oscilar.
- **Desajuste:** los diez chips oscilan y cuentan bien. El periodo a 100 pA y ff 85 se reparte un 28 % entre los cinco
  chips (1,6 % a ff −40). No rompe nada, porque cada chip se calibra consigo mismo, pero confirma que una lectura sin
  calibrar en el mismo chip no vale.

## Qué queda de MISFIT-26 (exploratorio)

Los dos decks de MISFIT-26 que fallaron (lazo **sin** histéresis) repetidos con paso máximo 0,1 µs:

- El paro a ff −40 y 100 pA **no se reproduce**: 18 flancos. Era el mismo artefacto (acababa en el mismo 0,725 V).
- La cuenta de más a ff 85 y 316 pA **tampoco se reproduce**: `xb` sube en su flanco.
- **Sigue habiendo pulsos a medias:** en los dos decks q cruza 0,3 V más veces de las que cruza 0,9 V y 1,5 V,
  aproximadamente una de más cada dos periodos. Con histéresis, en esos mismos dos puntos, cada flanco sube de 0,3 a
  1,5 V en 0 a 10 ns.

Es decir: de MISFIT-26 se sostiene que el lazo sin histéresis entrega niveles intermedios con rampas lentas; no se
sostiene que el oscilador se pare ni que el contador cuente de más, que dependían del paso. No guardé ondas de estas dos
repeticiones, así que la forma de esos pulsos a medias no está vista. Corregido en MISFIT-26.

## Decisión, por la regla de la enmienda 1

C1 a C8, C10 y E0 cumplidas: **se adopta el lazo v2 y esta unidad como lector 2.**

Lo que revertiría la decisión: un paro o un pulso a medias con paso fino en cualquier punto nuevo (otra colocación, la
unión con la matriz, alimentación distinta de 1,8 V), o que el arranque sin `.ic` deje el cerrojo en su equilibrio.

## Lo que no descarté

- **Los decks de rango alto usan un paso relativo parecido al que falló** (periodo/700 aproximadamente; el que falló iba a
  periodo/280). Pasaron, y no los repetí con paso más fino. Tampoco MISFIT-24, cuyo rango bajo usó 1 µs.
- Que la histéresis de dos conductores en `c2` aguante con resistencia de cables y con otra alimentación.
- Ruido: un circuito que pasa por un equilibrio inestable no se juzga bien sin él.
- KLayout sobre la unidad; mutante de `prenh` y `prenl` cruzados.
