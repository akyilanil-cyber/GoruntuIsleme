@echo off
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvars64.bat" >nul
cl /nologo /EHsc /O2 /std:c++17 /utf-8 /I C:\opencv\build\include fft_odev.cpp /Fe:fft_odev.exe /link /LIBPATH:C:\opencv\build\x64\vc16\lib opencv_world4140.lib
if errorlevel 1 exit /b 1
set "PATH=C:\opencv\build\x64\vc16\bin;%PATH%"
fft_odev.exe
