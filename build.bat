@echo off
pyinstaller --noconfirm --onefile --console --name genome-lab --add-data "bin;bin" --add-data "assets;assets" main.py
echo Built dist\genome-lab.exe
