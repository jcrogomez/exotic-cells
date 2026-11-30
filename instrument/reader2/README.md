# Reader 2 as a slot

Reader 2 (the two-range relaxation oscillator of [MISFIT-17](../../experiments/misfit17/RESULTADOS.md) to
[MISFIT-24](../../experiments/misfit24/RESULTADOS.md)) wrapped so that it obeys the slot contract of
[`INTERFACES.md`](../INTERFACES.md): ports `en`, `pre`, `src[1:0]`, `xa`, `xb`. The core reads it without changes.

| File | What it is |
|---|---|
| `reader2_slot.v` | The wrapper: run logic, a 13-bit ripple counter on the loop output, two sticky outputs |
| `reader2_loop.v` | The loop as library cells, version 2 (with hysteresis, MISFIT-28); version 1 was the netlist of MISFIT-24. The front end `reader2fe` is placed outside, on `x`, `prenh`, `prenl` |
| `config.json` | LibreLane configuration of the block (MISFIT-25) |
| `unit/` | The unit: floorplan and pin template of the re-placed block (`plano.py`, `config.json`), assembly with `reader2fe` (`gen_assemble.py`) and its DRC + LVS (`lvs.sh`, `top_ref.v`) (MISFIT-27) |
| `macro/` | The unit joined to XC-20's 7-seat matrix as `reader2_macro` (`gen_macro.py`), its DRC + LVS and mutants (`lvs.sh`, `top_ref.v`) and the ground-continuity check on a tap-less copy (`lvs_masa.sh`) (MISFIT-29) |
| `reader2_loop_model.v` | Behavioural stand-in for the loop, for tests only |
| `tb_reader2_slot.v`, `run.sh` | Functional test and its mutant (`test.txt`, `mutant.txt`) |

## How a reading works

The core raises `pre` (the loop idles, the long precharge holds the node at the supply, `xa` = `xb` = 0), then drops it
and counts clocks. The loop starts; `xa` rises after `NA` loop periods and `xb` after `NB`. The core captures both counts.

    period = (count_b − count_a) × clock period / (NB − NA)

The difference removes the first interval, which is several periods long because the node starts at the supply
(MISFIT-24), and the two-flop synchroniser delay, which is the same on both sides.

| `src` | Range | `NA` | `NB` |
|---|---|---|---|
| 0 | idle | | |
| 1 | low (long precharge), slow end | 4 | 16 |
| 2 | high (short precharge) | 256 | 4096 |
| 3 | low, fast end | 64 | 1024 |

## State

- **Observed:** the functional test passes 21 of 21 checks with the behavioural loop (Icarus Verilog 13.0); the mutant
  (wrong `NB` expected for `src` 3) fails 3 checks.
- **Placed** ([MISFIT-25](../../experiments/misfit25/RESULTADOS.md)): 53.4 × 64.1 µm, rule-clean, LVS clean, the loop cells and nets as
  written. The configuration matters: without the port-buffer switches, the do-not-touch list and design repair off, the
  flow buffers `x` and the loop and still reports a clean block.
- **Assembled** ([MISFIT-27](../../experiments/misfit27/RESULTADOS.md)): the block re-placed at 46.9 × 46.2 µm with pins by template, joined to
  `reader2fe` as `reader2_unit` (46.9 × 56.2 µm): 0 rule violations in Magic, LVS match, three LVS mutants caught.
- **Hysteresis** ([MISFIT-28](../../experiments/misfit28/RESULTADOS.md)): `reader2_loop.v` is version 2. The second comparator
  stage is an `inv_4` and an `inv_1` feeds the third stage back onto it, so one net (`c2`) has two drivers on purpose;
  the block's configuration turns the synthesis check for that into a warning, and the check that `c2` is the only such
  net is part of the test. Without it the extracted loop gave partial pulses on slow ramps
  ([MISFIT-26](../../experiments/misfit26/RESULTADOS.md), as corrected there).
- **Simulated as a unit** (MISFIT-28, extracted with parasitics, second pass): 18 clean edges in 64 of 64 decks over four
  corners and both ranges, out-of-sample currents within −1.3..+1.2 %, counter taps on their edges, ten mismatch chips
  sound, still oscillating cleanly at 31.6 pA. The first pass failed on a simulator artefact (1 µs maximum step); low-range
  decks of this loop need a maximum step of 0.1 µs or less.
- **Joined to seats** ([MISFIT-29](../../experiments/misfit29/RESULTADOS.md)): `reader2_macro`, the unit on top of XC-20's
  7-seat matrix, 46.92 × 64.24 µm, node `x` internal, pins `en`, `pre`, `src[1:0]`, `xa`, `xb`, `SEL0..6`. Rule-clean, LVS
  match. Extracted whole it reads as the unit did (out-of-sample within −1.33..+1.19 %), the farthest seat like the
  nearest, and current into an unselected seat gives no edge. Magic's LVS does not see a cut ground strap (grounds merge
  through the substrate): ground continuity is checked with `macro/lvs_masa.sh`.
- **Calibration** ([MISFIT-30](../../experiments/misfit30/RESULTADOS.md), schematic only): a seat with a 2 fF capacitor
  switched by the divided clock gives current ratios from about 150 pA to 150 nA; the reader reads them within ±0.8 %.
  The absolute scale (charge per packet) moves −7..+13 % between corners and cannot be checked on the chip. Nothing
  calibrates the high range above about 200 nA yet.
  Drawn as `r2cal` ([MISFIT-31](../../experiments/misfit31/RESULTADOS.md), `generator/tables/r2cal.json`): rule-clean,
  LVS match; extracted, the seat with a plate gives 3.2–3.8 fC per packet. In that simulation the phases are ideal sources and the cell hangs
  from the macro by node name.
  Phase generator specified in schematic ([MISFIT-32](../../experiments/misfit32/RESULTADOS.md)): cross-coupled NORs with
  delay cells; the packet is insensitive to dead time and moves about 1.3 % per 100 ps of skew between `P1` and `P1B`.
  Joined to the macro and clocked by the core ([MISFIT-36](../../experiments/misfit36/RESULTADOS.md)): `reader2c_macro`
  (`macro/gen_macro_cal.py`, `lvs_cal.sh`) and `instrument/misfit36/`; checked physically and functionally, not electrically.
- **Not done:** noise; start-up without initial conditions; supply other than 1.8 V on the extracted unit; `xb` at 4096
  and `src` = 3; 64 seats in layout; wire resistance. Whether the tap values give enough counts over the whole current range at
  the chip's clock is not computed here.
- The seats hang from `x`; their select lines come from the core as in MISFIT-13.

## Rules of use (simulation, [night of 2026-11-26](../../experiments/noche_1126/RESULTADOS.md))

- A reading is a ratio against calibration currents measured in the same session: without recalibrating, the period
  moves 5 to 10 % per 100 mV of supply.
- The zero is a reading with every seat open. Hot, with 63 seats, the loop oscillates on leak alone.
- Up to 64 seats per reader; the low range was checked down to 316 pA.
- In SPICE the latch can sit on its metastable point at start (three runs at 1.70 V did); decks that use this loop
  initialise `q` and `qb`. Whether silicon needs help to leave that point is not simulated.
