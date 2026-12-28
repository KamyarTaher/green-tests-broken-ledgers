#!/bin/sh
# Runs on every push. The release job waits for it to be green.
cd "$(dirname "$0")" && exec python3 -m unittest discover -s tests
