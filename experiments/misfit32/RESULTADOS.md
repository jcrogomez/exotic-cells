# MISFIT-32 · qué le pide el calibrador a sus fases, y un generador de fases de celdas · resultados

Prerregistro: [`MISFIT-32`](../../cells/preregistros/MISFIT-32_2026-11-30_fases_del_calibrador.md), sellado y subido
antes de la tanda (`19d5612`). ngspice 44.2, PDK 8afc8346. Veredictos tal como salen del análisis sellado, subidos antes
de diagnosticar: [`m32.txt`](m32.txt). «Lectura» es posterior y no usa corridas nuevas.

## Lo aburrido primero

- **El generador está en esquema, con el SPICE de librería, que no lleva parásitos.** Sus retardos reales serán mayores.
  Los tiempos muertos absolutos de aquí no son dato del chip.
- **Una predicción falsa, mía, y otra vez por optimismo (T4).** T3 se cumple en el borde (−1,99 % con tope 2 %).
- **T5 no era a ciegas** a tt 27 (humo declarado).
- Casi todo es una frecuencia (3,1 MHz), una esquina (tt 27) y un puesto (`COARSE`). Sin cable entre generador y
  calibrador, sin ruido, sin desajuste.
- La tanda tardó 2 h 30 min; dije una o dos horas.

## Veredictos

Tanda **válida**: 19 de 19 decks en `salida 0`; testigo visto.

| # | Predicción | Veredicto |
|---|---|---|
| T1 | Tiempo muerto 0,5 / 2 / 4 ns a tt 27: ±1 % | **cumplida**: +0,00 / −0,40 / −0,01 % |
| T2 | 0,2 ns en tres esquinas: ±2 %; 4 ns a ff −40 y ss 85: ±1 % | **cumplida**: −0,01 / +0,35 / −0,00 y +0,35 / −0,00 % |
| T3 | Flancos de 0,3 y 1,0 ns: ±2 % | **cumplida**: −1,20 y −1,99 % |
| T4 | Fase complementaria desplazada ±0,2 ns: ±1,5 % | **FALSA**: +2,92 % (retrasada) y −2,37 % (adelantada) |
| T5 | Generador de celdas, 6 decks: sanos, regulares, contador, tiempos muertos ≥ 0,15 ns, q ±3 % | **cumplida**: q +0,95 a +2,50 %; tiempos muertos 0,39 a 0,78 ns |
| T6 (testigo) | Sin tiempo muerto: +1,5..+6 % | **cumplida**: +2,07 % |

**Regla aplicada:** T1 y T5 se cumplen → **se adopta este generador como especificación de las fases.** Sigue siendo
un esquema hasta que se coloque y se extraiga.

## Lectura

- **El tiempo muerto no importa mientras exista:** de 0,2 a 4 ns el paquete no se mueve más de 0,4 %, en tres esquinas.
  Sin él sube un 2 %.
- **Lo que mueve el paquete es el desfase entre las dos mitades de la puerta de paso.** Con la fase complementaria
  0,2 ns tarde el paquete sube 2,9 %; 0,2 ns antes, baja 2,4 %. Es del orden de 1,3 % por cada 100 ps. Yo había puesto
  el foco en el tiempo muerto; estaba en el sitio equivocado.
- **Eso explica el generador:** su fase complementaria llega 55 a 108 ps tarde (un inversor) y el paquete sube 1 a
  2,5 % respecto a las fases ideales. No es solape: los tiempos muertos son amplios en las cuatro esquinas.
- **Los flancos lentos lo bajan:** −1,2 % con 0,3 ns y −2,0 % con 1,0 ns.
- **Consecuencia para la escala:** entre desfase, flancos y esquina, las fases reales moverán el paquete del orden de
  ±3 % respecto a lo simulado con fases ideales, y ese error es por paquete: no se ve desde el chip. Se suma al
  −7..+13 % entre esquinas de MISFIT-30. Las razones entre lecturas de un mismo chip y sesión no lo llevan.
- **Consecuencia para el dibujo:** el inversor de la fase complementaria tiene que ir pegado al calibrador y con carga
  parecida a la de la fase directa, o hay que igualar el retardo con una puerta de paso siempre abierta en la directa.
  No está decidido.

## Observado, demostrado, conjetura

- **Observado (simulación):** la tabla.
- **Demostrado:** nada en silicio ni en layout.
- **Conjetura:** la pendiente de 1,3 % por 100 ps (dos puntos, una esquina); que el +2 % del generador venga solo del
  desfase.

## Fallos míos en esta ronda

- T4: puse ±1,5 % a ojo. Es el quinto fallo por optimismo en cuatro rondas; el patrón lo señaló Juan mientras corría
  esta tanda, con las predicciones ya selladas.
- Tiempo de tanda mal estimado otra vez.

## Qué explicación aburrida no descarté

Que el desfase que importe en el chip no sea el del inversor sino el de las pistas, que aquí no existen. Y que a otras
frecuencias o en el puesto fino la sensibilidad sea distinta: solo se midió a 3,1 MHz en el puesto con placa.

## Qué no decide

Dónde se coloca el generador, su extracción con cables, la unión de `r2cal` con el macro, el rango alto por encima de
200 nA.
