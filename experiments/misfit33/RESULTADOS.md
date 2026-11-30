# MISFIT-33 · el núcleo con dos lectores y selección de asiento · resultados

Prerregistro: [`MISFIT-33`](../../cells/preregistros/MISFIT-33_2026-11-30_nucleo_dos_lectores.md), sellado y subido antes
de la corrida oficial (`b307800`). Veredictos tal como salieron: [`m33.txt`](m33.txt). LibreLane 3.0.14, cocotb sobre
Icarus. RTL y pruebas: [`instrument/misfit33/`](../../instrument/misfit33/). Bloque cerrado: [`bloque/`](bloque/).

## Lo aburrido primero

- **Las pruebas no eran a ciegas:** las corrí una vez mientras las escribía (declarado). La corrida oficial repite lo
  mismo.
- **Una corrida de colocación por altura, una semilla.** El fallo a 32 filas es del colocador (`DPL-0036`); otra semilla
  podría cerrar un caso al límite. No lo probé: la secuencia estaba fijada.
- **Las pruebas son de protocolo**, con un lazo de modelo para el lector 2. No hay simulación a nivel de puertas del
  bloque colocado ni nada eléctrico.
- **N5 compara áreas de bloques de distinta altura.** El de 36 filas lleva más reparación de tiempos y cables más
  largos que el control de 32; el +10,7 % no es solo la lógica añadida.

## Veredictos

| # | Predicción | Veredicto |
|---|---|---|
| N1 | A: 16 de 16 (las 13 de siempre, mismo archivo, más 3 del registro de asiento). B: 3 de 3 | **cumplida** |
| N2 | El mutante hace fallar al menos una prueba de B | **cumplida**: falla la de las líneas de asiento |
| N3 | Apuesta al 50 %: el bloque de 32 filas cierra limpio | **FALSA**: el colocador no encuentra sitio (`DPL-0036`) |
| N4 | Si no, el de 36 filas cierra limpio | **cumplida**: DRC 0, LVS 0, sin violaciones de setup ni hold, sin metal 4 de señal bajo la obstrucción, los 28 pines inferiores en su sitio |
| N5 | Celdas entre +2 y +7 % sobre el control de MISFIT-13 | **FALSA**: +10,7 % (10 040 frente a 9 069 µm²) |

**Regla aplicada:** N1 y N2 se cumplen y cierra el de 36 filas → **se adopta `misfit33_core` de 36 filas**
(161 × 97,92 µm).

## Lectura

- **El protocolo no se tocó y sigue entero:** las 13 pruebas del núcleo pasan sin cambiar el archivo, con el pin nuevo
  a 0. El lector 2 se lee por el segundo puesto en sus tres rangos, y la diferencia de las dos cuentas da el periodo
  del lazo de modelo con ±2 cuentas.
- **La cuenta previa acertó la ocupación y aun así no cerró:** estimé cerca del 81 % al colocar; el flujo dice 81,8 %
  y falla. Con el 78,6 % del control de MISFIT-13, el borde del bloque queda ahora entre 78,6 y 81,8 %.
- **El bloque crece cuatro filas** (10,88 µm). En una tesela 1×2 cabe; en una 1×1 la franja para las celdas pasaría de
  24,5 a 13,6 µm. El número de teselas no se decide aquí, pero este es otro dato que aleja la 1×1.
- **Holgura de tiempos del bloque de 36 filas:** 5,67 ns de setup con reloj de 20 ns y 0,12 ns de hold.

## Fallos míos

- N5: calculé el añadido lógico (+3,7 %) y no conté que un bloque más alto lleva más reparación y más cable. Otra vez
  hacia el lado optimista, esta vez con cuenta hecha: la cuenta estaba incompleta.

## Qué explicación aburrida no descarté

Que el bloque de 32 filas cierre con otra semilla o con otro reparto de pines inferiores (28 pines en el borde de abajo
son más que los 15 de MISFIT-04).

## Qué no decide

El ensamblado de la tesela, el calibrador en el núcleo, 64 asientos, el número de teselas.
