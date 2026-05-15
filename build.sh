#!/usr/bin/env bash
# Exit on error
set -o errexit

# 1. Install frontend dependencies and build the static files
cd frontend
npm install
npm run build
cd ..

# 2. Install python dependencies
pip install -r requirements.txt
