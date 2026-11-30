# MISFIT-33 · el núcleo con dos lectores: lector 2 en el segundo puesto y selección de asiento · prerregistro

Estado: **congelado** antes de la corrida oficial. RTL, pruebas funcionales (cocotb, Icarus) y colocación (LibreLane
3.0.14); nada es silicio. Es el primer paso de la tesela: el bloque digital que el ensamblado necesitará.

## Pregunta

¿El núcleo verificado admite el lector 2 como segundo puesto y un registro de selección de asiento sin romper nada de
lo que ya hacía, y el bloque resultante cierra en la colocación con los pines donde los dos macros los esperan?

## Qué cambia

- `instrument/misfit33/misfit_core.v`: el núcleo con un quinto bit de dirección y el registro `SEAT` en 0x10 (bit 6:
  hay asiento elegido; bits 5:0: cuál). Mismo texto que la variante de MISFIT-13, que solo se había compilado.
- `instrument/misfit33/misfit33_core.v`: el bloque. Puesto 0 por el decodificador E7 al macro de XC-19, como en
  MISFIT-04. Puesto 1 directo al lector 2 (`en`, `pre`, `src`, `xa`, `xb`), que ya cumple el contrato (decisión 15).
  Siete líneas de asiento, altas solo con el puesto 1 habilitado. **El quinto bit de dirección entra por `uio[5]`, que
  estaba sin uso:** con ese pin a 0 el mapa de registros es el de siempre.
- No entra todavía: el calibrador (divisor de reloj y fases) ni más de siete asientos.

## Lo que ya vi antes de sellar (desarrollo; no es a ciegas)

Las pruebas se escribieron y se corrieron una vez mientras las depuraba: A 16 de 16, B 3 de 3, mutante 2 de 3 (falla la
de las líneas de asiento). N1 y N2 no son a ciegas. La colocación no se ha corrido.

## Qué se corre (`experiments/misfit33/corre.sh`)

1. **Pruebas** (`instrument/misfit33/test/run.sh`): A = las 13 pruebas de `instrument/test`, el mismo archivo
   (comprobado con `cmp`), más 3 del registro de asiento, sobre el núcleo nuevo con los cuatro puestos de modelo.
   B = el RTL del bloque con el envoltorio del lector 2 y el lazo de modelo en el puesto 1: los tres rangos dan el
   periodo, las líneas de asiento, y un lector quieto mientras se lee el otro. Mutante: cada línea de asiento responde
   al número de la vecina.
2. **Colocación** del bloque con plantilla de pines (los de la tesela arriba; abajo, 15 del macro de XC-19 como en
   MISFIT-04, 6 sobre los pines del macro del lector 2 y 7 líneas de asiento a su izquierda), 161 × 87,04 µm
   (32 filas), metal 4 de señal prohibido por debajo de los 7 µm superiores. **Solo si no cierra limpio**, la misma
   con 36 filas (97,92 µm). Esa secuencia está fijada aquí; no es una enmienda.

**Control:** el núcleo actual de MISFIT-13 (`v0`: cierra limpio en 32 filas, 9069 µm² de celdas, 78,6 % de ocupación al
colocar). «Limpio» como en MISFIT-10 y 13, más los 28 pines inferiores en su sitio.

## Explicaciones aburridas y su chequeo

| Explicación | Chequeo |
|---|---|
| Las pruebas pasan porque no miran lo nuevo | Mutante en la selección de asiento (N2); B usa el RTL del propio bloque |
| El quinto bit rompe el mapa viejo | Las 13 pruebas de siempre, mismo archivo, sobre el núcleo nuevo |
| El bloque cierra porque el flujo movió los pines | Se comprueba la posición de los 28 pines inferiores |
| Cierra por una semilla favorable | No se descarta: una corrida por punto, como en MISFIT-13 |

## Predicciones

Base de cálculo, hecha antes de congelar: el añadido son 7 biestables (unos 175 µm²), la selección de siete líneas
(unos 45), un bit más de dirección en la lectura y el decodificado (unos 120): unos 340 µm², +3,7 % sobre 9069. En
MISFIT-13 el control cerró con 78,6 % de ocupación al colocar y la variante con +5,6 % (83,0 %) no. Esto queda en
torno al 81 %, dentro de la franja que no se ha medido.

| # | Predicción |
|---|---|
| N1 | A: 16 de 16. B: 3 de 3 |
| N2 | Con el mutante falla al menos una prueba de B |
| N3 | **Apuesta, sin base suficiente (la doy al 50 %):** el bloque de 32 filas cierra limpio |
| N4 | Si no, el de 36 filas cierra limpio (ocupación al colocar cerca de 72 %, por debajo del control) |
| N5 | Celdas entre +2 y +7 % sobre el control de MISFIT-13 |

## Reglas

- **Se adopta** el bloque de menos filas que cierre limpio, si N1 y N2 se cumplen.
- **Si no cierra ninguno**, no se prueban más alturas a ciegas: se mira en el log qué falla y se escribe.
- N3 falsa no es un fallo del diseño: dice que el bloque crece cuatro filas. En una tesela 1×2 hay sitio; el número de
  teselas no se decide aquí.
- **Corrida inválida si** las pruebas no llegan a correr o el flujo se corta por el tope de tiempo.
- Tope: 1500 s por corrida del flujo (programado con `gtimeout` en `corre.sh`).

## Incertidumbre, separada

- **Epistémica:** las pruebas son de protocolo con un lazo de modelo; nada eléctrico. Sin simulación a nivel de
  puertas del bloque colocado.
- **De cálculo:** una corrida de colocación por altura, una semilla.
- **Sin atribuir:** cuánto del margen de MISFIT-13 venía de que allí los pines los colocó el flujo `[?]`.

## Qué no decide

El ensamblado de la tesela (macros, alimentación, cables de las líneas de asiento, LVS del conjunto, precheck), el
calibrador en el núcleo, 64 asientos, el número de teselas.
