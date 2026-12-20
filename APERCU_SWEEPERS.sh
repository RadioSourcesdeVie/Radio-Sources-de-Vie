#!/bin/bash
cd "$(dirname "$0")" || exit 1
export PYTHONUTF8=1
source .env
python generate_sweepers.py --api-key "$ANTHROPIC_KEY" --apercu
