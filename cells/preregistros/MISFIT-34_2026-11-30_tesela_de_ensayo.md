# MISFIT-34 · la tesela de ensayo: núcleo de dos lectores, macro de XC-19 y macro del lector 2 · prerregistro

Estado: **congelado** antes de la pasada oficial. Dibujo y verificación (LibreLane 3.0.14, Magic, netgen, precheck de
Tiny Tapeout en local); nada es silicio. **Es un ensayo de integración, no un envío ni una decisión de tamaño.**

## Pregunta

¿Las piezas que ya existen se dejan juntar en una tesela 1×2 de solo pines digitales, limpia en reglas, con LVS del
conjunto y con el precheck de Tiny Tapeout, y las comprobaciones ven los fallos de ensamblado que importan, incluida
una masa sin unir?

## Qué se junta

- **Núcleo** `misfit33_core` de [MISFIT-33](../../experiments/misfit33/RESULTADOS.md) (mismo RTL y configuración, 36
  filas), **colocado otra vez** porque moví los pines inferiores: el macro del lector 2 va en x = 108,39 para que sus
  tiras de alimentación caigan bajo las del núcleo en x = 134,89 y 138,19. En MISFIT-33 lo había puesto en 110,0 sin
  mirar las tiras; fallo mío de planificación.
- **Macro de XC-19** (`xc19_slot_w`), como en MISFIT-04, bajado con el borde del núcleo.
- **`reader2_macro`** de [MISFIT-29](../../experiments/misfit29/RESULTADOS.md) (lector 2 y 7 asientos de XC-20), en
  (108,39; 59,60): seis líneas rectas desde el núcleo; siete líneas de asiento que bajan junto al macro y entran por
  debajo.
- **No entra:** el calibrador `r2cal` ni su generador de fases.

## Comprobación nueva: continuidad de masa por metal (`instrument/misfit34/masa.py`)

El LVS de Magic no ve una masa sin unir (sustrato; MISFIT-04 S2, MISFIT-29). El arreglo de MISFIT-29 (borrar las tomas
de las celdas propias) no vale a nivel de tesela: las celdas estándar de cada bloque también atan su masa al sustrato.
Aquí se comparan dos extracciones planas del mismo dibujo, una normal y otra con todos los contactos de sustrato
borrados: todo terminal de dispositivo que estaba en `VGND` tiene que seguir en `VGND`. Los que caen en el propio
sustrato (ánodos de diodos de antena) se cuentan aparte.

## Lo que ya vi antes de sellar (desarrollo; casi nada es a ciegas)

En `experiments/misfit34/explora/`: el núcleo recolocado cierra limpio; la tesela sana da 0 violaciones, LVS
coincidente y 0 terminales perdidos (3 son sustrato); los cinco mutantes dan lo que se predice abajo (masa del lector 2
sin unir: 988 terminales; masa del macro de XC-19 sin unir: 92); precheck 15 de 15. **La pasada oficial es una
repetición desde cero con los guiones sellados**, no una primera pasada. Lo único a ciegas es un sexto mutante,
`selabierto`, que no he corrido.

## Qué se corre (`experiments/misfit34/corre.sh`)

1. Colocación del núcleo desde cero (`instrument/misfit34/harden.sh`).
2. Tesela sana y seis mutantes con `instrument/misfit34/lvs.sh`: reglas sobre el GDS releído, LVS, continuidad de masa.
3. Precheck de Tiny Tapeout sobre la tesela sana.

| Mutante | Qué se rompe |
|---|---|
| `noGND2` | la tira de VGND no baja hasta el macro del lector 2 |
| `noVDD2` | lo mismo con VPWR |
| `selcruz` | dos líneas de asiento cambiadas bajo el macro |
| `noGND1` | el pad de masa del macro de XC-19 sin unir (el S2 de MISFIT-04) |
| `noEN` | falta la línea `en` del lector 2 |
| `selabierto` | la línea de asiento 4 sin su vía bajo el macro |

## Explicaciones aburridas y su chequeo

| Explicación | Chequeo |
|---|---|
| El LVS coincide porque trata los macros como cajas negras | Los macros tienen su propio LVS (MISFIT-03, 29); aquí los mutantes son de cableado entre cajas |
| La comprobación de masa da 0 porque no mira | Dos mutantes de masa deben dar más de 0 |
| El precheck pasa porque no comprueba conexión | Cierto y sabido: no hace LVS. Por eso no se usa como prueba de nada eléctrico |

## Predicciones

| # | Predicción |
|---|---|
| U1 | El núcleo recolocado cierra limpio |
| U2 | Tesela sana: 0 violaciones, LVS coincide, sin errores de propiedad, 0 terminales que lleguen a masa solo por el sustrato |
| U3 | `noVDD2`, `selcruz` y `noEN`: el LVS no coincide |
| U4 | `noGND2` y `noGND1`: el LVS coincide y la comprobación de masa los marca |
| U5 | **A ciegas:** `selabierto`: el LVS no coincide |
| U6 | Precheck: 15 de 15 |

## Reglas

- **Se adoptan** la tesela de ensayo y la comprobación de masa si se cumplen U1 a U4 y U6.
- **U5 falsa** no tumba la tesela: diría que un abierto en una línea de asiento es otro punto ciego, y se escribe.
- **Pasada inválida si** falta el resultado de alguna variante o del precheck.
- Tope: 1500 s para la colocación (`gtimeout` en `harden.sh`).

## Incertidumbre, separada

- **Epistémica:** sin simulación de la tesela (ni puertas ni SPICE); acoplos entre bloques sin mirar; el precheck es
  el local, no el de la lanzadera.
- **De cálculo:** una colocación, una semilla; `reader2_macro` se toma de la carpeta de construcción de MISFIT-29.
- **Sin atribuir:** si Tiny Tapeout acepta macros con transistores propios en un proyecto de pines digitales
  (`instrument/INTEGRATION.md`, pregunta abierta).

## Qué no decide

El número de teselas, el calibrador en la tesela, 64 asientos, el lector 1b, corriente de la tesela, diseño para test.
