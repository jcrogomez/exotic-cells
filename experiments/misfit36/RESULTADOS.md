# MISFIT-36 · el calibrador dentro de la tesela: unido al macro, movido por el núcleo · resultados

Prerregistro: [`MISFIT-36`](../../cells/preregistros/MISFIT-36_2026-11-30_calibrador_en_la_tesela.md), sellado y subido
antes de la pasada oficial (`4024ff4`). Veredictos tal como salieron: [`m36.txt`](m36.txt). Guiones:
[`instrument/misfit36/`](../../instrument/misfit36/), [`instrument/reader2/macro/`](../../instrument/reader2/macro/).
Piezas: [`tesela/`](tesela/), [`macro/`](macro/), [`bloque/`](bloque/). Desarrollo previo: [`explora/`](explora/).

## Lo aburrido primero

- **No hay ninguna simulación eléctrica en esta ronda.** Que el calibrador esté dentro y bien cableado no dice que
  calibre: eso es extracción con cables y simulación, sin hacer.
- **Las líneas de fase no las vigila el análisis de tiempos**, por la excepción que puse para cerrar el bloque. Van por
  cables de más de 100 µm sin igualar, y en MISFIT-32 100 ps de desfase movían el paquete un 1,3 %.
- **W1, W2, W3 y W5 no eran a ciegas** (desarrollo declarado). W4 y W6 a W9 sí.
- **Dos tropiezos en desarrollo, arreglados antes de sellar:** la síntesis del árbol de reloj se caía con el reloj
  usado como dato, y las líneas de fase daban 12 violaciones de setup con las restricciones por defecto.
- Pruebas de puertas sin tiempos reales; el precheck es el local; una colocación por altura.
- El LVS trata núcleo y macros como cajas negras; no ve la placa del condensador del calibrador.

## Veredictos

Pasada **válida**. Nueve de nueve.

| # | Predicción | Veredicto |
|---|---|---|
| W1 | Pruebas: A 16 de 16, B 5 de 5, el mutante hace fallar alguna | **cumplida** |
| W2 | El núcleo no cierra en 36 filas y cierra limpio en 40, generadores intactos | **cumplida**: 40 filas, holgura de setup 3,21 ns, de hold 0,12 ns, 10 670 µm² de celdas |
| W3 | Macro con calibrador: 0 violaciones, LVS coincide, masa continua | **cumplida** (1287 dispositivos) |
| W4 | A ciegas, macro: tres mutantes no coinciden en LVS; el de masa coincide y `masa.py` lo marca | **cumplida** (masa: 2 terminales) |
| W5 | Tesela: 0 violaciones, LVS coincide, masa continua | **cumplida** (17 674 dispositivos) |
| W6 | A ciegas, tesela: seis mutantes de cableado no coinciden; los dos de masa los marca `masa.py` | **cumplida** (990 y 92 terminales) |
| W7 | A ciegas: precheck 15 de 15 | **cumplida** |
| W8 | A ciegas (70 %): netlist de puertas del núcleo colocado, 8 de 8 | **cumplida** |
| W9 | A ciegas: los dos decks de KLayout dan 0 en macro y tesela | **cumplida** |

**Regla aplicada:** se adopta la tesela de ensayo con el calibrador dentro.

## Qué hay ahora

- **`reader2c_macro`**, 48,69 × 64,24 µm: lector 2, 7 asientos de XC-20 y los dos puestos de calibración sobre el mismo
  nodo y los mismos raíles.
- **`misfit36_core`**, 161 × 108,80 µm (40 filas): dos lectores, selección de asiento, y el reloj del calibrador:
  registro 0x11, divisor (reloj / 2^k, k = 0..10) y un generador de fases por puesto, con sus 14 celdas tal como se
  escribieron.
- **`tt_um_misfit36`**, 1×2, 17 674 dispositivos, solo pines digitales. Por debajo de y ≈ 36 µm sigue libre, salvo
  las dos tiras de alimentación.

## Lectura

- El calibrador queda **físicamente** dentro: dibujado, unido, con su reloj, y con las comprobaciones viendo los doce
  fallos de ensamblado que se probaron.
- **El núcleo ya pide 40 filas.** Cada añadido ha costado cuatro: 32 → 36 con el segundo lector, 36 → 40 con el
  calibrador. En las dos el colocador falló cerca del 81 % de ocupación.
- **La comprobación de masa ve cortes pequeños:** la masa del calibrador sin unir son solo 2 terminales, y los marca.
- La frecuencia más alta (k = 0) sale del XOR de dos biestables, uno por flanco: hereda el ciclo de trabajo del reloj.

## Fallos míos

- Estimé la ocupación del núcleo con calibrador en 76,5 % y salió 81,1 %: no conté los generadores ni la lógica del
  multiplexor. Otra vez por debajo.
- En desarrollo metí el reloj como dato sin pensar en el árbol de reloj.

## Qué explicación aburrida no descarté

Que todo pase porque nada de esto mira electricidad. Las fases reales, con sus cables, pueden solaparse o desfasarse
lo bastante como para cambiar la escala del calibrador, y aquí no hay nada que lo vea.

## Qué no decide

Si el calibrador calibra dentro de la tesela; 64 asientos; lector 1b; el número de teselas.
