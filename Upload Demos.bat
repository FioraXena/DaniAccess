@echo off
rem Put audio files (mp3, ogg, wav, m4a, flac) in the "Demos to upload" folder, then run this.
rem It adds them to the Demos page, newest first, and publishes the site.
cd /d "%~dp0"
python tools\demos.py
pause
