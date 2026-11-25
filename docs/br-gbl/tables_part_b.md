# Part B tables (two-step form, coordinator's form). Measured on the test files (TTbar 9, 10) unless marked.

> Plain names since 2026-11-25 ("top on every surface" was "N = 1", and so on); see the naming key at the top of `doc-archive/br-gbl/TRAINING_STUDY.md`.

Fixed settings, not retuned in Part B: score threshold 0.1, leave-out price 100 (both were tuned in Part C after test-file numbers had been seen; every top on every surface / top or second on the 3 closest-scored surfaces (8) line depends on the threshold, every leave-out line on both).

## Step 1 (ranker + fit on IL3, IL4, ID3, ID4): core widths of prompt tracks

| step-1 ranker | estimator | d0 [µm] | z0 [µm] | 1/R [10⁻⁵/cm] | φ0 [mrad] | tan λ [10⁻³] |
|---|---|---|---|---|---|---|
| depth 4 × 50 trees | OT track | 607 | 2302 | 8.23 | 3.75 | 8.13 |
| depth 4 × 50 trees | seedlessRefit | 36 | 89 | 7.97 | 1.18 | 2.57 |
| depth 4 × 50 trees | step 1 | 184 | 554 | 7.04 | 2.34 | 5.39 |
| depth 4 × 50 trees | step 1 (tracks with at least one outer cluster used) | 149 | 370 | 6.64 | 2.09 | 4.44 |
| depth 4 × 50 trees | step 1 with the true outer clusters (TRUTH-ONLY) | 181 | 533 | 6.99 | 2.30 | 5.19 |
| depth 4 × 50 trees | share of matched tracks with 0 / 1 / 2 or more outer surfaces used | 0.146 / 0.241 / 0.613 | | | | |
| depth 3 × 20 trees | step 1 | 189 | 576 | 7.11 | 2.37 | 5.53 |
| depth 3 × 20 trees | step 1 (tracks with at least one outer cluster used) | 154 | 387 | 6.73 | 2.14 | 4.60 |
| depth 3 × 20 trees | step 1 with the true outer clusters (TRUTH-ONLY) | 181 | 533 | 6.99 | 2.30 | 5.19 |
| depth 3 × 20 trees | share of matched tracks with 0 / 1 / 2 or more outer surfaces used | 0.139 / 0.245 / 0.616 | | | | |
| depth 4 × 50 trees, outer slots 8 / 4 / 8 / 4 | step 1 | 184 | 555 | 7.04 | 2.34 | 5.39 |
| depth 4 × 50 trees, outer slots 8 / 4 / 8 / 4 | step 1 (tracks with at least one outer cluster used) | 149 | 370 | 6.64 | 2.09 | 4.44 |
| depth 4 × 50 trees, outer slots 8 / 4 / 8 / 4 | step 1 with the true outer clusters (TRUTH-ONLY) | 181 | 533 | 6.99 | 2.30 | 5.19 |
| depth 4 × 50 trees, outer slots 8 / 4 / 8 / 4 | share of matched tracks with 0 / 1 / 2 or more outer surfaces used | 0.146 / 0.241 / 0.613 | | | | |
| depth 3 × 20 trees, outer slots 8 / 4 / 8 / 4 | step 1 | 189 | 576 | 7.11 | 2.37 | 5.53 |
| depth 3 × 20 trees, outer slots 8 / 4 / 8 / 4 | step 1 (tracks with at least one outer cluster used) | 154 | 387 | 6.73 | 2.14 | 4.60 |
| depth 3 × 20 trees, outer slots 8 / 4 / 8 / 4 | step 1 with the true outer clusters (TRUTH-ONLY) | 181 | 533 | 6.99 | 2.30 | 5.19 |
| depth 3 × 20 trees, outer slots 8 / 4 / 8 / 4 | share of matched tracks with 0 / 1 / 2 or more outer surfaces used | 0.139 / 0.245 / 0.616 | | | | |

## Own-cluster residuals against the step-1 projection (training files; ranker depth 4 × 50)

Step-1 class = number of outer surfaces with a cluster used in step 1. Class 0 tracks keep the OT-only projection and the OT-only window.

| surface | step-1 class | own pairs | r-φ core [µm] | z or r core [µm] | r-φ 98 % point [µm] | z or r 98 % point [µm] |
|---|---|---|---|---|---|---|
| IL1 | 0 | 11,049 | 627 | 2647 | 3621 | 45254 |
| IL1 | 1 | 19,624 | 162 | 484 | 1315 | 9245 |
| IL1 | 2 or more | 52,242 | 71 | 155 | 490 | 2180 |
| IL2 | 0 | 10,768 | 505 | 2320 | 2786 | 29631 |
| IL2 | 1 | 17,466 | 91 | 277 | 827 | 5132 |
| IL2 | 2 or more | 38,055 | 31 | 57 | 175 | 524 |
| ID1 | 0 | 11,058 | 331 | 916 | 2341 | 9820 |
| ID1 | 1 | 13,808 | 80 | 118 | 877 | 2633 |
| ID1 | 2 or more | 17,677 | 49 | 78 | 761 | 1714 |
| ID2 | 0 | 8,386 | 282 | 818 | 2437 | 8474 |
| ID2 | 1 | 8,798 | 58 | 80 | 1089 | 3101 |
| ID2 | 2 or more | 17,848 | 28 | 55 | 541 | 1068 |

## Resolution: core width ± error (95 % width) [µm], and the change against the one-stage Part C result with the same ranker and variant (paired error)

| ranker (both steps) | step-2 slots IL1 / IL2 / ID1 / ID2 | estimator | b/c-daughter d0 | displaced d0 | prompt z0 | prompt d0 | own cluster kept on IL1 | against Part C: b/c d0 | prompt z0 |
|---|---|---|---|---|---|---|---|---|---|
| depth 3 × 20 trees | 128 / 32 / 32 / 32 | seedlessRefit | 20 ± 1 (673) | 365 ± 49 (8481) | 89 ± 1 (1502) | 36 ± 0 (449) | nan | – | – |
| depth 3 × 20 trees | 128 / 32 / 32 / 32 | Part C (one stage), top on every surface | 57 ± 9 (1334) | 1128 ± 70 (9591) | 165 ± 3 (8999) | 59 ± 1 (1355) | 0.833 | – | – |
| depth 3 × 20 trees | 128 / 32 / 32 / 32 | Part C (one stage), top or second on the 3 closest-scored surfaces (8) | 37 ± 4 (1162) | 1091 ± 74 (9403) | 126 ± 2 (6580) | 49 ± 1 (1061) | 0.873 | – | – |
| depth 3 × 20 trees | 128 / 32 / 32 / 32 | Part C (one stage), top, second or skip on the two least certain surfaces (9) | 32 ± 3 (848) | 699 ± 47 (8499) | 124 ± 2 (5426) | 49 ± 1 (1067) | 0.867 | – | – |
| depth 3 × 20 trees | 128 / 32 / 32 / 32 | two-step, top on every surface | 29 ± 2 (959) | 803 ± 65 (9463) | 113 ± 2 (3836) | 45 ± 0 (929) | 0.908 | -28.6 (± 8.2) | -52.1 (± 2.5) |
| depth 3 × 20 trees | 128 / 32 / 32 / 32 | two-step, top or second on the 3 closest-scored surfaces (8) | 27 ± 2 (780) | 799 ± 62 (9269) | 106 ± 2 (3060) | 43 ± 0 (768) | 0.917 | -10.7 (± 3.1) | -19.2 (± 1.1) |
| depth 3 × 20 trees | 128 / 32 / 32 / 32 | two-step, top, second or skip on the two least certain surfaces (9) | 27 ± 2 (583) | 627 ± 46 (8640) | 108 ± 1 (3014) | 43 ± 0 (759) | 0.914 | -5.2 (± 1.9) | -16.3 (± 1.1) |
| depth 3 × 20 trees | 8 / 4 / 8 / 4 | seedlessRefit | 20 ± 1 (673) | 365 ± 49 (8481) | 89 ± 1 (1502) | 36 ± 0 (449) | nan | – | – |
| depth 3 × 20 trees | 8 / 4 / 8 / 4 | Part C (one stage), top on every surface | 57 ± 9 (1334) | 1128 ± 70 (9591) | 165 ± 3 (8999) | 59 ± 1 (1355) | 0.833 | – | – |
| depth 3 × 20 trees | 8 / 4 / 8 / 4 | Part C (one stage), top or second on the 3 closest-scored surfaces (8) | 37 ± 4 (1162) | 1091 ± 74 (9403) | 126 ± 2 (6580) | 49 ± 1 (1061) | 0.873 | – | – |
| depth 3 × 20 trees | 8 / 4 / 8 / 4 | Part C (one stage), top, second or skip on the two least certain surfaces (9) | 32 ± 3 (848) | 699 ± 47 (8499) | 124 ± 2 (5426) | 49 ± 1 (1067) | 0.867 | – | – |
| depth 3 × 20 trees | 8 / 4 / 8 / 4 | two-step, top on every surface | 28 ± 2 (815) | 743 ± 55 (9569) | 109 ± 2 (3318) | 44 ± 0 (765) | 0.924 | -29.6 (± 8.4) | -56.1 (± 2.6) |
| depth 3 × 20 trees | 8 / 4 / 8 / 4 | two-step, top or second on the 3 closest-scored surfaces (8) | 26 ± 1 (667) | 725 ± 50 (9254) | 104 ± 2 (2565) | 42 ± 0 (645) | 0.929 | -11.3 (± 3.1) | -21.7 (± 1.2) |
| depth 3 × 20 trees | 8 / 4 / 8 / 4 | two-step, top, second or skip on the two least certain surfaces (9) | 26 ± 2 (566) | 600 ± 40 (8572) | 105 ± 2 (2823) | 43 ± 0 (697) | 0.927 | -5.6 (± 1.9) | -18.6 (± 1.1) |
| depth 3 × 20 trees, outer slots 8 / 4 / 8 / 4 | 8 / 4 / 8 / 4 | seedlessRefit | 20 ± 1 (673) | 365 ± 49 (8481) | 89 ± 1 (1502) | 36 ± 0 (449) | nan | – | – |
| depth 3 × 20 trees, outer slots 8 / 4 / 8 / 4 | 8 / 4 / 8 / 4 | Part C (one stage), top on every surface | 57 ± 9 (1334) | 1128 ± 69 (9591) | 165 ± 3 (8969) | 59 ± 1 (1354) | 0.833 | – | – |
| depth 3 × 20 trees, outer slots 8 / 4 / 8 / 4 | 8 / 4 / 8 / 4 | Part C (one stage), top or second on the 3 closest-scored surfaces (8) | 37 ± 4 (1162) | 1085 ± 74 (9211) | 126 ± 2 (6576) | 49 ± 1 (1062) | 0.873 | – | – |
| depth 3 × 20 trees, outer slots 8 / 4 / 8 / 4 | 8 / 4 / 8 / 4 | Part C (one stage), top, second or skip on the two least certain surfaces (9) | 32 ± 3 (848) | 698 ± 47 (8531) | 124 ± 2 (5418) | 49 ± 1 (1066) | 0.867 | – | – |
| depth 3 × 20 trees, outer slots 8 / 4 / 8 / 4 | 8 / 4 / 8 / 4 | two-step, top on every surface | 28 ± 2 (890) | 800 ± 63 (9254) | 110 ± 2 (3374) | 44 ± 0 (758) | 0.924 | -29.5 (± 8.4) | -55.4 (± 2.6) |
| depth 3 × 20 trees, outer slots 8 / 4 / 8 / 4 | 8 / 4 / 8 / 4 | two-step, top or second on the 3 closest-scored surfaces (8) | 26 ± 1 (694) | 757 ± 53 (8943) | 104 ± 2 (2602) | 42 ± 0 (636) | 0.930 | -11.1 (± 3.1) | -21.5 (± 1.1) |
| depth 3 × 20 trees, outer slots 8 / 4 / 8 / 4 | 8 / 4 / 8 / 4 | two-step, top, second or skip on the two least certain surfaces (9) | 26 ± 2 (545) | 613 ± 39 (8553) | 105 ± 2 (2834) | 43 ± 0 (679) | 0.928 | -5.6 (± 1.9) | -18.6 (± 1.1) |
| depth 4 × 50 trees | 128 / 32 / 32 / 32 | seedlessRefit | 20 ± 1 (673) | 365 ± 49 (8481) | 89 ± 1 (1502) | 36 ± 0 (449) | nan | – | – |
| depth 4 × 50 trees | 128 / 32 / 32 / 32 | Part C (one stage), top on every surface | 37 ± 4 (832) | 1089 ± 73 (9281) | 120 ± 2 (5260) | 47 ± 0 (639) | 0.904 | – | – |
| depth 4 × 50 trees | 128 / 32 / 32 / 32 | Part C (one stage), top or second on the 3 closest-scored surfaces (8) | 28 ± 2 (608) | 989 ± 73 (9088) | 106 ± 1 (3062) | 43 ± 0 (504) | 0.929 | – | – |
| depth 4 × 50 trees | 128 / 32 / 32 / 32 | Part C (one stage), top, second or skip on the two least certain surfaces (9) | 28 ± 2 (611) | 679 ± 46 (8542) | 107 ± 2 (3782) | 43 ± 0 (701) | 0.924 | – | – |
| depth 4 × 50 trees | 128 / 32 / 32 / 32 | two-step, top on every surface | 26 ± 1 (513) | 698 ± 57 (9039) | 103 ± 1 (2088) | 42 ± 0 (492) | 0.942 | -11.3 (± 3.1) | -17.8 (± 1.0) |
| depth 4 × 50 trees | 128 / 32 / 32 / 32 | two-step, top or second on the 3 closest-scored surfaces (8) | 25 ± 1 (461) | 677 ± 51 (8973) | 99 ± 1 (1660) | 41 ± 0 (417) | 0.946 | -3.2 (± 1.1) | -6.6 (± 0.6) |
| depth 4 × 50 trees | 128 / 32 / 32 / 32 | two-step, top, second or skip on the two least certain surfaces (9) | 25 ± 1 (463) | 615 ± 44 (8476) | 101 ± 1 (1992) | 41 ± 0 (480) | 0.944 | -3.1 (± 1.0) | -6.2 (± 0.6) |
| depth 4 × 50 trees | 16 / 8 / 16 / 8 | seedlessRefit | 20 ± 1 (673) | 365 ± 49 (8481) | 89 ± 1 (1502) | 36 ± 0 (449) | nan | – | – |
| depth 4 × 50 trees | 16 / 8 / 16 / 8 | Part C (one stage), top on every surface | 37 ± 4 (832) | 1089 ± 73 (9281) | 120 ± 2 (5260) | 47 ± 0 (639) | 0.904 | – | – |
| depth 4 × 50 trees | 16 / 8 / 16 / 8 | Part C (one stage), top or second on the 3 closest-scored surfaces (8) | 28 ± 2 (608) | 989 ± 73 (9088) | 106 ± 1 (3062) | 43 ± 0 (504) | 0.929 | – | – |
| depth 4 × 50 trees | 16 / 8 / 16 / 8 | Part C (one stage), top, second or skip on the two least certain surfaces (9) | 28 ± 2 (611) | 679 ± 46 (8542) | 107 ± 2 (3782) | 43 ± 0 (701) | 0.924 | – | – |
| depth 4 × 50 trees | 16 / 8 / 16 / 8 | two-step, top on every surface | 26 ± 1 (516) | 677 ± 52 (8805) | 103 ± 1 (2083) | 42 ± 0 (491) | 0.942 | -11.7 (± 3.2) | -17.6 (± 1.0) |
| depth 4 × 50 trees | 16 / 8 / 16 / 8 | two-step, top or second on the 3 closest-scored surfaces (8) | 25 ± 1 (463) | 653 ± 50 (8941) | 100 ± 1 (1655) | 41 ± 0 (415) | 0.946 | -3.5 (± 1.0) | -6.4 (± 0.6) |
| depth 4 × 50 trees | 16 / 8 / 16 / 8 | two-step, top, second or skip on the two least certain surfaces (9) | 25 ± 1 (550) | 601 ± 44 (8442) | 101 ± 1 (1975) | 41 ± 0 (494) | 0.944 | -3.3 (± 1.1) | -6.3 (± 0.7) |
| depth 4 × 50 trees | 8 / 4 / 8 / 4 | seedlessRefit | 20 ± 1 (673) | 365 ± 49 (8481) | 89 ± 1 (1502) | 36 ± 0 (449) | nan | – | – |
| depth 4 × 50 trees | 8 / 4 / 8 / 4 | Part C (one stage), top on every surface | 37 ± 4 (832) | 1089 ± 73 (9281) | 120 ± 2 (5260) | 47 ± 0 (639) | 0.904 | – | – |
| depth 4 × 50 trees | 8 / 4 / 8 / 4 | Part C (one stage), top or second on the 3 closest-scored surfaces (8) | 28 ± 2 (608) | 989 ± 73 (9088) | 106 ± 1 (3062) | 43 ± 0 (504) | 0.929 | – | – |
| depth 4 × 50 trees | 8 / 4 / 8 / 4 | Part C (one stage), top, second or skip on the two least certain surfaces (9) | 28 ± 2 (611) | 679 ± 46 (8542) | 107 ± 2 (3782) | 43 ± 0 (701) | 0.924 | – | – |
| depth 4 × 50 trees | 8 / 4 / 8 / 4 | two-step, top on every surface | 26 ± 1 (537) | 668 ± 47 (8834) | 102 ± 1 (2064) | 42 ± 0 (489) | 0.940 | -11.4 (± 3.1) | -18.1 (± 1.0) |
| depth 4 × 50 trees | 8 / 4 / 8 / 4 | two-step, top or second on the 3 closest-scored surfaces (8) | 25 ± 1 (471) | 645 ± 48 (8888) | 100 ± 1 (1650) | 41 ± 0 (433) | 0.943 | -3.3 (± 1.1) | -6.4 (± 0.6) |
| depth 4 × 50 trees | 8 / 4 / 8 / 4 | two-step, top, second or skip on the two least certain surfaces (9) | 25 ± 1 (506) | 603 ± 43 (8467) | 101 ± 1 (1995) | 41 ± 0 (499) | 0.942 | -3.2 (± 1.1) | -6.5 (± 0.7) |
| depth 4 × 50 trees, outer slots 8 / 4 / 8 / 4 | 8 / 4 / 8 / 4 | seedlessRefit | 20 ± 1 (673) | 365 ± 49 (8481) | 89 ± 1 (1502) | 36 ± 0 (449) | nan | – | – |
| depth 4 × 50 trees, outer slots 8 / 4 / 8 / 4 | 8 / 4 / 8 / 4 | Part C (one stage), top on every surface | 37 ± 4 (832) | 1091 ± 72 (9281) | 120 ± 2 (5260) | 47 ± 0 (639) | 0.904 | – | – |
| depth 4 × 50 trees, outer slots 8 / 4 / 8 / 4 | 8 / 4 / 8 / 4 | Part C (one stage), top or second on the 3 closest-scored surfaces (8) | 28 ± 2 (608) | 987 ± 73 (8980) | 106 ± 1 (3072) | 43 ± 0 (504) | 0.928 | – | – |
| depth 4 × 50 trees, outer slots 8 / 4 / 8 / 4 | 8 / 4 / 8 / 4 | Part C (one stage), top, second or skip on the two least certain surfaces (9) | 28 ± 2 (611) | 679 ± 45 (8542) | 107 ± 2 (3782) | 43 ± 0 (701) | 0.924 | – | – |
| depth 4 × 50 trees, outer slots 8 / 4 / 8 / 4 | 8 / 4 / 8 / 4 | two-step, top on every surface | 26 ± 2 (513) | 670 ± 50 (9000) | 103 ± 2 (2111) | 42 ± 0 (489) | 0.941 | -11.2 (± 3.1) | -17.7 (± 1.0) |
| depth 4 × 50 trees, outer slots 8 / 4 / 8 / 4 | 8 / 4 / 8 / 4 | two-step, top or second on the 3 closest-scored surfaces (8) | 25 ± 1 (480) | 635 ± 46 (8766) | 100 ± 1 (1680) | 41 ± 0 (439) | 0.944 | -3.4 (± 1.1) | -6.2 (± 0.6) |
| depth 4 × 50 trees, outer slots 8 / 4 / 8 / 4 | 8 / 4 / 8 / 4 | two-step, top, second or skip on the two least certain surfaces (9) | 25 ± 1 (519) | 596 ± 44 (8427) | 101 ± 1 (2016) | 41 ± 0 (511) | 0.942 | -3.2 (± 1.1) | -6.3 (± 0.7) |

## Step-2 own-cluster rates per |η| benchmark (denominator as in Part C: crossings of matched tracks with an own cluster on the surface, OT-only crossing)

| ranker | step-2 slots | surface | \|η\| | crossings | own cluster in the step-2 slots | top-1 | top-2 | seedlessRefit attached is own |
|---|---|---|---|---|---|---|---|---|
| depth 3 × 20 trees | 128 / 32 / 32 / 32 | IL1 | all | 33,919 | 0.974 | 0.925 | 0.948 | 0.924 |
| depth 3 × 20 trees | 128 / 32 / 32 / 32 | IL1 | \|η\|<0.1 | 1,475 | 0.977 | 0.963 | 0.969 | 0.961 |
| depth 3 × 20 trees | 128 / 32 / 32 / 32 | IL1 | 0.3-0.5 | 2,876 | 0.977 | 0.962 | 0.973 | 0.956 |
| depth 3 × 20 trees | 128 / 32 / 32 / 32 | IL1 | 0.7-0.9 | 2,855 | 0.972 | 0.950 | 0.964 | 0.949 |
| depth 3 × 20 trees | 128 / 32 / 32 / 32 | IL1 | 1.3-1.5 | 2,905 | 0.971 | 0.878 | 0.914 | 0.900 |
| depth 3 × 20 trees | 128 / 32 / 32 / 32 | IL1 | 1.7-1.9 | 2,981 | 0.975 | 0.888 | 0.935 | 0.910 |
| depth 3 × 20 trees | 128 / 32 / 32 / 32 | IL1 | 2.1-2.3 | 2,630 | 0.974 | 0.919 | 0.939 | 0.886 |
| depth 3 × 20 trees | 128 / 32 / 32 / 32 | IL1 | \|η\|>=2.3 | 1,409 | 0.969 | 0.917 | 0.936 | 0.887 |
| depth 3 × 20 trees | 128 / 32 / 32 / 32 | IL2 | all | 27,239 | 0.972 | 0.949 | 0.965 | 0.937 |
| depth 3 × 20 trees | 128 / 32 / 32 / 32 | IL2 | \|η\|<0.1 | 1,495 | 0.975 | 0.965 | 0.969 | 0.962 |
| depth 3 × 20 trees | 128 / 32 / 32 / 32 | IL2 | 0.3-0.5 | 2,915 | 0.975 | 0.968 | 0.973 | 0.964 |
| depth 3 × 20 trees | 128 / 32 / 32 / 32 | IL2 | 0.7-0.9 | 2,919 | 0.972 | 0.963 | 0.968 | 0.952 |
| depth 3 × 20 trees | 128 / 32 / 32 / 32 | IL2 | 1.3-1.5 | 2,889 | 0.971 | 0.921 | 0.956 | 0.906 |
| depth 3 × 20 trees | 128 / 32 / 32 / 32 | IL2 | 1.7-1.9 | 1,950 | 0.974 | 0.940 | 0.965 | 0.914 |
| depth 3 × 20 trees | 128 / 32 / 32 / 32 | ID1 | all | 17,506 | 0.974 | 0.949 | 0.959 | 0.920 |
| depth 3 × 20 trees | 128 / 32 / 32 / 32 | ID1 | 1.3-1.5 | 2,596 | 0.974 | 0.941 | 0.959 | 0.928 |
| depth 3 × 20 trees | 128 / 32 / 32 / 32 | ID1 | 1.7-1.9 | 3,139 | 0.975 | 0.961 | 0.967 | 0.923 |
| depth 3 × 20 trees | 128 / 32 / 32 / 32 | ID1 | 2.1-2.3 | 2,905 | 0.973 | 0.936 | 0.945 | 0.898 |
| depth 3 × 20 trees | 128 / 32 / 32 / 32 | ID1 | \|η\|>=2.3 | 1,665 | 0.969 | 0.932 | 0.938 | 0.900 |
| depth 3 × 20 trees | 128 / 32 / 32 / 32 | ID2 | all | 14,348 | 0.976 | 0.945 | 0.961 | 0.922 |
| depth 3 × 20 trees | 128 / 32 / 32 / 32 | ID2 | 1.3-1.5 | 954 | 0.977 | 0.934 | 0.974 | 0.923 |
| depth 3 × 20 trees | 128 / 32 / 32 / 32 | ID2 | 1.7-1.9 | 3,162 | 0.973 | 0.956 | 0.966 | 0.927 |
| depth 3 × 20 trees | 128 / 32 / 32 / 32 | ID2 | 2.1-2.3 | 2,946 | 0.973 | 0.935 | 0.945 | 0.901 |
| depth 3 × 20 trees | 128 / 32 / 32 / 32 | ID2 | \|η\|>=2.3 | 1,685 | 0.972 | 0.928 | 0.941 | 0.909 |
| depth 3 × 20 trees | 8 / 4 / 8 / 4 | IL1 | all | 33,919 | 0.956 | 0.934 | 0.949 | 0.924 |
| depth 3 × 20 trees | 8 / 4 / 8 / 4 | IL1 | \|η\|<0.1 | 1,475 | 0.972 | 0.967 | 0.971 | 0.961 |
| depth 3 × 20 trees | 8 / 4 / 8 / 4 | IL1 | 0.3-0.5 | 2,876 | 0.974 | 0.969 | 0.973 | 0.956 |
| depth 3 × 20 trees | 8 / 4 / 8 / 4 | IL1 | 0.7-0.9 | 2,855 | 0.968 | 0.957 | 0.965 | 0.949 |
| depth 3 × 20 trees | 8 / 4 / 8 / 4 | IL1 | 1.3-1.5 | 2,905 | 0.941 | 0.896 | 0.922 | 0.900 |
| depth 3 × 20 trees | 8 / 4 / 8 / 4 | IL1 | 1.7-1.9 | 2,981 | 0.943 | 0.903 | 0.929 | 0.910 |
| depth 3 × 20 trees | 8 / 4 / 8 / 4 | IL1 | 2.1-2.3 | 2,630 | 0.944 | 0.925 | 0.940 | 0.886 |
| depth 3 × 20 trees | 8 / 4 / 8 / 4 | IL1 | \|η\|>=2.3 | 1,409 | 0.942 | 0.924 | 0.935 | 0.887 |
| depth 3 × 20 trees | 8 / 4 / 8 / 4 | IL2 | all | 27,239 | 0.965 | 0.950 | 0.963 | 0.937 |
| depth 3 × 20 trees | 8 / 4 / 8 / 4 | IL2 | \|η\|<0.1 | 1,495 | 0.969 | 0.967 | 0.969 | 0.962 |
| depth 3 × 20 trees | 8 / 4 / 8 / 4 | IL2 | 0.3-0.5 | 2,915 | 0.973 | 0.970 | 0.973 | 0.964 |
| depth 3 × 20 trees | 8 / 4 / 8 / 4 | IL2 | 0.7-0.9 | 2,919 | 0.970 | 0.964 | 0.968 | 0.952 |
| depth 3 × 20 trees | 8 / 4 / 8 / 4 | IL2 | 1.3-1.5 | 2,889 | 0.956 | 0.922 | 0.951 | 0.906 |
| depth 3 × 20 trees | 8 / 4 / 8 / 4 | IL2 | 1.7-1.9 | 1,950 | 0.963 | 0.937 | 0.959 | 0.914 |
| depth 3 × 20 trees | 8 / 4 / 8 / 4 | ID1 | all | 17,506 | 0.970 | 0.950 | 0.960 | 0.920 |
| depth 3 × 20 trees | 8 / 4 / 8 / 4 | ID1 | 1.3-1.5 | 2,596 | 0.972 | 0.945 | 0.959 | 0.928 |
| depth 3 × 20 trees | 8 / 4 / 8 / 4 | ID1 | 1.7-1.9 | 3,139 | 0.975 | 0.960 | 0.966 | 0.923 |
| depth 3 × 20 trees | 8 / 4 / 8 / 4 | ID1 | 2.1-2.3 | 2,905 | 0.961 | 0.940 | 0.948 | 0.898 |
| depth 3 × 20 trees | 8 / 4 / 8 / 4 | ID1 | \|η\|>=2.3 | 1,665 | 0.957 | 0.930 | 0.938 | 0.900 |
| depth 3 × 20 trees | 8 / 4 / 8 / 4 | ID2 | all | 14,348 | 0.968 | 0.949 | 0.963 | 0.922 |
| depth 3 × 20 trees | 8 / 4 / 8 / 4 | ID2 | 1.3-1.5 | 954 | 0.977 | 0.942 | 0.971 | 0.923 |
| depth 3 × 20 trees | 8 / 4 / 8 / 4 | ID2 | 1.7-1.9 | 3,162 | 0.972 | 0.956 | 0.967 | 0.927 |
| depth 3 × 20 trees | 8 / 4 / 8 / 4 | ID2 | 2.1-2.3 | 2,946 | 0.958 | 0.941 | 0.952 | 0.901 |
| depth 3 × 20 trees | 8 / 4 / 8 / 4 | ID2 | \|η\|>=2.3 | 1,685 | 0.952 | 0.931 | 0.942 | 0.909 |
| depth 3 × 20 trees, outer slots 8 / 4 / 8 / 4 | 8 / 4 / 8 / 4 | IL1 | all | 33,919 | 0.957 | 0.934 | 0.950 | 0.924 |
| depth 3 × 20 trees, outer slots 8 / 4 / 8 / 4 | 8 / 4 / 8 / 4 | IL1 | \|η\|<0.1 | 1,475 | 0.972 | 0.967 | 0.972 | 0.961 |
| depth 3 × 20 trees, outer slots 8 / 4 / 8 / 4 | 8 / 4 / 8 / 4 | IL1 | 0.3-0.5 | 2,876 | 0.974 | 0.966 | 0.973 | 0.956 |
| depth 3 × 20 trees, outer slots 8 / 4 / 8 / 4 | 8 / 4 / 8 / 4 | IL1 | 0.7-0.9 | 2,855 | 0.968 | 0.954 | 0.965 | 0.949 |
| depth 3 × 20 trees, outer slots 8 / 4 / 8 / 4 | 8 / 4 / 8 / 4 | IL1 | 1.3-1.5 | 2,905 | 0.941 | 0.896 | 0.924 | 0.900 |
| depth 3 × 20 trees, outer slots 8 / 4 / 8 / 4 | 8 / 4 / 8 / 4 | IL1 | 1.7-1.9 | 2,981 | 0.943 | 0.904 | 0.932 | 0.910 |
| depth 3 × 20 trees, outer slots 8 / 4 / 8 / 4 | 8 / 4 / 8 / 4 | IL1 | 2.1-2.3 | 2,630 | 0.944 | 0.924 | 0.940 | 0.886 |
| depth 3 × 20 trees, outer slots 8 / 4 / 8 / 4 | 8 / 4 / 8 / 4 | IL1 | \|η\|>=2.3 | 1,409 | 0.943 | 0.925 | 0.936 | 0.887 |
| depth 3 × 20 trees, outer slots 8 / 4 / 8 / 4 | 8 / 4 / 8 / 4 | IL2 | all | 27,239 | 0.965 | 0.950 | 0.963 | 0.937 |
| depth 3 × 20 trees, outer slots 8 / 4 / 8 / 4 | 8 / 4 / 8 / 4 | IL2 | \|η\|<0.1 | 1,495 | 0.969 | 0.966 | 0.969 | 0.962 |
| depth 3 × 20 trees, outer slots 8 / 4 / 8 / 4 | 8 / 4 / 8 / 4 | IL2 | 0.3-0.5 | 2,915 | 0.973 | 0.969 | 0.973 | 0.964 |
| depth 3 × 20 trees, outer slots 8 / 4 / 8 / 4 | 8 / 4 / 8 / 4 | IL2 | 0.7-0.9 | 2,919 | 0.970 | 0.964 | 0.968 | 0.952 |
| depth 3 × 20 trees, outer slots 8 / 4 / 8 / 4 | 8 / 4 / 8 / 4 | IL2 | 1.3-1.5 | 2,889 | 0.956 | 0.923 | 0.952 | 0.906 |
| depth 3 × 20 trees, outer slots 8 / 4 / 8 / 4 | 8 / 4 / 8 / 4 | IL2 | 1.7-1.9 | 1,950 | 0.963 | 0.941 | 0.959 | 0.914 |
| depth 3 × 20 trees, outer slots 8 / 4 / 8 / 4 | 8 / 4 / 8 / 4 | ID1 | all | 17,506 | 0.970 | 0.950 | 0.960 | 0.920 |
| depth 3 × 20 trees, outer slots 8 / 4 / 8 / 4 | 8 / 4 / 8 / 4 | ID1 | 1.3-1.5 | 2,596 | 0.972 | 0.944 | 0.960 | 0.928 |
| depth 3 × 20 trees, outer slots 8 / 4 / 8 / 4 | 8 / 4 / 8 / 4 | ID1 | 1.7-1.9 | 3,139 | 0.975 | 0.960 | 0.965 | 0.923 |
| depth 3 × 20 trees, outer slots 8 / 4 / 8 / 4 | 8 / 4 / 8 / 4 | ID1 | 2.1-2.3 | 2,905 | 0.961 | 0.938 | 0.949 | 0.898 |
| depth 3 × 20 trees, outer slots 8 / 4 / 8 / 4 | 8 / 4 / 8 / 4 | ID1 | \|η\|>=2.3 | 1,665 | 0.958 | 0.933 | 0.941 | 0.900 |
| depth 3 × 20 trees, outer slots 8 / 4 / 8 / 4 | 8 / 4 / 8 / 4 | ID2 | all | 14,348 | 0.968 | 0.947 | 0.963 | 0.922 |
| depth 3 × 20 trees, outer slots 8 / 4 / 8 / 4 | 8 / 4 / 8 / 4 | ID2 | 1.3-1.5 | 954 | 0.977 | 0.936 | 0.975 | 0.923 |
| depth 3 × 20 trees, outer slots 8 / 4 / 8 / 4 | 8 / 4 / 8 / 4 | ID2 | 1.7-1.9 | 3,162 | 0.972 | 0.956 | 0.966 | 0.927 |
| depth 3 × 20 trees, outer slots 8 / 4 / 8 / 4 | 8 / 4 / 8 / 4 | ID2 | 2.1-2.3 | 2,946 | 0.959 | 0.938 | 0.953 | 0.901 |
| depth 3 × 20 trees, outer slots 8 / 4 / 8 / 4 | 8 / 4 / 8 / 4 | ID2 | \|η\|>=2.3 | 1,685 | 0.951 | 0.928 | 0.943 | 0.909 |
| depth 4 × 50 trees | 128 / 32 / 32 / 32 | IL1 | all | 33,919 | 0.972 | 0.949 | 0.963 | 0.924 |
| depth 4 × 50 trees | 128 / 32 / 32 / 32 | IL1 | \|η\|<0.1 | 1,475 | 0.978 | 0.971 | 0.974 | 0.961 |
| depth 4 × 50 trees | 128 / 32 / 32 / 32 | IL1 | 0.3-0.5 | 2,876 | 0.976 | 0.970 | 0.973 | 0.956 |
| depth 4 × 50 trees | 128 / 32 / 32 / 32 | IL1 | 0.7-0.9 | 2,855 | 0.971 | 0.960 | 0.968 | 0.949 |
| depth 4 × 50 trees | 128 / 32 / 32 / 32 | IL1 | 1.3-1.5 | 2,905 | 0.972 | 0.926 | 0.951 | 0.900 |
| depth 4 × 50 trees | 128 / 32 / 32 / 32 | IL1 | 1.7-1.9 | 2,981 | 0.972 | 0.932 | 0.961 | 0.910 |
| depth 4 × 50 trees | 128 / 32 / 32 / 32 | IL1 | 2.1-2.3 | 2,630 | 0.970 | 0.943 | 0.960 | 0.886 |
| depth 4 × 50 trees | 128 / 32 / 32 / 32 | IL1 | \|η\|>=2.3 | 1,409 | 0.977 | 0.945 | 0.959 | 0.887 |
| depth 4 × 50 trees | 128 / 32 / 32 / 32 | IL2 | all | 27,239 | 0.970 | 0.960 | 0.967 | 0.937 |
| depth 4 × 50 trees | 128 / 32 / 32 / 32 | IL2 | \|η\|<0.1 | 1,495 | 0.972 | 0.967 | 0.971 | 0.962 |
| depth 4 × 50 trees | 128 / 32 / 32 / 32 | IL2 | 0.3-0.5 | 2,915 | 0.974 | 0.972 | 0.973 | 0.964 |
| depth 4 × 50 trees | 128 / 32 / 32 / 32 | IL2 | 0.7-0.9 | 2,919 | 0.971 | 0.964 | 0.969 | 0.952 |
| depth 4 × 50 trees | 128 / 32 / 32 / 32 | IL2 | 1.3-1.5 | 2,889 | 0.970 | 0.947 | 0.965 | 0.906 |
| depth 4 × 50 trees | 128 / 32 / 32 / 32 | IL2 | 1.7-1.9 | 1,950 | 0.971 | 0.959 | 0.970 | 0.914 |
| depth 4 × 50 trees | 128 / 32 / 32 / 32 | ID1 | all | 17,506 | 0.973 | 0.957 | 0.965 | 0.920 |
| depth 4 × 50 trees | 128 / 32 / 32 / 32 | ID1 | 1.3-1.5 | 2,596 | 0.973 | 0.951 | 0.966 | 0.928 |
| depth 4 × 50 trees | 128 / 32 / 32 / 32 | ID1 | 1.7-1.9 | 3,139 | 0.971 | 0.963 | 0.966 | 0.923 |
| depth 4 × 50 trees | 128 / 32 / 32 / 32 | ID1 | 2.1-2.3 | 2,905 | 0.971 | 0.950 | 0.957 | 0.898 |
| depth 4 × 50 trees | 128 / 32 / 32 / 32 | ID1 | \|η\|>=2.3 | 1,665 | 0.976 | 0.948 | 0.957 | 0.900 |
| depth 4 × 50 trees | 128 / 32 / 32 / 32 | ID2 | all | 14,348 | 0.975 | 0.953 | 0.967 | 0.922 |
| depth 4 × 50 trees | 128 / 32 / 32 / 32 | ID2 | 1.3-1.5 | 954 | 0.976 | 0.938 | 0.973 | 0.923 |
| depth 4 × 50 trees | 128 / 32 / 32 / 32 | ID2 | 1.7-1.9 | 3,162 | 0.972 | 0.958 | 0.968 | 0.927 |
| depth 4 × 50 trees | 128 / 32 / 32 / 32 | ID2 | 2.1-2.3 | 2,946 | 0.970 | 0.947 | 0.954 | 0.901 |
| depth 4 × 50 trees | 128 / 32 / 32 / 32 | ID2 | \|η\|>=2.3 | 1,685 | 0.976 | 0.941 | 0.958 | 0.909 |
| depth 4 × 50 trees | 16 / 8 / 16 / 8 | IL1 | all | 33,919 | 0.966 | 0.949 | 0.961 | 0.924 |
| depth 4 × 50 trees | 16 / 8 / 16 / 8 | IL1 | \|η\|<0.1 | 1,475 | 0.976 | 0.972 | 0.974 | 0.961 |
| depth 4 × 50 trees | 16 / 8 / 16 / 8 | IL1 | 0.3-0.5 | 2,876 | 0.975 | 0.971 | 0.974 | 0.956 |
| depth 4 × 50 trees | 16 / 8 / 16 / 8 | IL1 | 0.7-0.9 | 2,855 | 0.970 | 0.961 | 0.968 | 0.949 |
| depth 4 × 50 trees | 16 / 8 / 16 / 8 | IL1 | 1.3-1.5 | 2,905 | 0.959 | 0.922 | 0.948 | 0.900 |
| depth 4 × 50 trees | 16 / 8 / 16 / 8 | IL1 | 1.7-1.9 | 2,981 | 0.963 | 0.932 | 0.955 | 0.910 |
| depth 4 × 50 trees | 16 / 8 / 16 / 8 | IL1 | 2.1-2.3 | 2,630 | 0.963 | 0.947 | 0.957 | 0.886 |
| depth 4 × 50 trees | 16 / 8 / 16 / 8 | IL1 | \|η\|>=2.3 | 1,409 | 0.966 | 0.946 | 0.956 | 0.887 |
| depth 4 × 50 trees | 16 / 8 / 16 / 8 | IL2 | all | 27,239 | 0.968 | 0.959 | 0.966 | 0.937 |
| depth 4 × 50 trees | 16 / 8 / 16 / 8 | IL2 | \|η\|<0.1 | 1,495 | 0.971 | 0.966 | 0.970 | 0.962 |
| depth 4 × 50 trees | 16 / 8 / 16 / 8 | IL2 | 0.3-0.5 | 2,915 | 0.974 | 0.971 | 0.973 | 0.964 |
| depth 4 × 50 trees | 16 / 8 / 16 / 8 | IL2 | 0.7-0.9 | 2,919 | 0.970 | 0.964 | 0.968 | 0.952 |
| depth 4 × 50 trees | 16 / 8 / 16 / 8 | IL2 | 1.3-1.5 | 2,889 | 0.967 | 0.945 | 0.963 | 0.906 |
| depth 4 × 50 trees | 16 / 8 / 16 / 8 | IL2 | 1.7-1.9 | 1,950 | 0.969 | 0.953 | 0.968 | 0.914 |
| depth 4 × 50 trees | 16 / 8 / 16 / 8 | ID1 | all | 17,506 | 0.971 | 0.957 | 0.964 | 0.920 |
| depth 4 × 50 trees | 16 / 8 / 16 / 8 | ID1 | 1.3-1.5 | 2,596 | 0.973 | 0.952 | 0.965 | 0.928 |
| depth 4 × 50 trees | 16 / 8 / 16 / 8 | ID1 | 1.7-1.9 | 3,139 | 0.971 | 0.961 | 0.967 | 0.923 |
| depth 4 × 50 trees | 16 / 8 / 16 / 8 | ID1 | 2.1-2.3 | 2,905 | 0.967 | 0.951 | 0.957 | 0.898 |
| depth 4 × 50 trees | 16 / 8 / 16 / 8 | ID1 | \|η\|>=2.3 | 1,665 | 0.972 | 0.949 | 0.954 | 0.900 |
| depth 4 × 50 trees | 16 / 8 / 16 / 8 | ID2 | all | 14,348 | 0.972 | 0.954 | 0.967 | 0.922 |
| depth 4 × 50 trees | 16 / 8 / 16 / 8 | ID2 | 1.3-1.5 | 954 | 0.976 | 0.948 | 0.976 | 0.923 |
| depth 4 × 50 trees | 16 / 8 / 16 / 8 | ID2 | 1.7-1.9 | 3,162 | 0.972 | 0.958 | 0.967 | 0.927 |
| depth 4 × 50 trees | 16 / 8 / 16 / 8 | ID2 | 2.1-2.3 | 2,946 | 0.965 | 0.948 | 0.956 | 0.901 |
| depth 4 × 50 trees | 16 / 8 / 16 / 8 | ID2 | \|η\|>=2.3 | 1,685 | 0.970 | 0.943 | 0.957 | 0.909 |
| depth 4 × 50 trees | 8 / 4 / 8 / 4 | IL1 | all | 33,919 | 0.959 | 0.946 | 0.956 | 0.924 |
| depth 4 × 50 trees | 8 / 4 / 8 / 4 | IL1 | \|η\|<0.1 | 1,475 | 0.975 | 0.973 | 0.974 | 0.961 |
| depth 4 × 50 trees | 8 / 4 / 8 / 4 | IL1 | 0.3-0.5 | 2,876 | 0.973 | 0.971 | 0.973 | 0.956 |
| depth 4 × 50 trees | 8 / 4 / 8 / 4 | IL1 | 0.7-0.9 | 2,855 | 0.969 | 0.962 | 0.967 | 0.949 |
| depth 4 × 50 trees | 8 / 4 / 8 / 4 | IL1 | 1.3-1.5 | 2,905 | 0.948 | 0.921 | 0.941 | 0.900 |
| depth 4 × 50 trees | 8 / 4 / 8 / 4 | IL1 | 1.7-1.9 | 2,981 | 0.948 | 0.925 | 0.943 | 0.910 |
| depth 4 × 50 trees | 8 / 4 / 8 / 4 | IL1 | 2.1-2.3 | 2,630 | 0.949 | 0.938 | 0.948 | 0.886 |
| depth 4 × 50 trees | 8 / 4 / 8 / 4 | IL1 | \|η\|>=2.3 | 1,409 | 0.957 | 0.941 | 0.952 | 0.887 |
| depth 4 × 50 trees | 8 / 4 / 8 / 4 | IL2 | all | 27,239 | 0.965 | 0.958 | 0.964 | 0.937 |
| depth 4 × 50 trees | 8 / 4 / 8 / 4 | IL2 | \|η\|<0.1 | 1,495 | 0.969 | 0.967 | 0.969 | 0.962 |
| depth 4 × 50 trees | 8 / 4 / 8 / 4 | IL2 | 0.3-0.5 | 2,915 | 0.973 | 0.971 | 0.973 | 0.964 |
| depth 4 × 50 trees | 8 / 4 / 8 / 4 | IL2 | 0.7-0.9 | 2,919 | 0.970 | 0.965 | 0.969 | 0.952 |
| depth 4 × 50 trees | 8 / 4 / 8 / 4 | IL2 | 1.3-1.5 | 2,889 | 0.958 | 0.946 | 0.957 | 0.906 |
| depth 4 × 50 trees | 8 / 4 / 8 / 4 | IL2 | 1.7-1.9 | 1,950 | 0.964 | 0.953 | 0.963 | 0.914 |
| depth 4 × 50 trees | 8 / 4 / 8 / 4 | ID1 | all | 17,506 | 0.969 | 0.958 | 0.964 | 0.920 |
| depth 4 × 50 trees | 8 / 4 / 8 / 4 | ID1 | 1.3-1.5 | 2,596 | 0.971 | 0.953 | 0.965 | 0.928 |
| depth 4 × 50 trees | 8 / 4 / 8 / 4 | ID1 | 1.7-1.9 | 3,139 | 0.970 | 0.962 | 0.965 | 0.923 |
| depth 4 × 50 trees | 8 / 4 / 8 / 4 | ID1 | 2.1-2.3 | 2,905 | 0.962 | 0.951 | 0.956 | 0.898 |
| depth 4 × 50 trees | 8 / 4 / 8 / 4 | ID1 | \|η\|>=2.3 | 1,665 | 0.968 | 0.948 | 0.953 | 0.900 |
| depth 4 × 50 trees | 8 / 4 / 8 / 4 | ID2 | all | 14,348 | 0.970 | 0.955 | 0.967 | 0.922 |
| depth 4 × 50 trees | 8 / 4 / 8 / 4 | ID2 | 1.3-1.5 | 954 | 0.976 | 0.940 | 0.975 | 0.923 |
| depth 4 × 50 trees | 8 / 4 / 8 / 4 | ID2 | 1.7-1.9 | 3,162 | 0.972 | 0.959 | 0.968 | 0.927 |
| depth 4 × 50 trees | 8 / 4 / 8 / 4 | ID2 | 2.1-2.3 | 2,946 | 0.960 | 0.949 | 0.956 | 0.901 |
| depth 4 × 50 trees | 8 / 4 / 8 / 4 | ID2 | \|η\|>=2.3 | 1,685 | 0.964 | 0.947 | 0.958 | 0.909 |
| depth 4 × 50 trees, outer slots 8 / 4 / 8 / 4 | 8 / 4 / 8 / 4 | IL1 | all | 33,919 | 0.959 | 0.947 | 0.956 | 0.924 |
| depth 4 × 50 trees, outer slots 8 / 4 / 8 / 4 | 8 / 4 / 8 / 4 | IL1 | \|η\|<0.1 | 1,475 | 0.975 | 0.972 | 0.974 | 0.961 |
| depth 4 × 50 trees, outer slots 8 / 4 / 8 / 4 | 8 / 4 / 8 / 4 | IL1 | 0.3-0.5 | 2,876 | 0.973 | 0.971 | 0.973 | 0.956 |
| depth 4 × 50 trees, outer slots 8 / 4 / 8 / 4 | 8 / 4 / 8 / 4 | IL1 | 0.7-0.9 | 2,855 | 0.969 | 0.962 | 0.967 | 0.949 |
| depth 4 × 50 trees, outer slots 8 / 4 / 8 / 4 | 8 / 4 / 8 / 4 | IL1 | 1.3-1.5 | 2,905 | 0.948 | 0.924 | 0.942 | 0.900 |
| depth 4 × 50 trees, outer slots 8 / 4 / 8 / 4 | 8 / 4 / 8 / 4 | IL1 | 1.7-1.9 | 2,981 | 0.948 | 0.926 | 0.944 | 0.910 |
| depth 4 × 50 trees, outer slots 8 / 4 / 8 / 4 | 8 / 4 / 8 / 4 | IL1 | 2.1-2.3 | 2,630 | 0.950 | 0.940 | 0.947 | 0.886 |
| depth 4 × 50 trees, outer slots 8 / 4 / 8 / 4 | 8 / 4 / 8 / 4 | IL1 | \|η\|>=2.3 | 1,409 | 0.957 | 0.944 | 0.954 | 0.887 |
| depth 4 × 50 trees, outer slots 8 / 4 / 8 / 4 | 8 / 4 / 8 / 4 | IL2 | all | 27,239 | 0.965 | 0.958 | 0.964 | 0.937 |
| depth 4 × 50 trees, outer slots 8 / 4 / 8 / 4 | 8 / 4 / 8 / 4 | IL2 | \|η\|<0.1 | 1,495 | 0.969 | 0.967 | 0.969 | 0.962 |
| depth 4 × 50 trees, outer slots 8 / 4 / 8 / 4 | 8 / 4 / 8 / 4 | IL2 | 0.3-0.5 | 2,915 | 0.973 | 0.971 | 0.973 | 0.964 |
| depth 4 × 50 trees, outer slots 8 / 4 / 8 / 4 | 8 / 4 / 8 / 4 | IL2 | 0.7-0.9 | 2,919 | 0.970 | 0.965 | 0.969 | 0.952 |
| depth 4 × 50 trees, outer slots 8 / 4 / 8 / 4 | 8 / 4 / 8 / 4 | IL2 | 1.3-1.5 | 2,889 | 0.958 | 0.943 | 0.957 | 0.906 |
| depth 4 × 50 trees, outer slots 8 / 4 / 8 / 4 | 8 / 4 / 8 / 4 | IL2 | 1.7-1.9 | 1,950 | 0.964 | 0.952 | 0.963 | 0.914 |
| depth 4 × 50 trees, outer slots 8 / 4 / 8 / 4 | 8 / 4 / 8 / 4 | ID1 | all | 17,506 | 0.969 | 0.957 | 0.964 | 0.920 |
| depth 4 × 50 trees, outer slots 8 / 4 / 8 / 4 | 8 / 4 / 8 / 4 | ID1 | 1.3-1.5 | 2,596 | 0.971 | 0.954 | 0.966 | 0.928 |
| depth 4 × 50 trees, outer slots 8 / 4 / 8 / 4 | 8 / 4 / 8 / 4 | ID1 | 1.7-1.9 | 3,139 | 0.970 | 0.961 | 0.966 | 0.923 |
| depth 4 × 50 trees, outer slots 8 / 4 / 8 / 4 | 8 / 4 / 8 / 4 | ID1 | 2.1-2.3 | 2,905 | 0.960 | 0.951 | 0.956 | 0.898 |
| depth 4 × 50 trees, outer slots 8 / 4 / 8 / 4 | 8 / 4 / 8 / 4 | ID1 | \|η\|>=2.3 | 1,665 | 0.966 | 0.947 | 0.951 | 0.900 |
| depth 4 × 50 trees, outer slots 8 / 4 / 8 / 4 | 8 / 4 / 8 / 4 | ID2 | all | 14,348 | 0.970 | 0.954 | 0.967 | 0.922 |
| depth 4 × 50 trees, outer slots 8 / 4 / 8 / 4 | 8 / 4 / 8 / 4 | ID2 | 1.3-1.5 | 954 | 0.976 | 0.955 | 0.976 | 0.923 |
| depth 4 × 50 trees, outer slots 8 / 4 / 8 / 4 | 8 / 4 / 8 / 4 | ID2 | 1.7-1.9 | 3,162 | 0.972 | 0.958 | 0.968 | 0.927 |
| depth 4 × 50 trees, outer slots 8 / 4 / 8 / 4 | 8 / 4 / 8 / 4 | ID2 | 2.1-2.3 | 2,946 | 0.960 | 0.947 | 0.956 | 0.901 |
| depth 4 × 50 trees, outer slots 8 / 4 / 8 / 4 | 8 / 4 / 8 / 4 | ID2 | \|η\|>=2.3 | 1,685 | 0.963 | 0.945 | 0.960 | 0.909 |

## Cost of the scoring forests (nodes measured; LUTs estimated)

High-cost case: 12 LUTs per trained split node. Low-cost case: 1.5 LUTs per node plus 20 per tree. Both pipelines of a processor. VU13P: 1,728,000 LUTs; the budget for trees in the hardware document is half, 864,000.

| ranker | configuration | forests per pipeline | high-cost LUTs per processor | share of a VU13P | low-cost LUTs per processor | share |
|---|---|---|---|---|---|---|
| depth 3 × 20 trees | Part C, one stage, all eight surfaces with the ruled slots | 236 | 779k | 45 % | 286k | 17 % |
| depth 3 × 20 trees | two-step: outer 16 / 4 / 16 / 8, inner 128 / 32 / 32 / 32 | 268 | 888k | 51 % | 325k | 19 % |
| depth 3 × 20 trees | two-step: outer 16 / 4 / 16 / 8, inner 8 / 4 / 8 / 4 | 68 | 225k | 13 % | 82k | 5 % |
| depth 3 × 20 trees | two-step: outer 8 / 4 / 8 / 4, inner 8 / 4 / 8 / 4 | 48 | 159k | 9 % | 58k | 3 % |
| depth 4 × 50 trees | Part C, one stage, all eight surfaces with the ruled slots | 236 | 3658k | 212 % | 929k | 54 % |
| depth 4 × 50 trees | two-step: outer 16 / 4 / 16 / 8, inner 128 / 32 / 32 / 32 | 268 | 4134k | 239 % | 1053k | 61 % |
| depth 4 × 50 trees | two-step: outer 16 / 4 / 16 / 8, inner 16 / 8 / 16 / 8 | 92 | 1383k | 80 % | 357k | 21 % |
| depth 4 × 50 trees | two-step: outer 16 / 4 / 16 / 8, inner 8 / 4 / 8 / 4 | 68 | 998k | 58 % | 261k | 15 % |
| depth 4 × 50 trees | two-step: outer 8 / 4 / 8 / 4, inner 8 / 4 / 8 / 4 | 48 | 710k | 41 % | 185k | 11 % |

