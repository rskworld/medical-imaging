@echo off
REM Medical Imaging Dataset - CT and MRI Kaggle Downloader
REM ========================================================
REM 
REM Project: Medical Imaging Dataset
REM Website: https://rskworld.in
REM Contact: help@rskworld.in, support@rskworld.in
REM Phone: +91 93305 39277
REM Founder: Molla Samser
REM Designer & Tester: Rima Khatun

echo ========================================
echo CT Scan and MRI Dataset Downloader
echo ========================================
echo.

REM Check if kaggle is installed
python -c "import kaggle" 2>nul
if errorlevel 1 (
    echo Installing Kaggle API...
    pip install kaggle
)

echo.
echo Available datasets:
echo 1. Brain MRI Images for Brain Tumor Detection
echo 2. Medical MNIST (includes CT and MRI)
echo.

set /p choice="Enter dataset number (1-2): "

if "%choice%"=="1" (
    echo Downloading Brain MRI Images...
    kaggle datasets download -d navoneel/brain-mri-images-for-brain-tumor-detection
    echo Extracting...
    python -m zipfile -e brain-mri-images-for-brain-tumor-detection.zip data/temp/mri/
    echo Organizing MRI images...
    python organize_mri_data.py
    echo Dataset downloaded and organized!
)

if "%choice%"=="2" (
    echo Downloading Medical MNIST...
    kaggle datasets download -d andrewmvd/medical-mnist
    echo Extracting...
    python -m zipfile -e medical-mnist.zip data/temp/medmnist/
    echo Organizing by modality...
    python organize_medmnist.py
    echo Dataset downloaded and organized!
)

echo.
echo Download complete!
pause
