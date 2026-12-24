# One-Command End-to-End Pipeline Script (PowerShell)
# Usage:
#   .\run_all.ps1 -Mock -All -OutputRoot _repro_mock
#   .\run_all.ps1 -All -Runs 3 -OutputRoot _repro_real
#   .\run_all.ps1 -Mock -Pair P01_late_checkout_fee -OutputRoot _tmp_check

param (
    [switch]$Mock,
    [switch]$All,
    [string]$Pair = "",
    [int]$Runs = 1,
    [string]$OutputRoot = "",
    [switch]$SkipTV3Extract
)

$ErrorActionPreference = "Stop"

Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host " TV3 + TV4 End-to-End Pipeline (AST-Diff Regression Test Generation)" -ForegroundColor Cyan
Write-Host "======================================================================" -ForegroundColor Cyan

$CurrentDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location -LiteralPath $CurrentDir

$RepoRoot = Split-Path -Parent $CurrentDir
$TV3Root = Join-Path $RepoRoot "tv3_astdiff"
$InputsPath = Join-Path $RepoRoot "experiments\extraction\llm_inputs.jsonl"
$TargetRoot = if ($OutputRoot -ne "") { $OutputRoot } else { Join-Path $CurrentDir "_repro_output" }

# 1. Environment Verification
Write-Host "`n[1/4] Verifying Python Environment..." -ForegroundColor Yellow
python --version
python -c "import pytest, pandas, google.genai; print('All core libraries verified.')"

# 2. Verify TV3 Inputs (read-only by default; extract into temp if requested)
Write-Host "`n[2/4] Checking TV3 dataset & llm_inputs.jsonl (read-only)..." -ForegroundColor Yellow
if (-not (Test-Path -LiteralPath $InputsPath)) {
    throw "Missing TV3 inputs at: $InputsPath"
}
if (-not $SkipTV3Extract) {
    $ValidateOut = Join-Path $TargetRoot "tv3_dataset_ground_truth.csv"
    python "$TV3Root\src\validate_dataset.py" "$TV3Root\dataset\pairs" "$ValidateOut"
}

# 3. Run TV4 Generation + Runner + Metrics + TV3 drift_eval/run_smells
Write-Host "`n[3/4] Running TV4 Pipeline -> $TargetRoot ..." -ForegroundColor Yellow
$RunArgs = @(
    "--inputs", $InputsPath,
    "--output-root", $TargetRoot,
    "--runs", "$Runs",
    "--run-tv3-eval"
)
if ($All -or ($Pair -eq "")) {
    $RunArgs += "--all"
} else {
    $RunArgs += "--pair", $Pair
}
if ($Mock) {
    $RunArgs += "--mock"
}

python "$CurrentDir\run_pipeline.py" @RunArgs

# 4. Optional TV3 Figures (only if matplotlib is installed)
Write-Host "`n[4/4] Checking optional TV3 figure generation..." -ForegroundColor Yellow
$HasMpl = python -c "import importlib.util; print(1 if importlib.util.find_spec('matplotlib') else 0)"
if ($HasMpl -eq "1" -and (Test-Path -LiteralPath (Join-Path $TargetRoot "tv3_eval\drift_summary.json"))) {
    $FigDir = Join-Path $TargetRoot "tv3_figures"
    python "$TV3Root\src\plot_results.py" (Join-Path $TargetRoot "tv3_eval") $FigDir
} else {
    Write-Host "Skipping plot_results.py (matplotlib not installed or drift_summary.json absent)."
}

Write-Host "`n======================================================================" -ForegroundColor Green
Write-Host " END-TO-END PIPELINE COMPLETE" -ForegroundColor Green
Write-Host " Results written to: $TargetRoot" -ForegroundColor Green
Write-Host " Original outputs_run1..3/ and results/ were NOT modified." -ForegroundColor Green
Write-Host "======================================================================" -ForegroundColor Green
