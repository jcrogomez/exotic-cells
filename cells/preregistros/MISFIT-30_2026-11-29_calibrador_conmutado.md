# MISFIT-30 · corrientes de calibración en el chip: un condensador conmutado por el reloj · prerregistro

Estado: **congelado** antes de correr ningún deck de la lista. Todo es modelo (ngspice 44.2, PDK 8afc8346): el macro
extraído de [MISFIT-29](../../experiments/misfit29/RESULTADOS.md) más un calibrador en esquema. Nada es silicio ni layout.

## Pregunta

El lector 2 solo vale como cociente contra corrientes conocidas medidas en la misma sesión (decisión 16 del plan), y
hasta hoy esas corrientes han sido fuentes ideales. El chip solo tiene pines digitales. ¿Sirve como corriente conocida
un condensador que el reloj conecta al nodo y vacía a masa una vez por ciclo?

## La idea y lo que se deduce sin correr nada

Un puesto especial: condensador de 2 fF entre una isla y masa, puerta de paso (nfet + pfet) del nodo a la isla en la
fase 1, nfet de la isla a masa en la fase 2. Cada ciclo de reloj saca del nodo un paquete q ≈ C × v(nodo). La corriente
equivalente es **f × q**, con f = 50 MHz / 2^k sacada del reloj por división: las razones entre puntos son exactas y no
hay nada que se desajuste entre un punto y otro, porque es el mismo condensador.

Deducido, no medido (tautologías declaradas):

- **Si lo único que descarga el nodo son paquetes cuya carga depende solo de la tensión del nodo, el periodo escala
  exactamente con 1/f.** Vale aunque el condensador sea no lineal y aunque los interruptores inyecten carga. Solo lo
  rompen lo que va por tiempo y no por paquete: la fuga y el retardo fijo del lazo. Así que "T × f constante" **no**
  prueba que q sea la esperada; prueba que la cadena de tiempo es lineal y mide fuga y retardo.
- **Punto ciego declarado:** un error por paquete (carga de más por solape de fases, condensador distinto del dibujado)
  es invisible para esta prueba. La escala absoluta (q) no se puede comprobar en el chip: sale del dibujo.
- **Techo:** con paquetes finos (decenas por ciclo del lazo) la corriente máxima es Q × f / n: del orden de 100 nA con
  reloj de 50 MHz. La parte alta del rango alto (hasta 3 µA) queda fuera de este calibrador, corra lo que corra.
- En el rango alto la precarga repone el nodo a un nivel, no una carga fija: el periodo sale en ciclos de reloj enteros
  y T × f es un entero; ahí la prueba de linealidad es trivial.

## Qué se corre (`experiments/misfit30/gen30.py`, 45 decks)

| Grupo | Decks | Qué es |
|---|---|---|
| `f` | 24 | rango bajo, 4 esquinas, k = 10, 8, 6, 4, 2, 0 (48,8 kHz a 50 MHz). Ajuste propio con k = 10, 6, 2; lectura con 8, 4, 0 |
| `idle` | 4 | calibrador presente y parado, 3,16 nA por el puesto 0: ¿estorba? |
| `fino` | 4 | k = 4 con paso máximo tres veces menor |
| `h` | 8 | rango alto, k = 1 y 0 |
| `wit` | 2 | testigo: condensador de 2,2 fF, k = 4, tt 27 y ss 85 |
| `mut` | 1 | mutante: el interruptor de vaciado no cierra nunca |
| `nd` | 2 | fases sin tiempo muerto (flancos a la vez), k = 4 y 0 |

**Control:** la calibración con fuente ideal de MISFIT-29 (misma esquina y rango). Con ella cada periodo se pasa a
corriente equivalente I_eq, y **q = I_eq / f**. El ajuste propio usa la misma forma, T = n0 / (f − fL) + td.
"Regular" aquí: cada intervalo a menos de un ciclo de reloj (o 3 %, lo mayor) de la media, porque el disparo solo puede
caer tras un paquete. Paso máximo: el menor entre el del deck, 0,1 µs y un décimo del ciclo de reloj.

**Lo que es ideal en esta ronda:** el condensador (sin placas ni cableado), las tres fases (fuentes con flancos de
100 ps y 1 ns de tiempo muerto), el reloj. Los tres transistores llevan sus difusiones.

## Explicaciones aburridas y su chequeo

| Explicación | Chequeo |
|---|---|
| El análisis no distingue un condensador de otro | Testigo de +10 % (F6) |
| Sale lineal porque no puede salir otra cosa | Declarado arriba; lo que se prueba de verdad es F2 a baja frecuencia (fuga) y F5 |
| El calibrador parado carga o fuga el nodo y cambia las lecturas | Grupo `idle` (F5) |
| El periodo depende del paso del simulador | Grupo `fino` (F9) |
| Las fases ideales esconden un solape real | Grupo `nd` (F8): cuánto cambia q sin tiempo muerto |

## Predicciones

| # | Predicción |
|---|---|
| F1 | Los 24 decks de `f`: 18 flancos limpios, regulares, contador en su flanco; las 12 lecturas propias dentro de ±3 % de su frecuencia |
| F2 | q igual en las seis frecuencias dentro de ±5 % de su media, en cada esquina |
| F3 | q media de cada esquina dentro de ±10 % de la de tt 27 |
| F4 | q a tt 27 entre 2,0 y 4,5 fC |
| F5 | Calibrador parado: periodo dentro de ±0,5 % del de MISFIT-29, 4 de 4 |
| F6 (testigo) | Con 2,2 fF, q sube entre +4 y +10 % |
| F7 (mutante) | Sin vaciado: menos de 18 flancos |
| F8 | Sin tiempo muerto: q cambia menos de ±5 % |
| F9 | Paso tres veces menor: diez intervalos difieren menos de un ciclo de reloj, 4 de 4 |
| H1 | Rango alto: los 8 decks sanos y regulares |
| H2 | q del rango alto entre 1,1 y 1,8 veces la del bajo (el nodo trabaja a más tensión) |

Confianza baja en F2 a ff 85 con k = 10 (la fuga del propio calibrador entra ahí), en F4 (no sé cuánto suman las
difusiones) y en H2. F4 y H2 son a ciegas de verdad.

## Reglas

- **Se adopta** el condensador conmutado como calibración del rango bajo si se cumplen F1, F2, F5 y F9 en tanda válida.
  Lo siguiente sería dibujarlo y generar las fases con celdas.
- **Si F2 falla solo en k = 10**, se adopta con suelo en k = 8 y se dice así.
- **Si F1 falla con k ≤ 8**, la idea no se da por buena: se guardan ondas del deck que falle antes de tocar nada.
- F3, F4, F8, H1 y H2 no bloquean: dicen cuánto se puede fiar la escala entre chips y qué hay que dibujar con cuidado.
- **Tanda inválida si** algún deck no acaba en `salida 0` o el testigo no se ve (q sube menos de +2 %).
- Tope: 21600 s por deck (programado en `corre.sh`), cuatro a la vez.

## Incertidumbre, separada

- **Epistémica:** q absoluta depende de un condensador que no está dibujado y de la tensión media del nodo; sin ruido;
  fases ideales.
- **De cálculo:** una colocación del macro; sin desajuste; periodo medio sobre diez intervalos (resolución de un décimo
  de ciclo de reloj).
- **Sin atribuir:** cuánto varía entre chips un condensador de 2 fF hecho con metal; no hay dato en el repo `[?]`.

## Qué no decide

La parte alta del rango alto; el dibujo del calibrador; el generador de fases; el desajuste; si 50 MHz es el reloj que
tendrá el chip (es el de las pruebas del núcleo, `instrument/INTERFACES.md`).

## Humo declarado (antes de sellar)

Un deck fuera de la lista (`humo/bajo_tt27_k3`, k = 3, 6,25 MHz, tt 27) para comprobar que el generador produce un deck
que simula: `salida 0`, 18 flancos a las tres alturas, T × f = 27,8, intervalos 0,989..1,007, 23 min de máquina. Con la
Q de MISFIT-29 eso da q cerca de 3,0 fC: **F4 ya no es a ciegas a tt 27** (el intervalo estaba escrito antes y no se
toca). No se ha corrido ningún deck de la lista.
