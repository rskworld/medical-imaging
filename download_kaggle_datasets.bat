@echo off
REM Medical Imaging Dataset - Kaggle Download Script
REM =================================================
REM 
REM Project: Medical Imaging Dataset
REM Website: https://rskworld.in
REM Contact: help@rskworld.in, support@rskworld.in
REM Phone: +91 93305 39277
REM Founder: Molla Samser
REM Designer & Tester: Rima Khatun
REM
REM This script helps download datasets from Kaggle

echo ========================================
echo Kaggle Dataset Downloader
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
echo 1. Chest X-Ray Images (Pneumonia)
echo 2. NIH Chest X-ray Dataset
echo 3. Brain MRI Images for Brain Tumor Detection
echo 4. Medical MNIST
echo.

set /p choice="Enter dataset number (1-4): "

if "%choice%"=="1" (
    echo Downloading Chest X-Ray Images...
    kaggle datasets download -d paultimothymooney/chest-xray-pneumonia
    echo Extracting...
    python -m zipfile -e chest-xray-pneumonia.zip data/temp/
    echo Dataset downloaded to data/temp/
)

if "%choice%"=="2" (
    echo Downloading NIH Chest X-ray Dataset...
    echo WARNING: This is a large dataset (~40 GB)
    kaggle datasets download -d nih-chest-xrays/data
    echo Extracting...
    python -m zipfile -e data.zip data/temp/
    echo Dataset downloaded to data/temp/
)

if "%choice%"=="3" (
    echo Downloading Brain MRI Images...
    kaggle datasets download -d navoneel/brain-mri-images-for-brain-tumor-detection
    echo Extracting...
    python -m zipfile -e brain-mri-images-for-brain-tumor-detection.zip data/temp/
    echo Dataset downloaded to data/temp/
)

if "%choice%"=="4" (
    echo Downloading Medical MNIST...
    kaggle datasets download -d andrewmvd/medical-mnist
    echo Extracting...
    python -m zipfile -e medical-mnist.zip data/temp/
    echo Dataset downloaded to data/temp/
)

echo.
echo Download complete!
echo Please organize the images into the appropriate directories.
pause
