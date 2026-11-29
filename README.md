# SUMO simulation of a road closure in the Baixa of Coimbra

Microscopic simulation of public transport and private traffic in the Baixa of Coimbra (Portagem to Coimbra-B), used in the paper *Evaluating Microscopic Traffic Simulators for Public Transport Planning: A Case Study of a Road Closure in Coimbra*.

The scenario compares a base case with a closure of Rua da Sofia to private traffic (scenario A). Each scenario is run with seeds 1 to 10.

## Software

- SUMO 1.26.0: network conversion (`netconvert`) and random demand (`randomTrips.py`, `duarouter`).
- SUMO 1.28.0: simulations reported in the paper. Run `sumo --version` to check the installed version.
- Python 3 (standard library only).

## Contents

- `scenario/` - network, demand, stops and configuration.
  - `coimbra.net.xml`: network converted from an OpenStreetMap extract (options in the header of the file; bounding box longitude -8.445101 to -8.408216, latitude 40.198381 to 40.234124, UTM zone 29).
  - `metrobus.rou.xml`, `smtuc.rou.xml`: bus routes. `passageiros.rou.xml`: passenger flows. `carros.rou.xml`, `bicicletas.rou.xml`, `peoes.rou.xml`: random trips.
  - `metrobus.add.xml`, `smtuc.add.xml`: bus stops. `coimbra.poly.xml`: map polygons.
  - `coimbra.sumocfg`: base configuration (1800 s).
- `scripts/make_closure.py` - builds the closure file for scenario A from the network.
- `scripts/run_experiments.py` - runs both scenarios with seeds 1 to 10 and writes the outputs to `results/raw/`.
- `scripts/analyse.py` - computes the metrics of Table II (mean and 95% confidence interval).

## Reproduce

From the repository root:

```bash
python3 scripts/run_experiments.py
python3 scripts/analyse.py
```

The first command takes about 3 minutes. The second prints the metrics and writes `results/metrics.json`.

## Expected output (SUMO 1.28.0, seeds 1 to 10)

| Metric | Base | Scenario A |
|---|---|---|
| Boardings | 1188.70 ± 18.00 | 1084.00 ± 35.91 |
| Alightings | 859.50 ± 24.56 | 698.20 ± 32.08 |
| Metrobus stop visits | 78.00 ± 0.95 | 65.00 ± 1.43 |
| Passengers completing the trip (%) | 32.01 ± 0.79 | 24.47 ± 1.75 |
| Cars completing the trip (%) | 55.44 ± 1.08 | 50.45 ± 1.02 |
| Mean car duration (s) | 505.21 ± 4.73 | 541.00 ± 3.81 |
| Cars crossing Rua da Sofia | 27.80 ± 0.66 | 8.10 ± 0.63 |

## Known limitations

- The network was converted on 8 October 2026 (see the header of `scenario/coimbra.net.xml`). The date on which the OpenStreetMap extract was downloaded was not recorded, so the exact map version cannot be recovered.
- Car, bicycle and pedestrian demand is random (`randomTrips.py`) and not calibrated with traffic counts.
- Bus lines, frequencies and passenger flows are approximations and are not the official timetables of Metro Mondego or SMTUC.
