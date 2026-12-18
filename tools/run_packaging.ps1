# Phase 4 packaging - executed 2026-11-10 after user confirmation.
# Uses Windows' built-in tar (bsdtar); no extra tools installed.

$ErrorActionPreference = "Stop"
$ROOT = "C:\DSED\rsa2026nov"
$stamp = "202611"

Write-Output "[1/3] raw data package (excluding .inprogress temp files)..."
tar -czf "$ROOT\r-rorochan_1999_raw_$stamp.tar.gz" -C $ROOT --exclude .inprogress raw
if ($LASTEXITCODE -ne 0) { throw "raw tar failed" }

Write-Output "[2/3] site package..."
tar -czf "$ROOT\r-rorochan_1999_site_$stamp.tar.gz" -C $ROOT site
if ($LASTEXITCODE -ne 0) { throw "site tar failed" }

Write-Output "[3/3] verifying..."
tar -tzf "$ROOT\r-rorochan_1999_raw_$stamp.tar.gz" | Measure-Object -Line | ForEach-Object { "raw entries: $($_.Lines)" }
tar -tzf "$ROOT\r-rorochan_1999_site_$stamp.tar.gz" | Measure-Object -Line | ForEach-Object { "site entries: $($_.Lines)" }
Get-ChildItem "$ROOT\*.tar.gz" | ForEach-Object { "{0}: {1:N1} MB" -f $_.Name, ($_.Length/1MB) }
Write-Output "packaging done."
