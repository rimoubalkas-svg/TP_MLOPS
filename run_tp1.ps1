# run_tp1.ps1 - rejoue l'integralite du TP1

# 1. Generation des donnees
python donnees.py

# 2. Serie d'entrainements
foreach ($p in '100 4', '200 8', '300 12', '500 16', '600 24') {
    $a = $p -split ' '
    Write-Host ">>> n_estimators=$($a[0])  max_depth=$($a[1])" -ForegroundColor Cyan
    python src/train.py $a[0] $a[1]
}

Write-Host 'TP1 termine - consultez http://127.0.0.1:5000' -ForegroundColor Green
