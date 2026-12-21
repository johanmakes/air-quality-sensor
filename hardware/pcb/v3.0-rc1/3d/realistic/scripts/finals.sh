#!/bin/bash
cd /home/user/w
S=64; W=1920; H=1440
scripts/go.sh hasl bare top      aqs-v3.0-rc1-white-HASL-bare-top      $S $W 1494
scripts/go.sh hasl bare hero     aqs-v3.0-rc1-white-HASL-bare-angle    $S $W $H
scripts/go.sh enig bare hero     aqs-v3.0-rc1-white-ENIG-bare-angle    $S $W $H
scripts/go.sh hasl bare bottom   aqs-v3.0-rc1-white-HASL-bare-bottom   $S $W 1494
scripts/go.sh hasl assembled hero  aqs-v3.0-rc1-white-JLC-assembled-angle $S $W $H
scripts/go.sh hasl assembled close aqs-v3.0-rc1-white-JLC-assembled-usbc-closeup $S $W $H
scripts/go.sh hasl modules hero  aqs-v3.0-rc1-white-with-modules-angle $S $W $H
echo ALLDONE
