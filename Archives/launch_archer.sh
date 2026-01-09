#!/bin/bash
cd /mnt/d/ARCHER_SWARM
export PYTHONPATH="/mnt/d/ARCHER_SWARM/venv/lib/python3.12/site-packages:$PYTHONPATH"
python3 -c "import src.compatibility; import src.main"