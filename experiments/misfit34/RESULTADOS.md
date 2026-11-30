# MISFIT-34 · la tesela de ensayo: núcleo de dos lectores, macro de XC-19 y macro del lector 2 · resultados

Prerregistro: [`MISFIT-34`](../../cells/preregistros/MISFIT-34_2026-11-30_tesela_de_ensayo.md), sellado y subido antes
de la pasada oficial (`b55e062`). Veredictos tal como salieron: [`m34.txt`](m34.txt), [`tesela.txt`](tesela.txt),
[`precheck_results.md`](precheck_results.md). Guiones: [`instrument/misfit34/`](../../instrument/misfit34/). Tesela
sana: [`tesela/`](tesela/). Desarrollo previo: [`explora/`](explora/).

## Lo aburrido primero

- **Casi nada era a ciegas.** La tesela, cinco de los seis mutantes y el precheck se habían corrido en desarrollo
  (declarado). La pasada oficial es una repetición desde cero con guiones sellados; lo único nuevo es `selabierto`.
- **Es un ensayo de integración.** No hay simulación de la tesela, ni de puertas ni eléctrica, y nada dice que los dos
  lectores no se molesten entre sí o con el núcleo.
- **El LVS trata núcleo y macros como cajas negras:** comprueba el cableado entre ellos, no su interior. El interior
  de cada macro tiene su propio LVS (MISFIT-03, MISFIT-29).
- **El precheck es el local** (tt-support-tools 01d5d28) y no comprueba conexiones ni tiempos.
- Una colocación del núcleo, una semilla. `reader2_macro` se tomó de la carpeta de construcción de MISFIT-29 (su hash
  está en `ANALISIS_SHA256.txt`).
- **Sin atribuir:** si Tiny Tapeout acepta macros con transistores propios en un proyecto de pines digitales sigue
  siendo una pregunta abierta (`instrument/INTEGRATION.md`).

## Veredictos

Pasada **válida**.

| # | Predicción | Veredicto |
|---|---|---|
| U1 | El núcleo recolocado cierra limpio | **cumplida**: DRC 0, LVS 0, holgura de setup 4,48 ns, de hold 0,13 ns |
| U2 | Tesela sana: 0 violaciones, LVS coincide, 0 terminales que lleguen a masa solo por el sustrato | **cumplida** |
| U3 | `noVDD2`, `selcruz`, `noEN`: el LVS no coincide | **cumplida** |
| U4 | `noGND2` y `noGND1`: el LVS coincide y la comprobación de masa los marca | **cumplida**: 988 y 92 terminales |
| U5 | A ciegas: `selabierto`, el LVS no coincide | **cumplida** |
| U6 | Precheck de Tiny Tapeout: 15 de 15 | **cumplida** |

**Regla aplicada:** se adoptan la tesela de ensayo y la comprobación de masa por dos extracciones.

## Qué hay en la tesela

`tt_um_misfit34`, 161 × 225,76 µm (1×2), solo pines digitales, 16 138 dispositivos:

- núcleo `misfit33_core` (161 × 97,92 µm) arriba;
- `xc19_slot_w` en (20,0; 112,97), como en MISFIT-04;
- `reader2_macro` (46,92 × 64,24 µm) en (108,39; 59,60), con sus tiras de alimentación bajo las del núcleo, seis
  líneas rectas desde el núcleo y siete líneas de asiento que bajan junto al macro y entran por debajo.

Por debajo de y = 52 µm la tesela está vacía, salvo las dos tiras de alimentación que bajan hasta el borde.

## Lectura

- **Las piezas se dejan juntar** con las reglas, el LVS y el precheck en verde a la primera pasada de dibujo. El
  trabajo estuvo en la alineación de las tiras, que obligó a recolocar el núcleo.
- **Queda cerrado el punto que invalidó MISFIT-04:** la masa de un macro sin unir sigue pasando reglas, LVS y precheck,
  pero la comparación de dos extracciones planas (una sin contactos de sustrato) la marca, en el macro de XC-19 y en el
  del lector 2. En la tesela sana da cero. Tres diodos de antena del núcleo tienen el ánodo en el propio sustrato y se
  cuentan aparte.
- **Límite de esa comprobación:** mira terminales de dispositivos. Una tira de masa que no alimente ningún dispositivo
  (un anillo de guarda sin contactos propios, un blindaje) puede quedar suelta sin que lo vea.
- **Sitio:** el macro del lector 2 y el de XC-19 ocupan la mitad superior de la franja libre; queda toda la parte baja
  para el calibrador, 64 asientos, el lector 1b y los demás candidatos. No es una cuenta de área: nada de eso está
  colocado.

## Observado, demostrado, conjetura

- **Observado:** todo lo de la tabla, sobre dibujo y extracción.
- **Demostrado:** nada en silicio; nada eléctrico de la tesela.
- **Conjetura:** que la parte baja alcance para lo que falta.

## Fallos míos

- En MISFIT-33 fijé la posición del macro del lector 2 sin mirar las tiras de alimentación; costó recolocar el núcleo.
- Dejé un `.gitignore` en una carpeta equivocada por lanzar un comando desde otro directorio; lo quité antes de subir.

## Qué explicación aburrida no descarté

Que el LVS coincida por las cajas negras y un fallo dentro del bloque recolocado pase: el flujo hizo su propio LVS del
bloque (0 errores), pero no hay simulación de puertas del bloque colocado contra las pruebas de MISFIT-33.

## Qué no decide

El número de teselas; el calibrador y su generador de fases dentro de la tesela; 64 asientos; el lector 1b; la corriente
de la tesela; el diseño para test; la simulación del conjunto.
