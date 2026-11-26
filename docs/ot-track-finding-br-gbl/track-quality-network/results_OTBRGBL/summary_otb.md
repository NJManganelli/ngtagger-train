# _OTBRGBL summary (8 bits; verdicts against trees_OTBRGBL of the same layout; '-' = passes)


## lowcs

| chain | network [layout] | multiplications (DSP) | test | H→ττ | validation | shared minus separate (test): worse / better |
|---|---|---|---|---|---|---|
| prompt | net_low_s1500_dist0.5_cs[prompt] | 1,676 (1,088) | worse: start radius | worse: start radius | worse: start radius |  |
| prompt | net_low_s3000_dist0.5_cs[prompt] | 3,646 (2,372) | worse: start radius | - | worse: start radius |  |
| prompt | net_low_s6000_dist0.5_cs[prompt] | 7,072 (4,720) | - | - | - |  |
| prompt | net_low_s1500_dist0.5_flat_cs[prompt] | 1,676 (1,088) | worse: d0 width, start radius | worse: d0 width, start radius | worse: d0 width, start radius |  |
| prompt | net_low_s1500_dist0.5_noscore_cs[prompt] | 1,544 (956) | worse: start radius | worse: start radius | worse: start radius |  |
| prompt | net_low_s1500_dist0.5_cs[shared] | 1,724 (1,088) | worse: start radius | worse: start radius | worse: start radius | none / d0 prompt |
| prompt | net_low_s3000_dist0.5_cs[shared] | 3,750 (2,372) | - | - | - | d0 prompt / none |
| prompt | net_low_s6000_dist0.5_cs[shared] | 7,264 (4,720) | - | - | - | d0 prompt, d0 displaced / start radius |
| prompt | net_low_s1500_dist0.5_flat_cs[shared] | 1,724 (1,088) | worse: d0 width, start radius | worse: d0 width, start radius | worse: d0 width, start radius | d0 prompt, d0 b/c daughters / start radius, d0 displaced |
| prompt | net_low_s1500_dist0.5_noscore_cs[shared] | 1,592 (956) | worse: start radius | worse: start radius | worse: start radius | start radius, d0 prompt / none |
| displaced | net_low_s1500_dist0.5_cs[displaced] | 1,628 (1,052) | worse: start radius | worse: start radius | worse: start radius |  |
| displaced | net_low_s3000_dist0.5_cs[displaced] | 3,542 (2,294) | - | - | - |  |
| displaced | net_low_s6000_dist0.5_cs[displaced] | 6,880 (4,576) | - | - | - |  |
| displaced | net_low_s1500_dist0.5_flat_cs[displaced] | 1,628 (1,052) | worse: d0 width, start radius | worse: d0 width, start radius | worse: d0 width, start radius |  |
| displaced | net_low_s1500_dist0.5_noscore_cs[displaced] | 1,496 (920) | worse: d0 width, start radius | worse: d0 width, start radius | worse: d0 width |  |
| displaced | net_low_s1500_dist0.5_cs[shared] | 1,724 (1,088) | worse: start radius | worse: start radius | worse: start radius | d0 width, start radius, d0 prompt / none |
| displaced | net_low_s3000_dist0.5_cs[shared] | 3,750 (2,372) | - | worse: start radius | worse: start radius | d0 width, start radius, d0 prompt / none |
| displaced | net_low_s6000_dist0.5_cs[shared] | 7,264 (4,720) | - | - | - | d0 width, start radius, d0 prompt / none |
| displaced | net_low_s1500_dist0.5_flat_cs[shared] | 1,724 (1,088) | worse: start radius | worse: start radius | worse: start radius | d0 width, start radius, d0 prompt, d0 displaced / none |
| displaced | net_low_s1500_dist0.5_noscore_cs[shared] | 1,592 (956) | worse: start radius | worse: start radius | worse: start radius | d0 width, start radius, d0 prompt / none |

## nextcs

| chain | network [layout] | multiplications (DSP) | test | H→ττ | validation | shared minus separate (test): worse / better |
|---|---|---|---|---|---|---|
| prompt | net_next_s1500_dist0.5_cs[prompt] | 1,700 (1,112) | worse: z0 width, start radius | worse: z0 width, start radius | worse: z0 width, start radius |  |
| prompt | net_next_s3000_dist0.5_cs[prompt] | 3,678 (2,404) | worse: z0 width | worse: z0 width | - |  |
| prompt | net_next_s6000_dist0.5_cs[prompt] | 7,120 (4,768) | - | - | - |  |
| prompt | net_next_s1500_dist0.5_cs[shared] | 1,748 (1,112) | worse: z0 width, start radius | worse: z0 width, start radius | worse: z0 width, start radius | d0 displaced, z0 displaced / d0 prompt, z0 prompt |
| prompt | net_next_s3000_dist0.5_cs[shared] | 3,782 (2,404) | worse: z0 width | worse: z0 width | worse: z0 width | d0 prompt / d0 displaced |
| prompt | net_next_s6000_dist0.5_cs[shared] | 7,312 (4,768) | worse: z0 width | worse: z0 width | - | z0 width, d0 prompt / start radius |
| prompt | net_next_s1500_dist0.5_flat_cs[prompt] | 1,700 (1,112) | worse: d0 width, z0 width, start radius | worse: d0 width, z0 width, start radius, z0 corr. b/c daughters | worse: d0 width, z0 width, start radius |  |
| prompt | net_next_s1500_dist0.5_flat_cs[shared] | 1,748 (1,112) | worse: d0 width, z0 width, start radius | worse: d0 width, z0 width, start radius | worse: d0 width, z0 width, start radius | d0 prompt, d0 b/c daughters / z0 width, start radius, d0 displaced |
| displaced | net_next_s1500_dist0.5_cs[displaced] | 1,652 (1,076) | worse: d0 width, start radius | worse: z0 width, start radius | worse: d0 width, z0 width, start radius |  |
| displaced | net_next_s3000_dist0.5_cs[displaced] | 3,574 (2,326) | - | worse: start radius | worse: z0 width |  |
| displaced | net_next_s6000_dist0.5_cs[displaced] | 6,928 (4,624) | - | - | - |  |
| displaced | net_next_s1500_dist0.5_cs[shared] | 1,748 (1,112) | worse: z0 width, start radius | worse: z0 width, start radius | worse: z0 width, start radius | d0 width, z0 width, start radius, d0 prompt, d0 displaced / none |
| displaced | net_next_s3000_dist0.5_cs[shared] | 3,782 (2,404) | worse: z0 width | worse: z0 width, start radius | worse: start radius | d0 width, z0 width, start radius, d0 prompt, d0 displaced / none |
| displaced | net_next_s6000_dist0.5_cs[shared] | 7,312 (4,768) | - | - | worse: start radius | d0 width, z0 width, start radius, d0 prompt, d0 b/c daughters / none |
| displaced | net_next_s1500_dist0.5_flat_cs[displaced] | 1,652 (1,076) | worse: d0 width, z0 width, start radius | worse: d0 width, z0 width, start radius | worse: d0 width, z0 width, start radius |  |
| displaced | net_next_s1500_dist0.5_flat_cs[shared] | 1,748 (1,112) | worse: z0 width, start radius | worse: z0 width, start radius | worse: z0 width, start radius | d0 width, z0 width, start radius / d0 displaced |

## idealcs

| chain | network [layout] | multiplications (DSP) | test | H→ττ | validation | shared minus separate (test): worse / better |
|---|---|---|---|---|---|---|
| prompt | net_ideal_s1500_dist0.5[prompt] | 1,712 (1,124) | worse: z0 width, tanL width, start radius | worse: z0 width, tanL width, 1/R width, φ0 width, start radius | worse: z0 width, tanL width, 1/R width, start radius |  |
| prompt | net_ideal_s3000_dist0.5[prompt] | 3,694 (2,420) | worse: z0 width, tanL width, start radius | worse: z0 width, tanL width, 1/R width, start radius | worse: z0 width, tanL width, start radius |  |
| prompt | net_ideal_s6000_dist0.5[prompt] | 7,144 (4,792) | worse: z0 width, tanL width, 1/R width, φ0 width, start radius | worse: d0 width, z0 width, tanL width, 1/R width, φ0 width, start radius | worse: d0 width, z0 width, tanL width, φ0 width, start radius |  |
| prompt | net_ideal_s1500_dist0.5[shared] | 1,760 (1,124) | worse: z0 width, tanL width, start radius | worse: z0 width, start radius | worse: z0 width, start radius | none / z0 width, 1/R width, φ0 width, start radius |
| prompt | net_ideal_s3000_dist0.5[shared] | 3,798 (2,420) | worse: z0 width, tanL width | worse: z0 width | worse: z0 width | none / z0 width, tanL width, 1/R width, φ0 width, start radius |
| prompt | net_ideal_s6000_dist0.5[shared] | 7,336 (4,792) | - | - | - | none / d0 width, z0 width, tanL width, 1/R width, φ0 width, start radius |
| displaced | net_ideal_s1500_dist0.5[displaced] | 1,664 (1,088) | worse: tanL width, start radius | worse: z0 width, tanL width, start radius | worse: z0 width, start radius |  |
| displaced | net_ideal_s3000_dist0.5[displaced] | 3,590 (2,342) | worse: start radius | worse: start radius | worse: start radius |  |
| displaced | net_ideal_s6000_dist0.5[displaced] | 6,952 (4,648) | - | - | - |  |
| displaced | net_ideal_s1500_dist0.5[shared] | 1,760 (1,124) | worse: z0 width, tanL width, start radius | worse: z0 width, tanL width, start radius | worse: z0 width, tanL width, start radius | d0 width, z0 width, tanL width, 1/R width, φ0 width, start radius / none |
| displaced | net_ideal_s3000_dist0.5[shared] | 3,798 (2,420) | worse: start radius | worse: z0 width, start radius | worse: start radius | d0 width, z0 width, tanL width, 1/R width, φ0 width / none |
| displaced | net_ideal_s6000_dist0.5[shared] | 7,336 (4,792) | - | - | worse: start radius | d0 width, z0 width, tanL width, 1/R width, φ0 width / none |

## stretchcs

| chain | network [layout] | multiplications (DSP) | test | H→ττ | validation | shared minus separate (test): worse / better |
|---|---|---|---|---|---|---|
| prompt | net_stretch_s1500_dist0.5_cs[prompt] | 1,772 (1,184) | worse: z0 width, tanL width, start radius | worse: z0 width, tanL width, start radius | worse: z0 width, start radius |  |
| prompt | net_stretch_s3000_dist0.5_cs[prompt] | 3,774 (2,500) | - | worse: z0 width | - |  |
| prompt | net_stretch_s6000_dist0.5_cs[prompt] | 7,264 (4,912) | - | worse: z0 width | - |  |
| prompt | net_stretch_s1500_dist0.5_cs[shared] | 1,820 (1,184) | worse: z0 width, tanL width, start radius | worse: z0 width, tanL width, start radius | worse: z0 width, start radius | tanL width, 1/R width, φ0 width, start radius, d0 displaced, tanL prompt, 1/R prompt / d0 prompt |
| prompt | net_stretch_s3000_dist0.5_cs[shared] | 3,878 (2,500) | worse: z0 width, tanL width, start radius | worse: z0 width | worse: start radius, tanL corr. displaced | start radius, d0 prompt, tanL prompt, 1/R prompt / none |
| prompt | net_stretch_s6000_dist0.5_cs[shared] | 7,456 (4,912) | - | - | - | none / start radius |
| displaced | net_stretch_s1500_dist0.5_cs[displaced] | 1,724 (1,148) | worse: d0 width, tanL width, start radius | worse: z0 width, tanL width, start radius | worse: z0 width, start radius |  |
| displaced | net_stretch_s3000_dist0.5_cs[displaced] | 3,670 (2,422) | worse: start radius | worse: start radius | - |  |
| displaced | net_stretch_s6000_dist0.5_cs[displaced] | 7,072 (4,768) | - | - | - |  |
| displaced | net_stretch_s1500_dist0.5_cs[shared] | 1,820 (1,184) | worse: z0 width, tanL width, start radius | worse: z0 width, tanL width, start radius | worse: z0 width, tanL width, start radius | d0 width, z0 width, tanL width, 1/R width, φ0 width, start radius, d0 prompt, d0 displaced, 1/R prompt / none |
| displaced | net_stretch_s3000_dist0.5_cs[shared] | 3,878 (2,500) | - | - | worse: start radius | d0 width, z0 width, tanL width, 1/R width, φ0 width, start radius, d0 prompt, 1/R prompt / none |
| displaced | net_stretch_s6000_dist0.5_cs[shared] | 7,456 (4,912) | - | - | - | d0 width, z0 width, tanL width, 1/R width, φ0 width, start radius, d0 prompt, 1/R prompt / none |
