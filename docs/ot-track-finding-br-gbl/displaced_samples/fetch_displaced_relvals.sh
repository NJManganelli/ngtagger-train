#!/bin/bash
# Fetch a few files of the displaced D121 PU200 RelVals for the OT track-finding study (phase 2, part B).
# For the physicist, on a machine with a CMS grid proxy (e.g. lxplus). The agent never ran this, and never reaches EOS.
#
#   bash fetch_displaced_relvals.sh <target dir> [files per sample, default 2] [sample ...]
#
# Default samples (paths from the public cms-L1TK/MCsamples lists, RelVal_2010_D121, copied beside this script):
#   PU200_DoubleMuFlatPt1p5To8Dxy100   displaced muon gun, pT 1.5-8 GeV  (first choice: efficiency against |d0|)
#   PU200_DisplacedSUSY_14TeV          long-lived SUSY, physics-like     (second choice)
# Optional: PU200_DoubleMuFlatPt1To100Dxy100, PU200_DoubleEFlatPt1p5To8Dxy100, PU200_DisplacedBeam_TTbar_14TeV.
#
# Check the file sizes first:  xrdfs eoscms.cern.ch stat /eos/cms<path>
# Event counts per dataset:     dasgoclient -query="file dataset=<dataset> | grep file.name, file.nevents"
set -euo pipefail
OUT=${1:?usage: fetch_displaced_relvals.sh <target dir> [files per sample] [sample ...]}
N=${2:-2}
shift $(( $# >= 2 ? 2 : 1 ))
SAMPLES=("$@")
[ ${#SAMPLES[@]} -eq 0 ] && SAMPLES=(PU200_DoubleMuFlatPt1p5To8Dxy100 PU200_DisplacedSUSY_14TeV)
HERE=$(cd "$(dirname "$0")" && pwd)
REDIR=${REDIR:-root://eoscms.cern.ch//eos/cms}        # or root://cms-xrd-global.cern.ch/ outside CERN
for s in "${SAMPLES[@]}"; do
  list="$HERE/$s.files.txt"
  [ -f "$list" ] || { echo "no file list $list"; exit 1; }
  mkdir -p "$OUT/$s"
  head -n "$N" "$list" | while read -r p; do
    echo "xrdcp $REDIR$p"
    xrdcp -f "$REDIR$p" "$OUT/$s/"
  done
done
# The study rebuilds the tracks from the persisted stub tier (canon_v5 posture). Check each fetched file carries it:
for f in "$OUT"/*/*.root; do
  echo "== $f"
  edmDumpEventContent "$f" | grep -E "TTStub|TTStubAssociationMap|TTClusterAssociationMap|TrackingParticle|offlineBeamSpot" \
    || echo "   MISSING the stub tier: this file cannot be used with rebuildTracksFromStubs"
done
ls -la "$OUT"/*/
