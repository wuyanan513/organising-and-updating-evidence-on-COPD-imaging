# Data for Figures 3 and 5

The CSV contains weekly counts from the twelve-run replay. Its cumulative column counts new unique records. With Python, ReportLab, pypdfium2, Pillow and a locally licensed copy of Arial, run `python draw_fig3.py --font-dir FONT_DIRECTORY --output OUTPUT_DIRECTORY` to regenerate Figure 3. Set the font directory to the folder containing arial.ttf and arialbd.ttf.

The JSON file contains the eight pooled positive-class F1 estimates and pointwise intervals used in Figure 5. The interval bounds belong to individual methods. The interval for the D-minus-cue contrast uses paired article resampling and cannot be calculated by subtracting those bounds. See the article-sample inputs in ../evidence_benchmarks/data/. Fonts and third-party articles are obtained separately.
