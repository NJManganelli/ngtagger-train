## Reading (b efficiency at the 10 % light-jet fake rate)

- Start-radius head (reduced form), added to candidates + track-quality heads: positive at every point and detector
  scenario, +0.03 to +0.08 (errors 0.010 to 0.026; one entry, 4/4/4/4 IAAA, has an error of 0.053 from the trial spread).
  With the outer tracker only (IIII, reference) it is +0.007 ± 0.024: nothing there.
- Track-quality heads alone, added to the candidates: +0.01 to +0.07 with errors of 0.012 to 0.054; clearly positive at some
  points (4/7/4/4: +0.044 to +0.051, errors 0.016 to 0.017) and within one to two errors of zero at others (4/7/4/6: +0.008
  to +0.031, errors 0.016 to 0.026). With the outer tracker only: -0.007 ± 0.015.
- Raw track quantities, added to candidates + track-quality heads: +0.01 to +0.05, errors 0.009 to 0.067; mostly one to two
  and a half errors from zero.
- Everything together against "candidates + track MVA outputs" (reference only): +0.000 ± 0.009, +0.005 ± 0.011,
  +0.006 ± 0.010. The raw track quantities and the full form of the start-radius head add nothing measurable on top of the
  fourth set.
- Within the fourth set, against the reference: 4/7/4/4 is 0.023 to 0.027 lower, 4/4/4/4 0.12 to 0.14 lower, "network, float"
  equal within errors (and +0.015 to +0.025 above 4/7/4/4, errors 0.011 to 0.012); 6/7/4/4, 4/7/4/6 and 4/7/6/4 are equal to
  4/7/4/4 within about one error (-0.012 to +0.010).

The blocks do not add up exactly across the tables, as expected: each difference compares separately trained taggers, and
the track-quality heads are worth less next to the raw track quantities than next to the candidates alone (and the reverse).

## Choices, and what was not done

- The start-radius head in "candidates + track MVA outputs" is the reduced form at every point, also at the reference, so
  that the points compare like with like; the full form enters only in the last input set, reference only.
- IIII is trained for the reference only (a quantization scenario does not change outer-tracker-only tracks; the run folders
  of the quantization scenarios take those trainings from the reference).
- "candidates + track-quality heads" was trained from the stored jet inputs of each point: nothing rebuilt, no head retrained.
- Value errors are the event bootstrap of the value alone; difference errors add the trial spread of both sides. Many
  trainings rest on exactly three kept trials of ten or twenty (table at the end), so the trial spread is itself coarse.
- Not done: the eight remaining intermediate points of the scan from 4/7/4/4, the three unquantized end points with the two
  candidate-based sets, "+ track quantities, heads and start radius" for the quantization scenarios (the full-form head
  does not exist for them).
- SmartPixels angles are placeholders: no design conclusion from any number here.
