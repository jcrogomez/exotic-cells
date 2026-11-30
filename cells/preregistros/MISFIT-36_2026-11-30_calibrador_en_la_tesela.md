# MISFIT-36 · el calibrador dentro de la tesela: unido al macro, movido por el núcleo · prerregistro

Estado: **congelado** antes de la pasada oficial. Dibujo, verificación y pruebas funcionales (LibreLane 3.0.14, Magic,
netgen, KLayout, cocotb, precheck local); nada es silicio y **no hay ninguna simulación eléctrica en esta ronda.**

## Pregunta

¿El calibrador de [MISFIT-31](../../experiments/misfit31/RESULTADOS.md) y su generador de fases de
[MISFIT-32](../../experiments/misfit32/RESULTADOS.md) entran en la tesela de ensayo: unidos por dibujo al macro del
lector 2, con su reloj en el núcleo, y con el conjunto limpio en reglas, LVS, masa y precheck?

## Qué cambia

- **Macro** `reader2c_macro` (`instrument/reader2/macro/gen_macro_cal.py`): el macro de MISFIT-29 más `r2cal` a la
  derecha de la matriz, sobre los mismos raíles. Puentes de metal 1 para el nodo y la masa; el pozo de sus puertas de
  paso sube por metal 3 a la pila de alimentación de la parte analógica. Seis pines de fase abajo. 48,69 × 64,24 µm.
- **Núcleo** `misfit36_core` (`instrument/misfit36/`): el de MISFIT-33 más el registro 0x11 (marcha, cuál de los dos
  puestos, k), un divisor (f = reloj / 2^k, k = 0..10) y un generador de fases por puesto, escrito celda a celda
  (`phasegen.v`) y marcado como intocable para el flujo.
- **Tesela** `tt_um_misfit36`: la de MISFIT-34 con el macro nuevo y seis líneas de fase que siguen el peine de las
  líneas de asiento.

## Lo que ya vi antes de sellar (desarrollo, en `experiments/misfit36/explora/`)

- Las pruebas del RTL: A 16 de 16, B 5 de 5, el mutante hace fallar una. **W1 no es a ciegas.**
- **Dos tropiezos de colocación, los dos corregidos antes de sellar:**
  1. Con el reloj entrando como dato al generador (para k = 0), la síntesis del árbol de reloj se cae (señal 11).
     Arreglo: k = 0 sale del XOR de dos biestables, uno por flanco; la red de reloj ya no entra como dato.
  2. Con las restricciones de tiempo por defecto, las seis líneas de fase dan 12 violaciones de setup en la esquina
     lenta (−1,77 ns). No las muestrea nadie: añadí `core.sdc` con una excepción para esas seis salidas.
- Colocación: 36 filas no cierra (81,1 % al colocar), 40 filas cierra limpio (holgura de setup 3,21 ns). **W2 no es a
  ciegas.**
- Macro con calibrador y tesela sanos: 0 violaciones, LVS coincide, masa continua. **W3 y W5 no son a ciegas.**
- **No he corrido:** ningún mutante del macro ni de la tesela, el precheck, las pruebas de puertas ni KLayout sobre
  estas piezas. W4 y W6 a W9 van a ciegas (sus análogos de MISFIT-34 y 35 se cumplieron).

## Puntos ciegos declarados

- **Con la excepción de tiempos, el análisis estático ya no dice nada de las líneas de fase.** Ni su retardo, ni el
  desfase entre p1 y p1b, que MISFIT-32 mostró que mueve el paquete un 1,3 % por cada 100 ps. Aquí van por cables de
  unos 130 µm sin igualar. Eso solo lo contesta la extracción con cables y su simulación, que no está en esta ronda.
- Las pruebas de las fases usan modelos funcionales sin retardo: comprueban qué fase se mueve y a qué frecuencia, y
  que no están altas a la vez en instantes asentados. No prueban el no solape real.
- El LVS no ve la placa del condensador (MISFIT-31) ni una masa sin unir (por eso `masa.py`).
- k = 0 depende de que el reloj tenga ciclo de trabajo del 50 %: el XOR de dos flancos lo hereda.

## Qué se corre (`experiments/misfit36/corre.sh`)

Pruebas del RTL y mutante; colocación (36 filas y, solo si no cierra limpio, 40; «limpio» incluye que las 14 celdas
de los dos generadores sigan siendo las escritas); macro sano y 4 mutantes; tesela sana y 8 mutantes; precheck;
pruebas sobre el netlist de puertas del núcleo colocado; los dos decks de KLayout sobre el macro y la tesela.

| Mutante | Dónde | Qué se rompe |
|---|---|---|
| `noXcal`, `noVDDcal`, `noGNDcal` | macro | falta una de las tres conexiones del calibrador |
| `fasecruz` | macro | dos pines de fase con el nombre cambiado |
| `noGND2`, `noVDD2`, `noGND1` | tesela | masa o alimentación de un macro sin unir |
| `selcruz`, `selabierto`, `noEN` | tesela | líneas de asiento cruzadas, una abierta, falta `en` |
| `fasecruz`, `fasecorta` | tesela | dos líneas de fase cruzadas; una que no llega |

## Predicciones

| # | Predicción |
|---|---|
| W1 | Pruebas: A 16 de 16, B 5 de 5, el mutante hace fallar alguna |
| W2 | El núcleo no cierra en 36 filas y cierra limpio en 40, con los generadores intactos |
| W3 | Macro con calibrador: 0 violaciones, LVS coincide, masa continua |
| W4 | A ciegas, macro: `noXcal`, `noVDDcal` y `fasecruz` no coinciden en LVS; `noGNDcal` coincide y `masa.py` lo marca |
| W5 | Tesela: 0 violaciones, LVS coincide, masa continua |
| W6 | A ciegas, tesela: los seis mutantes de cableado no coinciden en LVS; los dos de masa coinciden y `masa.py` los marca |
| W7 | A ciegas: precheck 15 de 15 |
| W8 | A ciegas: netlist de puertas del núcleo colocado, 8 de 8. La doy al 70 %: hay un biestable de flanco de bajada y un lazo combinacional que con retardo unidad pueden dar indefinidos |
| W9 | A ciegas: los dos decks de KLayout dan 0 en el macro y en la tesela |

## Reglas

- **Se adopta** la tesela con calibrador si se cumplen W1, W3, W4, W5, W6 y W7 y algún bloque cierra limpio.
- **W8 falsa:** se mira si es del banco (indefinidos de arranque) o del bloque; si es del bloque, no se adopta.
- **W9 falsa:** se localiza la regla y la celda; si cae en dibujo propio, no se adopta hasta arreglarlo.
- **Un mutante no detectado** es un punto ciego nuevo: se escribe y se decide si hace falta otra comprobación.
- **Pasada inválida si** falta algún resultado.
- Tope: 1500 s por colocación (`gtimeout` en `harden.sh`).

## Incertidumbre, separada

- **Epistémica:** nada eléctrico; fases sin tiempos; precheck local.
- **De cálculo:** una colocación por altura, una semilla.
- **Sin atribuir:** cuánto mueven los cables de fase el paquete del calibrador `[?]`.

## Qué no decide

Si el calibrador calibra dentro de la tesela (extracción y simulación: bloque de horas); el número de teselas (el
núcleo ya pide 40 filas, 108,8 µm de los 225,76 de una 1×2).
