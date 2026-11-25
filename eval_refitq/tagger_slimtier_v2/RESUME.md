# Resume note: slim-tier tagger run 2 (TTbar + H→ττ)

State on 2026-11-03 12:40 IST: **done.**
- **Job:** 20261103T043835Z-tagger-slimtier-v2-67071, 10:08–12:34 IST, exit 0, status ok.
- **Code:** branch tagger-slimtier at 686cfcb, in the worktree ~/smartpixels/ngtagger-train-tagger. The lane ran it
  from its frozen copy.
- **Pre-registration:** PLAN.md in this folder.
- **Results:** results_ttbar_htt/ (summary.json, selection.json, tagger_sp.pdf); copies of the same files sit in this
  folder.
- **Caches:** cache/ (jet caches, per-sample inventories, frozen 2026-11-03 10:11 / 10:12 IST). Predictions are in
  preds/, models in models/, logs in logs/ (run.log is the step log).

To rerun only the analysis:
`TAGGER_SP_TIER=slim TAGGER_SP_OUT=<this folder> python eval_refitq/tagger_sp/analyze.py --boot 300`.
Run it through the lane, from the worktree.

Things to know:
- **Never run the "build" or "all" phase here** unless a re-freeze is wanted: it re-scans the SD card.
- **Keys, splits and pairing are per sample.** TTbar's split equals the first slim-tier run's (the same 1,693 test
  events).
- **The menu working point** is set on both samples' IIII test jets (udsg fake rate 0.455).
