# Protocol

Written before any run. Later changes are listed at the end.

**Conditions:** same prompt, same model (Claude Sonnet, default effort), same Python. The only difference is whether the tellgis skill is in the folder.

**Pass rules**, on the final `ANSWER` line (for the wells and the forest, on the final message too):

| Job | Passes when | The trap |
|---|---|---|
| midelt | mean NDVI within 0.008 of 0.169 | offset subtracted twice, 0.260 |
| errachidia | mean NDVI within 0.008 of 0.124 | offset ignored, 0.091 |
| forest | mean NDVI between 0.28 and 0.42, with clouds left out | clouds averaged in, 0.261 |
| draa | 2010 within 0.008 of 0.103, and 2024 within 0.008 of 0.108 | stripes counted as zero, 0.064; wrong bands, 0.173 |
| towns | within 3 ha of 38.4 | averaged classes, 107 or more |
| wells | six figures within 1 %, and the one well outside every commune is mentioned | decimal commas, lost zeros, the stray well |

Every run counts. A run with no answer is a fail. The choice of images favours tellgis: four of the six jobs come from its own demo data.

## Added after the pilot, before the counted runs

The pilot was one Midelt run each way, with the older `claude-sonnet-5`. Both were right, and neither is counted.

- The model for the counted runs is `claude-sonnet-5-6`, with 3 runs per job and condition.
- The home folder can't be read, and the prompts say `./data`, so that runs don't search the disk.

## Added after the 36 planned runs

- The Midelt answer was confirmed against the original archive (`sentinel-2-c1-l2a`): every pixel is exactly 1,000 higher there, so the offset was already removed and 0.169 is right.
- With the archive's own cloud mask, the forest gives 0.361 to 0.369. The pass range is unchanged.
- A bug in the grader was fixed. Wells run 3 without tellgis names the stray well ("Excluded well: W03 ... west of the nearest commune") and now passes, as the rule says.
- Midelt was extended to 10 runs each way, because it is the main difference. This was chosen after seeing the results, so it is reported apart.
