@echo off
rem Starts the Bombadil demo. A window stays open while it runs: close it to stop.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0serve.ps1"
