# MISFIT-29 · el lector 2 unido a una matriz de puestos: primer macro completo, dibujado y extraído · prerregistro

Estado: **congelado** antes de ejecutar el ensamblado. Todo es dibujo, verificación y modelo (Magic, netgen, ngspice 44.2,
PDK 8afc8346); nada es silicio.

## Pregunta

¿La unidad del lector 2 adoptada en MISFIT-28 y la matriz `xc20w` de MISFIT-16 (7 puestos de XC-20 en pozo n) se
pueden unir en una sola pieza de layout limpia, y esa pieza, extraída entera, lee como leían las dos extraídas por
separado?

Hasta hoy la matriz y el lector se han simulado juntos solo como dos netlists pegados por el nombre del nodo
(MISFIT-17 a 28): sin el cable que los une, sin que una extracción vea la matriz debajo del lector, y sin LVS del
conjunto.

## Qué se hace

1. **Físico** (`instrument/reader2/macro/`, `experiments/misfit29/corre_fisico.sh`): `reader2_macro` = `reader2_unit`
   (la de MISFIT-28, sin tocar) arriba y `xc20w` (la de MISFIT-16, sin tocar) debajo. El nodo baja por metal 2 desde el
   pad X de la parte analógica hasta el riel X de la matriz (8,55 µm de cable nuevo). El riel GND de la matriz sube
   por una pila de vías a la misma tira VGND de metal 4. Las siete líneas de selección quedan como pines en el borde
   inferior. Macro de 46,92 × 64,24 µm. DRC de Magic, LVS contra la referencia, tres mutantes, extracción plana.
2. **Eléctrico** (`experiments/misfit29/`): el macro extraído plano, con las mismas reglas de MISFIT-17 para lo que Magic
   no extrae bien (área de los diodos reescrita a 1,4 µm²; diodo pozo–sustrato añadido a mano con el área del pozo
   dibujado). La corriente del dispositivo se inyecta como fuente ideal entre el nodo y la isla del puesto, como hasta
   ahora: el modelo no tiene túnel.

| Grupo | Decks | Qué es |
|---|---|---|
| `a` | 48 | 4 esquinas × 2 rangos × (3 de calibración + 3 fuera de muestra), puesto 0, como MISFIT-28 |
| `p6` | 8 | puesto 6 (el otro extremo de la matriz) a 316 pA (bajo) y 1 µA (alto), 4 esquinas |
| `ais` | 4 | selección: 3,16 nA inyectados en el puesto 1 **sin seleccionar** (ninguno seleccionado), rango bajo, 4 esquinas |
| `fino` | 4 | convergencia del rango alto: 1 µA, 4 esquinas, paso máximo tres veces menor |
| `tw` | 2 | testigo: +2 fF añadidos al nodo, rango alto, 1 µA, tt 27 y ss 85 |

Paso máximo: rango bajo ≤ 0,1 µs (regla de MISFIT-28); rango alto, el de MISFIT-28. Medida: la de MISFIT-28 (12
cifras, flancos a 0,3 / 0,9 / 1,5 V). Control: los números de MISFIT-28 (`m28e.txt`), mismos decks con las dos piezas
extraídas por separado.

## Explicaciones aburridas y su chequeo

| Explicación | Chequeo |
|---|---|
| El LVS pasa porque no mira lo que añadí | Mutantes: sin la vía del nodo, sin la vía de masa, dos selecciones cruzadas |
| "Lee igual" porque el cable nuevo no llegó a la extracción | D7: la capacidad extraída del nodo tiene que subir; testigo `tw` |
| La medida no distinguiría un cambio de carga pequeño | Testigo `tw`: +2 fF deben verse en la Q del rango alto (D8) |
| Los periodos del rango alto no están convergidos en el paso (duda abierta de MISFIT-28) | Grupo `fino` (D9) |
| El puesto leído es el más cercano al cable | Grupo `p6` (D5) |

## Predicciones

Números de partida, de `m28e.txt`: Q del rango alto 177,9–202,6 fC con el nodo bajando hasta 0,66–0,72 V, es decir una
capacidad efectiva de 160–180 fF. Cable nuevo: 8,55 µm de metal 2 de 0,28 µm más la vía; estimo 0,5–3 fF. En el rango
bajo la precarga entrega un paquete fijo (MISFIT-17) y Q no depende de la capacidad del nodo.

| # | Predicción |
|---|---|
| D1 | Macro con 0 violaciones en Magic `drc(full)` y LVS coincidente, a la primera |
| D2 | Mutantes `noX` y `noGND`: LVS distinto |
| D3 | Mutante `selcruz` (nombres de SEL2 y SEL3 cruzados; son dos puestos idénticos): LVS lo marca (resultado distinto o error de pines). **Confianza baja**: netgen puede emparejar los dos puestos por simetría |
| D4 | Los 48 de `a`: 18 flancos a las tres alturas, ningún pulso a medias, cada intervalo dentro de ±3 %, contador en su flanco (rango bajo), y las 24 fuera de muestra dentro de ±3 % con la calibración del propio macro |
| D5 | Puesto 6 frente a puesto 0, mismo punto: periodo dentro de ±0,5 % (rango alto) y ±1,0 % (rango bajo, por su dispersión de 0,2–0,3 %), 8 de 8 |
| D6 | `ais`: ningún flanco en la ventana del deck, 4 de 4 (la isla sin seleccionar sube hasta devolver la corriente al nodo por su propio diodo) |
| D7 | Q del macro frente a MISFIT-28, misma esquina: rango alto entre +0,1 y +2,5 %; rango bajo dentro de ±1,0 % |
| D8 (testigo) | +2 fF en el nodo: Q del rango alto sube entre +0,7 y +1,6 %, 2 de 2 |
| D9 | Rango alto, paso tres veces menor: periodo dentro de 0,1 %, 4 de 4 |

Corte entre lecturas de D7: si Q alto sube menos de +0,1 %, el cable no está en la extracción o mi capacidad efectiva
está mal; si sube más de +2,5 %, hay un acoplo que no conté (la matriz debajo de la tira de masa, el pozo).

## Reglas

- **El macro se adopta** como primera pieza completa (lector 2 + matriz XC-20) si se cumplen D1, D2, D4, D5 y D6.
- **D3 falsa** no bloquea, pero obliga a otra comprobación del orden de las selecciones (posición de cada pin contra la
  lista de puestos), que se escribe y se prueba con ese mismo mutante antes de dar el macro por verificado.
- **D7 o D8 falsas** no bloquean (la calibración absorbe la carga); se escribe por qué mi cuenta falló.
- **D9 falsa:** los periodos del rango alto de MISFIT-28 y de esta tanda no valen como número hasta repetirlos con el
  paso que converja; una sola enmienda de paso.
- **D4 falsa por paro o pulso a medias:** se guardan ondas del deck y se repite con paso diez veces menor antes de
  culpar al circuito (regla de MISFIT-28). Si persiste, revierte la adopción del lazo v2.
- **Tanda inválida si** algún deck no acaba en `salida 0`, o si el testigo D8 no se ve (cambio de Q menor de +0,3 %).
- Topes: 21600 s por deck, calculado de MISFIT-28 (el deck más largo del grupo `a`, 100 pA, tardó menos de 2 h con
  cuatro a la vez; aquí no hay decks por debajo de 100 pA). Cuatro a la vez.

## Incertidumbre, separada

- **Epistémica:** sin ruido; la corriente del dispositivo es una fuente ideal; extracción de Magic solo de capacidades;
  el diodo pozo–sustrato es el modelo del PDK con el área dibujada, no sale de la extracción.
- **De cálculo:** una colocación, una matriz de 7 puestos (la decisión 16 habla de 64), sin desajuste en esta tanda.
- **Sin atribuir:** cuánto de la capacidad del nodo en silicio se parece a la extraída.

## Qué no decide

Si XC-20 conduce por túnel; 64 puestos; la unión con el núcleo digital (quién mueve las selecciones); alimentación
distinta de 1,8 V; arranque sin `.ic`; KLayout sobre el macro.

## Sellado en dos pasos

Los guiones del físico se sellan ahora. `gen29.py` y `analiza29.py` necesitan los nombres de la extracción plana, que
no existe hasta correr el físico: se escriben después y se sellan y suben antes de lanzar ningún deck. Las
predicciones de arriba no se tocan entre un paso y otro.

## Enmienda 1 (2026-11-29, después del físico; el texto de arriba no se toca)

**Qué salió** (`8ee3b40`, subido tal cual): D1 cumplida; `noX` detectado; `selcruz` detectado ("Top level cell failed
pin matching"), así que D3 cumplida; **`noGND` no detectado: D2 falsa.**

**Por qué, y por qué debí saberlo.** Magic une en una sola red todo lo que toca el sustrato. El riel GND de la matriz
lleva tomas de sustrato y la unidad también: con la vía cortada siguen siendo la misma red para el LVS. Es el punto
ciego S2 de MISFIT-04, escrito en este repo, y no lo usé al predecir. Consecuencia que no había visto: **la masa de la
parte analógica en la unidad (MISFIT-27 y 28) tampoco ha tenido nunca un mutante**; sus tres mutantes eran `noX`,
`noPRENL` y `noVDD`.

**Instrumento nuevo** (`instrument/reader2/macro/lvs_masa.sh`): LVS sobre una copia del macro a la que se le borran los
contactos de sustrato de las dos celdas propias (`xc20w`, `reader2fe`). En la copia, su GND solo llega a VGND por
metal. La copia no pasaría DRC; solo sirve para esta comprobación. Los transistores siguen teniendo su cuerpo en el
sustrato, que la unidad ata a VGND con las tomas de las celdas de librería.

| # | Predicción |
|---|---|
| M1 | Copia sin tomas, sin cortes: LVS coincide (control: el instrumento no rompe lo que está bien) |
| M2 | Copia sin tomas, vía 3 de la masa de la matriz borrada: LVS distinto |
| M3 | Copia sin tomas, vía 3 de la masa de la parte analógica borrada: LVS distinto |

Testigo de que el punto ciego existe: el `noGND` de arriba (con tomas, coincide).

**Reglas.** D2 queda falsa. El macro se adopta si se cumplen D1, D4, D5, D6 **y M1, M2, M3**. Si M1 falla, el
instrumento no sirve y se busca otro (sin segunda variante a ciegas: se escribe qué no empareja). Si M2 o M3 fallan
con M1 cumplida, hay una masa que no está unida por metal o un segundo camino que no conozco: se localiza antes de
simular nada. Lo eléctrico no se lanza hasta tener M1 a M3.

Nota menor: la línea de resumen de `lvs.sh` imprime "pins:" vacío por un error mío en esa línea (el recuento no
funciona); el veredicto sale de "Final result", que sí está.
