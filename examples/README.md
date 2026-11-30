# Synthetic Example

`example_displacement_data.xlsx` contains displacement values sampled from known quadric surfaces at the same P0–P8 coordinates used for the manuscript data. It is not experimental data. The three groups cover all four deformation modes:

| Group | T0 | T10 | T20 | T30 |
|---|---|---|---|---|
| S1 | Flat | Synclastic | Synclastic | Synclastic |
| S2 | Flat | Monoclastic | Synclastic | Synclastic |
| S3 | Flat | Synclastic | Anticlastic | Anticlastic |

The `Simulation` sheet contains one final state each for S1 and S3.

Run from the repository root:

```bash
python main.py --config examples/example_config.json
```

The results are written to `examples/example_results/`.
