@echo off

echo "update version string"
git log HEAD~1..HEAD --graph --all --decorate --oneline | perl -wnl -E "say \"git_commit_info = '$_'\"" >gyoutube/generated/__version__.py

echo "clean up existing binaries..."
rm -r dist/*

echo "building main.py"
uv run pyinstaller --distpath=dist --specpath=dist --name=gyoutube --onefile --console app.py

echo "copying to the deployment folder"
coreutils cp dist/gyoutube.exe %DEPLOY_DIR%\gyoutube.exe
