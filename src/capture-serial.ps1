# Records the serial output of the button_read sketch as CSV files, in the same layout as
# src/spectrometer_logger.py, and keeps a text copy of every line received.
# The device does the readings and the absorbance; this script only records them.
#
#   powershell -ExecutionPolicy Bypass -File src\capture-serial.ps1 -Port COM11 -Label apple
#
# Writes to CaptureDir (default spectrometer-data\serial-captures):
#   device-<label>-<time>.txt            every line received, with a timestamp
# Writes to OutDir (default spectrometer-data\juice-sessions):
#   raw-readings-<time>.csv              every reading (dark, lit, net, flag)
#   absorbance-results-<time>.csv        absorbance per band after each kept sample reading
#
# Close the Arduino Serial Monitor first: it holds the port. Stop with Ctrl+C.
# -ReplayFile FILE reads a saved device-*.txt instead of a port, for testing.

param(
    [string]$Port,
    [Parameter(Mandatory = $true)][string]$Label,
    [string]$OutDir = (Join-Path $PSScriptRoot "spectrometer-data\juice-sessions"),
    [string]$CaptureDir = (Join-Path $PSScriptRoot "spectrometer-data\serial-captures"),
    [string]$ReplayFile
)

$Inv = [System.Globalization.CultureInfo]::InvariantCulture
$BANDS = @("F1_405", "F2_425", "F3_475", "F4_515", "F5_550", "F6_640",
           "F7_690", "F8_745", "FZ_450", "FY_555", "FXL_600", "NIR_855")
$WAVELENGTH = @{ "F1_405" = 405; "F2_425" = 425; "F3_475" = 475; "F4_515" = 515;
                 "F5_550" = 550; "F6_640" = 640; "F7_690" = 690; "F8_745" = 745;
                 "FZ_450" = 450; "FY_555" = 555; "FXL_600" = 600; "NIR_855" = 855 }
$RAW_COLUMNS = "timestamp,kind,label,repeat_index,kept,gain,integration_x,band,wavelength_nm,dark,lit,net,flag"
$ABS_COLUMNS = "timestamp,label,gain,integration_x,band,wavelength_nm,blank_mean_net,blank_sd,sample_mean_net,sample_sd,absorbance,absorbance_sd,excluded_reason,sample_reading"

# Mutable state, used by the functions below.
$script:block = $null          # reading being received
$script:absLines = New-Object System.Collections.ArrayList
$script:inAbs = $false
$script:netsKept = @{}         # "kind|band" -> kept net counts
$script:badKept = @{}         # "kind|band" -> a kept reading was weak or saturated
$script:keptCount = @{ blank = 0; sample = 0 }
$script:curGain = ""
$script:curInt = ""

function Format-Num($x) {
    if ($null -eq $x) { return "" }
    return ([double]$x).ToString("R", $Inv)
}

# Mean and sample sd (sd is $null for fewer than two values).
function Get-Stat($values) {
    $n = $values.Count
    $sum = 0.0
    foreach ($v in $values) { $sum += [double]$v }
    $mean = $sum / $n
    if ($n -lt 2) { return @($mean, $null) }
    $ss = 0.0
    foreach ($v in $values) { $ss += ([double]$v - $mean) * ([double]$v - $mean) }
    return @($mean, [math]::Sqrt($ss / ($n - 1)))
}

function Add-KeptNet($kind, $band, $net, $flag) {
    $key = "$kind|$band"
    if (-not $script:netsKept.ContainsKey($key)) {
        $script:netsKept[$key] = New-Object System.Collections.ArrayList
    }
    [void]$script:netsKept[$key].Add([double]$net)
    if ($flag -ne "ok") { $script:badKept[$key] = $true }
}

function Complete-Block($raw) {
    $b = $script:block
    $keptFlag = if ($b.kept) { 1 } else { 0 }
    $rowLabel = if ($b.kind -eq "blank") { "water" } else { $Label }
    $repeat = $b.index - 1
    foreach ($r in $b.rows) {
        $raw.WriteLine(("{0},{1},{2},{3},{4},{5},{6},{7},{8},{9},{10},{11},{12}" -f `
            $b.ts, $b.kind, $rowLabel, $repeat, $keptFlag, $b.gain, $b.integration,
            $r[0], $WAVELENGTH[$r[0]], $r[1], $r[2], $r[3], $r[4]))
        if ($b.kept) { Add-KeptNet $b.kind $r[0] $r[3] $r[4] }
    }
    if ($b.kept) {
        $script:keptCount[$b.kind]++
        if ($b.kind -eq "sample") {
            $script:curGain = $b.gain
            $script:curInt = $b.integration
        }
    }
    $script:block = $null
}

function Complete-Absorbance($abs) {
    $sampleReading = $script:keptCount["sample"]
    foreach ($item in $script:absLines) {
        $ts = $item[0]
        $band = $item[1][1]
        $value = $item[1][2]
        $bKey = "blank|$band"
        $sKey = "sample|$band"
        $reason = ""
        $bMean = $null; $bSd = $null; $sMean = $null; $sSd = $null
        if ($script:netsKept.ContainsKey($bKey)) {
            $bs = Get-Stat $script:netsKept[$bKey]
            $bMean = $bs[0]; $bSd = $bs[1]
        }
        if ($script:netsKept.ContainsKey($sKey)) {
            $ss = Get-Stat $script:netsKept[$sKey]
            $sMean = $ss[0]; $sSd = $ss[1]
        }
        $sdA = ""
        if ($value -eq "excluded") {
            $reason = "weak or saturated in a kept reading"
            $value = ""
        } elseif ($null -ne $bSd -and $null -ne $sSd -and $bMean -gt 0 -and $sMean -gt 0) {
            $rel = [math]::Sqrt(($sSd / $sMean) * ($sSd / $sMean) + ($bSd / $bMean) * ($bSd / $bMean))
            $sdA = Format-Num ($rel / [math]::Log(10))
        }
        $abs.WriteLine(("{0},{1},{2},{3},{4},{5},{6},{7},{8},{9},{10},{11},{12},{13}" -f `
            $ts, $Label, $script:curGain, $script:curInt, $band, $WAVELENGTH[$band],
            (Format-Num $bMean), (Format-Num $bSd), (Format-Num $sMean), (Format-Num $sSd),
            $value, $sdA, $reason, $sampleReading))
    }
    $script:absLines.Clear()
    $script:inAbs = $false
}

# One received line: $ts is the timestamp, $line the text the device sent.
function Process-Line($ts, $line, $raw, $abs) {
    if ($line -eq "" -or $line.StartsWith("#")) { return }
    $f = $line.Split(",")
    switch ($f[0]) {
        "reading" {
            $script:block = @{ ts = $ts; kind = $f[1]; index = [int]$f[2]
                               kept = ($f[3] -eq "1"); gain = ""; integration = ""
                               rows = New-Object System.Collections.ArrayList }
        }
        "gain" {
            if ($script:block) {
                $script:block.gain = $f[1]
                $script:block.integration = $f[2].Substring(4).TrimEnd("x")
            }
        }
        "absorbance" {
            $script:inAbs = $true
            [void]$script:absLines.Add(@($ts, $f))
        }
        "end" {
            if ($script:inAbs) { Complete-Absorbance $abs }
            elseif ($script:block) { Complete-Block $raw }
        }
        default {
            if ($script:block -and $WAVELENGTH.ContainsKey($f[0]) -and $f.Count -eq 5) {
                [void]$script:block.rows.Add(@($f[0], $f[1], $f[2], $f[3], $f[4]))
            }
        }
    }
}

New-Item -ItemType Directory -Force -Path $OutDir | Out-Null
New-Item -ItemType Directory -Force -Path $CaptureDir | Out-Null
$stamp = Get-Date -Format "yyyyMMdd-HHmmss"
$enc = New-Object System.Text.UTF8Encoding($false)
$txtPath = Join-Path $CaptureDir "device-$Label-$stamp.txt"
$rawPath = Join-Path $OutDir "raw-readings-$stamp.csv"
$absPath = Join-Path $OutDir "absorbance-results-$stamp.csv"

$txt = New-Object System.IO.StreamWriter($txtPath, $false, $enc)
$raw = New-Object System.IO.StreamWriter($rawPath, $false, $enc)
$abs = New-Object System.IO.StreamWriter($absPath, $false, $enc)
foreach ($w in @($txt, $raw, $abs)) { $w.AutoFlush = $true }
$raw.WriteLine($RAW_COLUMNS)
$abs.WriteLine($ABS_COLUMNS)

if ($ReplayFile) {
    # Replay a saved device-*.txt: each line is "timestamp,text".
    foreach ($row in Get-Content -Path $ReplayFile -Encoding UTF8) {
        $parts = $row.Split(",", 2)
        if ($parts.Count -eq 2) { Process-Line $parts[0] $parts[1] $raw $abs }
    }
    $txt.Close(); $raw.Close(); $abs.Close()
    Write-Host "Replayed $ReplayFile into $OutDir."
    return
}

$serial = New-Object System.IO.Ports.SerialPort -ArgumentList $Port, 115200
$serial.ReadTimeout = 500
# The board only sends while the host asserts DTR, as the Arduino IDE does.
$serial.DtrEnable = $true
$serial.RtsEnable = $true
$serial.Open()
$txt.WriteLine("# label=$Label started=$(Get-Date -Format o) port=$Port")
Write-Host "Logging to $OutDir (raw-readings-$stamp.csv, absorbance-results-$stamp.csv). Ctrl+C to stop."

try {
    while ($true) {
        try {
            $line = $serial.ReadLine().Trim()
        } catch [System.TimeoutException] {
            continue
        }
        $ts = Get-Date -Format o
        $txt.WriteLine("$ts,$line")
        Write-Host $line
        Process-Line $ts $line $raw $abs
    }
} finally {
    $txt.Close(); $raw.Close(); $abs.Close()
    $serial.Close()
}
