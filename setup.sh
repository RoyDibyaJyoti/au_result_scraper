#!/bin/bash

# setup.sh
# Prefer Homebrew Python 3.11 (with python-tk@3.11 installed).
if [ -x "/opt/homebrew/bin/python3.11" ]; then
	/opt/homebrew/bin/python3.11 -m venv au_result
else
	python3 -m venv au_result
fi
source au_result/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
echo "✓ Setup complete! Run: python main.py"