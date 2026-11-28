@echo off
pyinstaller --noconfirm --onefile --console --name genome-lab --add-data "assets;assets" main.py
if not exist dist\bin mkdir dist\bin
if not exist dist\examples mkdir dist\examples
copy /Y bin\*.exe dist\bin\
copy /Y examples\* dist\examples\
echo Built dist\genome-lab.exe with dist\bin and dist\examples
