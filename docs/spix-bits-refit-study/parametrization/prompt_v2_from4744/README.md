# Parametrization for the upward scan from 4/7/4/4 (prompt collection)

Same form, code and fit as `../prompt_v2/` (its README describes the files and the helper), fitted on the per-track scan
`p4` (the five scan files, prompt collection): the 14 quantization scenarios `y7_up_*` = 4/7/4/4 with one of x, beta,
alpha raised (x 5-9 bits and unquantized; beta and alpha 5-7 bits and unquantized), y held at 7 bits. 4/7/4/4 itself
(`up_y_7b`) is in `../prompt_v2/`. `heads/per_quantization_enlarged/` holds each scenario's track-quality heads retrained
on the enlarged sample; `puppi_dxy_lut_prompt.json` and `heads/detector/SmartPixels/IIII` are copies of prompt_v2's (they do
not depend on the quantization scenario).
Used by the tagger study through TAGGER_SP_PARAM_DIR. Results: `results/ptcap/tagger_1d_scan_from_4744_prompt.md`.
