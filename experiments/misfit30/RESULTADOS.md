# MISFIT-30 · corrientes de calibración en el chip: condensador conmutado por el reloj · resultados

Prerregistro: [`MISFIT-30`](../../cells/preregistros/MISFIT-30_2026-11-29_calibrador_conmutado.md), sellado y subido
antes de la tanda (`05d247a`). ngspice 44.2, PDK 8afc8346. Veredictos tal como salen del análisis sellado, subidos antes
de diagnosticar: [`m30.txt`](m30.txt) (commit `6af6bb7`). Lo de «Lectura» más abajo sale de esos mismos números, sin
corridas nuevas, y es posterior a los veredictos.

## Lo aburrido primero

- **El calibrador está en esquema.** Condensador ideal de 2 fF, fases ideales (flancos de 100 ps, 1 ns de tiempo
  muerto), reloj ideal. Solo los tres transistores llevan sus difusiones. Nada está dibujado.
- **La prueba de linealidad es en parte una tautología**, declarada antes de correr: si solo descargan el nodo paquetes
  que dependen de su tensión, el periodo escala con 1/f por construcción. Lo que la tanda mide de verdad es fuga,
  retardo, estorbo y cuánto vale el paquete.
- **El periodo se engancha al reloj.** En varios decks el lazo dispara cada número entero de paquetes (ff −40: 32,000
  en las seis frecuencias). Ahí «q igual dentro de 0,02 %» no dice nada: es un entero repetido. Y la carga del ciclo
  queda medida con resolución de un paquete, un 3 a 3,6 %.
- **F4 no fue a ciegas** a tt 27: el humo ya había dejado ver unos 3,0 fC (declarado en el prerregistro).
- **La escala absoluta no se comprueba aquí ni se podrá comprobar en el chip.** Sale del dibujo.
- Sin ruido, sin desajuste, una colocación del macro, cerrojo arrancado con `.ic`.

## Veredictos

Tanda **válida**: 45 de 45 decks en `salida 0` y el testigo visto.

| # | Predicción | Veredicto |
|---|---|---|
| F1 | 24 decks sanos, regulares, contador en su flanco; 12 lecturas propias dentro de ±3 % | **cumplida**: lecturas entre −0,76 y +0,77 % |
| F2 | q igual en las seis frecuencias dentro de ±5 %, por esquina | **cumplida**: 0,57 / 0,02 / 0,68 / **4,21 %** (ff 85, por el punto de 48,8 kHz) |
| F3 | q de cada esquina dentro de ±10 % de tt 27 | **FALSA**: ff −40 −7,4 %, **ss 85 +12,95 %**, ff 85 −1,9 % |
| F4 | q a tt 27 entre 2,0 y 4,5 fC | **cumplida**: 3,010 fC |
| F5 | Calibrador parado: periodo dentro de ±0,5 % del de MISFIT-29 | **cumplida**: +0,04 / +0,06 / +0,10 / **−0,44 %** (ff 85) |
| F6 (testigo) | Con 2,2 fF, q sube +4..+10 % | **cumplida**: +6,92 y +6,04 % |
| F7 (mutante) | Sin vaciado: menos de 18 flancos | **cumplida**: ninguno |
| F8 | Sin tiempo muerto: q cambia menos de ±5 % | **cumplida**: +2,96 y +3,73 % |
| F9 | Paso tres veces menor: diez intervalos a menos de un ciclo de reloj | **cumplida**: 0,024 ciclos como mucho |
| H1 | Rango alto: 8 decks sanos y regulares | **cumplida** |
| H2 | q alto / q bajo entre 1,1 y 1,8 | **cumplida**: 1,16 a 1,24 |

**Regla aplicada:** F1, F2, F5 y F9 se cumplen → **se adopta el condensador conmutado como calibración del rango
bajo**, de 48,8 kHz a 50 MHz (unos 150 pA a 150 nA equivalentes). F3 falsa no bloquea, pero limita lo que se puede
decir (abajo).

## Lectura

- **Dentro de una sesión funciona:** el lector lee su propia frecuencia de calibración dentro de ±0,8 % en cuatro
  esquinas y tres décadas, con un solo condensador y razones que salen de dividir el reloj.
- **Entre esquinas la escala se mueve de −7 a +13 %** (2,79 a 3,40 fC por paquete). El paquete es capacidad × tensión
  del nodo al desconectar, y esa tensión cambia con la esquina. Consecuencia: una corriente absoluta dada con este
  calibrador lleva, solo por esto, un margen del orden de ±13 %, antes de contar el condensador real. Las razones
  entre celdas del mismo chip en la misma sesión no lo llevan.
- **Un tercio del paquete son parásitos de los interruptores.** Del testigo: +0,2 fF dan +6,9 %, así que la capacidad
  efectiva es de unos 2,9 fF para 2,0 fF de condensador (conjetura de un punto, a tt 27). Al dibujarlo se sumará el
  cableado.
- **El tiempo muerto vale un 3 a 4 % del paquete** y es un error por paquete: la prueba de linealidad no lo ve (lo
  declaré antes y el grupo `nd` lo confirma: los dos decks sin tiempo muerto son sanos y lineales). El generador de
  fases tiene que garantizar el no solape por construcción, y hay que verificarlo en la extracción, no en el chip.
- **En caliente y rápido (ff 85) el calibrador fuga.** Parado, acorta un 0,44 % el periodo a 3,16 nA, que son del orden
  de 14 pA; conmutando a 48,8 kHz la lectura se va un 4,2 %. Los dos pasan por poco. El cero con todos los puestos
  abiertos ya lo incluye, pero por debajo de unos 500 pA a 85 °C este calibrador no es de fiar al 1 %.
- **Rango alto:** con 50 y 25 MHz el lazo dispara cada 45 a 59 paquetes, siempre un entero. Sirve para un punto de
  escala (unos 90 a 180 nA equivalentes) y nada más; el paquete vale 1,16 a 1,24 veces el del rango bajo, así que la
  escala no se traslada de un rango a otro sin ese factor, que en el chip no se conoce.

## Observado, demostrado, conjetura

- **Observado (simulación):** la tabla.
- **Demostrado:** nada en silicio ni en layout.
- **Conjetura:** la capacidad efectiva de 2,9 fF; los 14 pA de fuga del calibrador parado a ff 85; que el enganche a
  enteros se rompa con ruido real (no simulado).

## Fallos míos en esta ronda

- F3: puse ±10 % sin calcular cuánto cambia la tensión del nodo entre esquinas, que ya estaba en los resultados de
  MISFIT-29 (mínimo del nodo de 0,71 a 0,80 V).
- No preví el enganche a enteros en el rango bajo; lo había escrito solo para el alto. Hace trivial parte de F2 y pone
  un suelo de un paquete a la resolución.
- La ventana de los decks salió casi el doble de larga de lo necesario (elegí la carga nominal a ojo): 6 h 26 min de
  máquina para lo que cabía en unas 3 h.

## Qué explicación aburrida no descarté

Que el buen comportamiento venga de que las fases y el condensador son ideales. Con fases hechas de celdas (flancos
de cientos de ps, tiempo muerto que cambia con la esquina) el paquete tendrá otra dependencia con la esquina, y F8
dice que eso mueve la escala varios puntos.

## Qué sigue sin calibración

La parte alta del rango alto (de unos 200 nA a 3 µA): este calibrador no llega por construcción con reloj de 50 MHz.
Hace falta otra referencia (un oscilador en anillo medido con el contador, o resistencias de polisilicio con razón
conocida); no está diseñada.

## Qué no decide

El dibujo del calibrador y su condensador; el generador de fases; el desajuste; el ruido; si el chip tendrá 50 MHz.

## Corrección posterior (2026-11-30, tras [MISFIT-31](../misfit31/RESULTADOS.md))

La conjetura de que el calibrador parado fuga unos 14 pA a ff 85 no se sostiene tal como está escrita arriba: con dos
puestos de calibración dibujados y parados el periodo se acorta −0,50 %, casi lo mismo que con uno (−0,44 %), no el
doble. El desvío existe; su causa queda sin asignar.
