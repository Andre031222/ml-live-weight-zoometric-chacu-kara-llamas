# Nested cross-validation

Run from this folder. The data are read from `../../01_DATA/` or from the path in `LLAMAS_XLSX`.

```bash
python -m venv venv && venv/bin/pip install -r requirements.txt
./run_r1.sh
```

`nested.py <strategy> <repeats> <models>` accepts these environment variables:

| Variable | Use |
|---|---|
| `LLAMAS_JOBS` | parallel processes |
| `LLAMAS_TAG` | suffix of the output file |
| `LLAMAS_DATASETS` | datasets to run, separated by a vertical bar |
| `LLAMAS_THR` | threshold of the robust z rule (8 by default) |
| `LLAMAS_DROP` | record numbers to leave out |
| `LLAMAS_OUTER=age` | holds out one age class at a time |
| `LLAMAS_GROUP` | tolerance in cm; animals of a cell whose twelve measurements agree within it stay in the same fold |

Animal-level output is written to `out/`, which is never committed.
