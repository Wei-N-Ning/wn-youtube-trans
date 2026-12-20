#!/usr/bin/env bash

echo "update version string"
git log HEAD~1..HEAD --graph --all --decorate --oneline | perl -wnl -E "say \"git_commit_info = '$_'\"" >gyoutube/generated/__version__.py

echo "clean up existing binaries..."
rm -rf dist/*

echo "building main.py"
uv run pyinstaller --distpath=dist --specpath=dist --name=gyoutube --onefile --console gyoutube.py

