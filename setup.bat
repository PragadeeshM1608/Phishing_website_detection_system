@echo off
echo ========================================
echo PhishGuard AI - Setup Script
echo ========================================
echo.
echo Installing Python dependencies...
echo.

pip install Flask==3.0.0
pip install flask-cors==4.0.0
pip install scikit-learn==1.4.0
pip install pandas==2.2.0
pip install numpy==1.26.0
pip install imbalanced-learn==0.12.0

echo.
echo ========================================
echo Installation complete!
echo ========================================
echo.
echo Next step: python app.py
echo.
pause
