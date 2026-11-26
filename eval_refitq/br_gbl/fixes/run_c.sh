#!/bin/bash
L=/Users/nmangane/smartpixels/scratch_local/br_gbl_fixes/logs
until [ -f $L/jobs_b.txt.DONE ]; do sleep 10; grep -q FAILED $L/run.log && exit 1; done
bash $L/run_lines.sh $L/jobs_c.txt
