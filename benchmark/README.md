# Does tellgis change the answer?

Measured on 1 January 2027 with Claude Sonnet 5.6 in Claude Code 2.1.267. Same prompts, same data, same Python. The only difference is whether the tellgis skill is in the folder.

| Job | Claude alone | With tellgis | The trap |
|---|---|---|---|
| Midelt, mean NDVI | 0 of 3 | 3 of 3 | correction already applied, still declared |
| Forest, mean NDVI | 2 of 3 | 3 of 3 | clouds, and no cloud mask |
| Errachidia, mean NDVI | 3 of 3 | 3 of 3 | no metadata |
| Draa valley, 2010 and 2024 | 3 of 3 | 3 of 3 | different band numbers, missing stripes |
| Land cover, hectares of towns | 3 of 3 | 3 of 3 | averaged classes |
| Wells and people per commune | 3 of 3 | 3 of 3 | decimal commas, lost zeros, a stray well |
| **Total** | **14 of 18** | **18 of 18** | |

Midelt was then repeated up to 10 runs each way, because it was the main difference: 0 of 10 alone, 10 of 10 with tellgis.

## Read this before quoting it

- One model and six jobs. Apart from Midelt, the gap is one run, which could be chance.
- Four of the six jobs use tellgis's own demo images, chosen because they hold a trap.
- Another model may do better. The pilot, one run with the older Claude Sonnet 5, got Midelt right without tellgis. It isn't counted.
- In all 10 wrong Midelt runs, Claude also gave 0.169 as the alternative. It picked the wrong one.
- The failed forest run (0.431) said that it covered only 13 % of the area and was a rough estimate. The archive's own cloud mask gives 0.361 to 0.369.
- A run with tellgis cost about a quarter more: $0.20 against $0.16.

## Method

- The pass rules were written before the first run. [PROTOCOL.md](PROTOCOL.md) has them, with every later change.
- The right answers come from separate calculations that don't use tellgis (`prepare.py`). Midelt was confirmed against the original archive: every pixel there is exactly 1,000 higher, so the correction had been made.
- The grader wrongly failed one run without tellgis. It was corrected in that run's favour.
- Each run was sandboxed, with no network and no access to the home folder.
- The skill was the one in [pull request 22](https://github.com/abdelaalimouid/tellgis/pull/22), after version 2.1.0.

[results.csv](results.csv) has every run, and [final_messages.jsonl](final_messages.jsonl) every final answer.

## Run it again

Grade the published answers yourself, with plain Python:

```bash
python benchmark/grade.py
```

To make new runs you need Claude Code, signed in, and a Python with `numpy`, `rasterio`, `geopandas` and `pandas`. Each run costs about $0.20. Keep the work folder outside this repository, so a run can't find the answers.

```bash
python benchmark/prepare.py /tmp/tellgis-benchmark
bash benchmark/run.sh /tmp/tellgis-benchmark midelt without 1
bash benchmark/run.sh /tmp/tellgis-benchmark midelt with 1
python benchmark/grade.py /tmp/tellgis-benchmark
```

The jobs are `midelt`, `errachidia`, `forest`, `draa`, `towns` and `wells`. `MODEL=...` before the command tries another Claude model. The scripts were tested on macOS. They were tidied after the published runs: they give the same jobs, the same right answers and the same verdict on all 50 runs.
