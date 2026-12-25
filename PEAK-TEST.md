# Which J014 boundary repeats?

[Donetsk 122 by Jeroen Akkermans](https://www.flickr.com/photos/jeroenakkermans/14728386872/) shows a dark opening, a lighter patch and a thinner dark streak beside a bright border. In the [J014 enlargement](evidence/peak-test/J014.png), cyan follows the right edge of the dark opening and gold follows the bright border farther right. Median separation at stations 24–32 is 10.2 native pixels. The images pair a pixel enlargement with the σ 1.3 traces. Colours follow the J014 candidates into [J012](evidence/peak-test/J012.png) and [J015](evidence/peak-test/J015.png).

I held J007 rays fixed and selected each J014 peak by signed contrast across four pixels along the projected ray. I searched local heights from 0.100 to below 0.330 for gold and 0.330 to below 0.600 for cyan, step 0.001. These exploratory bands separate the observed peaks. I also widened the second search to below 0.800. The other views were sampled directly at each candidate height.

| Stations | Blur σ in px | Gold wins J014 | Gold clears +40 in both other views | Cyan clears +40 in both |
|---|---:|---:|---:|---:|
| 24–32 | 0.8 | 6/9 | 9/9 | 0/9 |
| 24–32 | 1.3 | 6/9 | 9/9 | 0/9 |
| 24–32 | 2.0 | 4/9 | 9/9 | 0/9 |
| 33–38 | 0.8 | 5/6 | 6/6 | 0/6 |
| 33–38 | 1.3 | 4/6 | 6/6 | 0/6 |
| 33–38 | 2.0 | 3/6 | 5/6 | 0/6 |

At σ 1.3 the first segment has median J012/J015 contrast 105/120 for gold and 25/−0.5 for cyan. Two switches at 29 and 32 under heavier smoothing change which branch holds the median. On the extension the gold heights descend from 0.247 to 0.222 and median transferred contrasts are 107/92 versus 6/−2. The earlier 0.500 ceiling missed competing peaks at 0.522 and 0.543 which win stations 34 and 35. At 37–38 cyan reaches the search limit and is poorly defined. Widening the band can pick unrelated edges but still yields no paired +40 passes. At σ 2 station 38 gold falls to +35 in J015.

These are correlated samples. J012 and J015 already contributed to the prior P10 reconstruction. The test favours gold as the boundary shared with J007. It cannot identify material, exclude occlusion of the other boundary, or establish motion.

Run `python scripts/peak-test.py` with NumPy and OpenCV after the skin-map and lip-top data exist. It imports projection and contrast routines from `five.py` and checks native crop hashes. [Per-station results](evidence/peak-test/branches.csv) use skin-map crop pixels, right for gold, left for cyan and wide for the sensitivity check.
