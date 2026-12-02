@echo off
setlocal
set PYTHONPATH=%~dp0..\src;%PYTHONPATH%
python -m sonapse_nexus.cli.main %*
