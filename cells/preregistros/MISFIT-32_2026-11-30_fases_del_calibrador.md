# MISFIT-32 · qué le pide el calibrador a sus fases, y un generador de fases de celdas · prerregistro

Estado: **congelado** antes de correr ningún deck de la lista. Modelo (ngspice 44.2, PDK 8afc8346): macro extraído de
MISFIT-29 y `r2cal` extraído de [MISFIT-31](../../experiments/misfit31/RESULTADOS.md); el generador de fases va en
esquema con el SPICE de librería. Nada es silicio ni layout nuevo.

## Pregunta

Hasta ahora las tres fases del calibrador han sido fuentes ideales (flancos de 100 ps, 1 ns de tiempo muerto). En
MISFIT-30, quitar el tiempo muerto subió la carga por paquete un 3 a 4 %, y ese error no se ve desde el chip.
¿Cuánto cambia el paquete con el tiempo muerto, la pendiente de los flancos y el desfase de la fase complementaria,
dentro de lo que unas celdas pueden dar? ¿Y un generador hecho con celdas de librería deja el paquete donde estaba?

## El generador que se prueba

`and2_1` (reloj y permiso) → `inv_1` → dos `nor2_1` cruzadas, cada una realimentada por la otra a través de un
`dlygate4sd3_1`; `inv_1` para la fase complementaria. Con el permiso a 0 queda p1 = 0 y p2 = 1 (isla a masa). El no
solape sale de la topología: una fase solo puede subir cuando la otra, retrasada, ya ha bajado.

## Lo que ya vi antes de sellar (exploración; no es a ciegas)

- El generador solo, sin calibrador (`experiments/misfit32/explora/gen.txt`): tiempos muertos a media altura de
  0,39 a 0,76 ns con `dlygate4sd3_1` y de 0,20 a 0,42 ns con `dlygate4sd1_1` (tt 27, ss 85, ff −40); la fase
  complementaria llega 50 a 90 ps después. Por eso elijo `dlygate4sd3_1`. La parte de T5 sobre tiempos muertos no es a
  ciegas.
- Un deck de humo con el generador (`humo/gen_tt27_k3`, fuera de la lista) corre mientras escribo; se anota abajo.

## Tautologías y puntos ciegos declarados

- El SPICE de las celdas `sc_hd` no lleva parásitos (memoria del proyecto): los retardos reales serán mayores, así
  que los tiempos muertos reales serán mayores que los de aquí. Va en la dirección segura, pero los números absolutos
  de tiempo muerto de esta tanda no valen como dato del chip.
- Las fases llegan al calibrador sin cable (5 fF a masa en cada una): un desfase de ruta entre p1 y p2 mayor que el
  tiempo muerto rompería el no solape y esta tanda no lo vería. Lo cubre en parte el grupo `dt` (hasta 0,2 ns).
- Todo es por paquete: nada de esto se podrá comprobar en el chip con la prueba de linealidad.

## Qué se corre (`gen32.py`, 19 decks, puesto `COARSE`, rango bajo)

| Grupo | Decks | Qué es |
|---|---|---|
| `dt` | 9 | tiempo muerto 0 (testigo), 0,2, 0,5, 2 y 4 ns a tt 27; 0,2 y 4 ns a ff −40 y ss 85. k = 4 (3,1 MHz) |
| `ed` | 2 | flancos de 0,3 y 1,0 ns (tt 27, k = 4) |
| `sk` | 2 | fase complementaria desplazada +0,2 y −0,2 ns (tt 27, k = 4) |
| `gen` | 6 | fases del generador de celdas: 4 esquinas a k = 4, y tt 27 y ss 85 a k = 0 (50 MHz) |

**Referencia:** el mismo puesto con las fases ideales de MISFIT-31 (misma esquina, misma k). **Control:** calibración
con fuente ideal de MISFIT-29. **Testigo:** tiempo muerto 0.

## Explicaciones aburridas y su chequeo

| Explicación | Chequeo |
|---|---|
| El análisis no ve cambios de fase | Testigo sin tiempo muerto (T6) |
| El generador solapa en alguna esquina | Tiempos muertos medidos en cada deck `gen` (T5) |
| Sale igual porque a 3 MHz todo sobra | Dos decks `gen` a 50 MHz |

## Predicciones

| # | Predicción |
|---|---|
| T1 | Tiempo muerto 0,5, 2 y 4 ns a tt 27: q dentro de ±1 % de la referencia |
| T2 | Tiempo muerto 0,2 ns en tres esquinas: ±2 %; 4 ns a ff −40 y ss 85: ±1 % |
| T3 | Flancos de 0,3 y 1,0 ns: ±2 % |
| T4 | Fase complementaria desplazada ±0,2 ns: ±1,5 % |
| T5 | Generador de celdas, 6 decks: sanos, regulares, contador en su flanco, los dos tiempos muertos ≥ 0,15 ns a media altura, q dentro de ±3 % de la referencia |
| T6 (testigo) | Sin tiempo muerto: q sube entre +1,5 y +6 % |

Confianza baja en T3 con flancos de 1 ns (la bajada de una fase acaba justo cuando empieza la subida de la otra) y en
T5 a 50 MHz.

## Reglas

- **Se adopta** este generador como especificación de las fases si se cumplen T1 y T5 en tanda válida. Colocarlo y
  extraerlo es el paso siguiente; hasta entonces es un esquema.
- **Si T5 falla** solo en q (fuera de ±3 % sin solape), no se rechaza el generador: se anota cuánto mueve la escala.
  Si falla por solape o por decks no sanos, se rechaza.
- T2, T3, T4 no bloquean: fijan los márgenes que el dibujo tendrá que respetar.
- **Tanda inválida si** algún deck no acaba en `salida 0` o el testigo no se ve (q sube menos de +1 %).
- Tope: 21600 s por deck (programado en `corre.sh`), cuatro a la vez.

## Incertidumbre, separada

- **Epistémica:** celdas sin parásitos; reloj ideal; sin ruido; sin cable entre generador y calibrador.
- **De cálculo:** un puesto, una frecuencia para casi todo, sin desajuste.
- **Sin atribuir:** el desvío a ff 85 de MISFIT-31 sigue sin causa; aquí no se mira.

## Qué no decide

Dónde se coloca el generador (núcleo o bloque del lector), su extracción, la unión física de `r2cal` con el macro, el
rango alto por encima de 200 nA.

## Humo declarado (antes de sellar)

`humo/gen_tt27_k3` (generador de celdas, k = 3, tt 27, fuera de la lista): `salida 0`, 18 flancos a las tres alturas,
T × f = 24,30, tiempos muertos de 0,52 y 0,54 ns, fase complementaria 76 ps después. En MISFIT-31 el mismo puesto con
fases ideales dio T × f = 24,7 a k = 4, así que el paquete parece subir del orden de 1,6 % con el generador: **T5 ya no
es a ciegas a tt 27** (su intervalo estaba escrito antes y no se toca). Con este log comprobé que el análisis lee bien
los tiempos muertos. No se ha corrido ningún deck de la lista.
