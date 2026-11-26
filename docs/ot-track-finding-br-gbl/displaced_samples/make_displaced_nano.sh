#!/bin/bash
# Make the study's AAAA nano from one fetched displaced RelVal file, with exactly canon_v5's posture
# (cmsDriver line copied from /Users/nmangane/smartpixels/cmssw/work/canon_v5/spstudy_AAAA_f01_cfg.py, only the
# paths, the event count and the threads changed). Run inside the CMSSW_20_1_0_pre1 container work area that
# produced canon_v5 (the arm tree), after cmsenv. Not run by the agent.
#
#   bash make_displaced_nano.sh <input .root> <output .root> [events, default 100] [threads, default 1]
set -euo pipefail
IN=${1:?input}; OUTF=${2:?output}; NEV=${3:-100}; NT=${4:-1}
CFG=${OUTF%.root}_cfg.py
cmsDriver.py displaced_AAAA_cfg -s NANO:@L1TSPStudyNanoV3+@SPActiveLayersAAAA --conditions auto:phase2_realistic_T35 \
  --geometry ExtendedRun4D121 --era Phase2C22I13M9 --procModifiers nano_l1_hlt --datatier NANOAODSIM \
  --eventcontent NANOAODSIM --filein "file:$IN" --fileout "file:$OUTF" --python_filename "$CFG" -n "$NEV" --mc \
  --nThreads "$NT" --no_exec \
  --customise_commands 'import DPGAnalysis.Phase3SmartPixelsNanoAOD.l1tPh3SmartPixelsNano_cff as p3nano; from DPGAnalysis.Phase3SmartPixelsNanoAOD.l1tPh3SmartPixelsNanoFlavours_cff import smartPixelsNanoParams; smartPixelsNanoParams(process, trackInputMode='"'"'rebuildTracksFromStubs'"'"', extendedTracks=True, promptHnpar=5, angleSource='"'"'emu'"'"'); process = p3nano.produceMiniAODGenInputs(process)'
cmsRun "$CFG"
