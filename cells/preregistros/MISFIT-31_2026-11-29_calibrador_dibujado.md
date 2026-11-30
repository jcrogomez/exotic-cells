# MISFIT-31 · el calibrador dibujado: dos puestos de condensador conmutado, extraídos · prerregistro

Estado: **congelado** antes de la pasada física oficial y de la tanda. Dibujo, verificación y modelo (Magic, KLayout,
netgen, ngspice 44.2, PDK 8afc8346); nada es silicio.

## Pregunta

[MISFIT-30](../../experiments/misfit30/RESULTADOS.md) adoptó el condensador conmutado con un condensador ideal de 2 fF.
¿El calibrador dibujado con el generador, extraído, se comporta como aquel? ¿Y un segundo puesto sin placa da paquetes
más finos (más paquetes por ciclo, menos escalón) sin perder la linealidad?

## Qué se dibuja

Tipo nuevo del generador, `calseat` (`generator/matrix.py`, tabla `generator/tables/r2cal.json`): por puesto, una puerta
de paso entre el nodo y una isla (nfet y pfet de 0,42/0,15; el pfet en su pozo, a VDD), un nfet de la isla a masa, y
opcionalmente una placa de polisilicio en la isla bajo una placa de li a masa. **El condensador no es un dispositivo:**
es la capacidad de cableado y de uniones de la isla. Dos puestos: `FINE` (sin placa) y `COARSE` (placa de 3,2 µm).
Tres pines de fase por puesto.

## Lo que ya vi antes de sellar (exploración; no es a ciegas)

- Tres pasadas de dibujo (`experiments/misfit31/explora/`): v0 con una violación (pozo de 0,78 µm de alto), v1 limpia con
  placa de 4,0 µm (2,44 fF de cableado isla–masa), v2 con placa de 3,2 µm: 0 violaciones en Magic y en los dos decks de
  KLayout, LVS coincide, **2,054 fF** con placa y **0,163 fF** sin ella. P1 y P3 no son a ciegas.
- Un deck de humo del puesto fino (`humo/fino_tt27_k3`, k = 3, fuera de la lista) está corriendo mientras escribo esto;
  su resultado se anota abajo antes de sellar. G4 se escribió antes de verlo.

## Punto ciego declarado (antes de correr)

El LVS no puede ver la placa: quitarla o cambiarla deja el mismo netlist. Lo único que la vigila es el número de la
extracción (P3) y, en el chip, la razón entre los dos puestos (G5). Tampoco hay mutante de masa cortada aquí: el punto
ciego del sustrato de MISFIT-29 sigue valiendo para esta celda y se cubrirá cuando se una al macro.

## Qué se corre

1. **Físico** (`corre_fisico.sh`): generar, reglas en Magic y en los dos decks de KLayout, LVS, dos referencias
   alteradas (fases P1/P2 cruzadas en un puesto; pozo del pfet a masa), capacidad de cableado de cada isla.
2. **Eléctrico** (`gen31.py`, 28 decks): el `r2cal` extraído colgado del macro extraído de MISFIT-29 por el nombre del
   nodo (sin cable entre los dos), rango bajo, fases ideales como en MISFIT-30.

| Grupo | Decks | Qué es |
|---|---|---|
| `c` | 12 | conmuta `COARSE`, 4 esquinas × k = 8, 4, 0 (195 kHz, 3,1 MHz, 50 MHz); `FINE` parado |
| `fn` | 12 | conmuta `FINE`, lo mismo; `COARSE` parado |
| `idle` | 4 | los dos parados, 3,16 nA por el puesto 0 de la matriz |

**Control:** calibración con fuente ideal de MISFIT-29; q = I_eq / f. **Referencia** del puesto grueso: el esquema de
MISFIT-30, misma esquina y misma k. **Testigo:** el puesto con placa frente al que no la tiene.
No se repite el control de convergencia en el paso (en MISFIT-30 dio 0,024 ciclos con tope de 1; mismo paso aquí).

## Explicaciones aburridas y su chequeo

| Explicación | Chequeo |
|---|---|
| El análisis no distingue un condensador de otro | Los dos puestos deben dar cargas distintas (testigo, ≥ 1,5 veces) |
| El LVS pasa con cualquier cosa | Dos referencias alteradas (P2) |
| El dibujo añade fuga o carga al nodo | Grupo `idle` (G6) |
| El puesto parado estorba al que conmuta | En cada deck hay uno parado; se ve en G1 y G2 |

## Predicciones

| # | Predicción |
|---|---|
| P1 | `r2cal`: 0 violaciones en Magic y en los dos decks de KLayout, LVS coincide, sin errores de propiedad |
| P2 | Las dos referencias alteradas: el LVS no coincide |
| P3 | Cableado isla–masa: 0,10..0,25 fF sin placa y 1,85..2,25 fF con placa |
| G1 | Los 24 decks: 18 flancos limpios, regulares (cada intervalo a menos de un ciclo de reloj o 3 % de la media), contador en su flanco |
| G2 | q igual en las tres frecuencias dentro de ±3 %, por puesto y esquina (8 de 8) |
| G3 | Puesto grueso dibujado: q entre 1,00 y 1,20 veces la del esquema de MISFIT-30, 12 de 12 |
| G4 | Puesto fino: q a tt 27 entre 0,8 y 1,6 fC |
| G5 | La razón grueso / fino cambia menos de 5 % entre las cuatro esquinas |
| G6 | Parados: periodo dentro de ±0,5 % del de MISFIT-29 a tt 27, ff −40 y ss 85; a ff 85 entre −1,5 y −0,5 % (dos puestos fugando, el doble que en MISFIT-30) |

Confianza baja en G5 (el puesto fino es casi todo unión, que cambia con la esquina de otra forma que la placa) y en G2
del puesto fino a ff 85 con k = 8 (un paquete menor pesa menos frente a la misma fuga).

## Reglas

- **Se adopta** `r2cal` como dibujo del calibrador si se cumplen P1, P2, G1 y G2 en tanda válida.
- **Si G2 falla solo en el puesto fino**, se adopta el grueso y el fino queda como experimental en el chip.
- **Si G6 falla por arriba** (más de 1,5 % a ff 85), el calibrador necesita interruptores de menos fuga antes de unirse al
  macro; se dice y no se une.
- G3, G4 y G5 no bloquean: dicen cuánto se parece el dibujo al esquema y si la razón entre puestos sirve de vigilancia.
- **Tanda inválida si** algún deck no acaba en `salida 0` o el puesto con placa no da al menos 1,5 veces la carga del otro.
- Tope: 21600 s por deck (programado en `corre.sh`), cuatro a la vez.

## Incertidumbre, separada

- **Epistémica:** extracción de Magic solo de capacidades; fases y reloj ideales; sin ruido; q absoluta no comprobable.
- **De cálculo:** una colocación; sin desajuste; sin cable entre calibrador y macro; tres frecuencias por puesto.
- **Sin atribuir:** cuánto se parece la capacidad extraída de una placa de 6 µm² a la del silicio `[?]`.

## Qué no decide

El generador de fases en celdas, la unión física con el macro (y su masa), el rango alto por encima de 200 nA.

## Humo declarado (antes de sellar)

`humo/fino_tt27_k3` (puesto fino, k = 3, tt 27, con la extracción de `explora/r2cal_v2`): `salida 0`, 18 flancos a las
tres alturas, T × f = 66,000 (enganchado a un entero), 12 min de máquina. Con la Q de MISFIT-29 eso da q cerca de
1,27 fC: **G4 ya no es a ciegas** (su intervalo estaba escrito antes y no se toca). No se ha corrido ningún deck de la
lista ni la pasada física oficial.
