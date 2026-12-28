$ErrorActionPreference = 'Stop'
$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$srcFile = Join-Path $repoRoot 'dist\part2-max\MAX-FULL-E72.jar'
$jarName = 'MAX-FULL-E72.jar'
$baseName = 'MAX-FULL-E72'

$shell = New-Object -ComObject Shell.Application
$phone = $shell.NameSpace(17).Items() | Where-Object { $_.Name -like '*E72*' } | Select-Object -First 1
if (-not $phone) {
    Write-Output 'E72_STATUS: NOT_CONNECTED'
    exit 0
}

$expectedHash = (Get-FileHash -Algorithm SHA256 $srcFile).Hash.ToLower()

function Copy-AndVerifyWpdFolder($destFolder, $label) {
    $tmpTrash = Join-Path $env:TEMP ('e72_trash_' + [guid]::NewGuid().ToString('N'))
    $tmpVerify = Join-Path $env:TEMP ('e72_verify_' + [guid]::NewGuid().ToString('N'))
    New-Item -ItemType Directory -Path $tmpTrash | Out-Null
    New-Item -ItemType Directory -Path $tmpVerify | Out-Null
    try {
        $existing = $destFolder.Items() | Where-Object { $_.Name -eq $jarName -or $_.Name -eq $baseName } | Select-Object -First 1
        if ($existing) {
            $jarTrash = Join-Path $tmpTrash $baseName
            New-Item -ItemType Directory -Path $jarTrash | Out-Null
            $shell.NameSpace($jarTrash).MoveHere($existing, 20)
            for ($i = 0; $i -lt 20; $i++) {
                Start-Sleep -Milliseconds 500
                $stillThere = $destFolder.Items() | Where-Object { $_.Name -eq $jarName -or $_.Name -eq $baseName } | Select-Object -First 1
                if (-not $stillThere) { break }
            }
        }
        $destFolder.CopyHere($srcFile, 20)
        $copied = $null
        for ($i = 0; $i -lt 30; $i++) {
            Start-Sleep -Milliseconds 500
            $copied = $destFolder.Items() | Where-Object { $_.Name -eq $jarName -or $_.Name -eq $baseName } | Select-Object -First 1
            if ($copied) { break }
        }
        if (-not $copied) { throw "Copy failed for $jarName -> $label" }
        Start-Sleep -Seconds 1
        $shell.NameSpace($tmpVerify).CopyHere($copied, 20)
        for ($i = 0; $i -lt 20; $i++) {
            Start-Sleep -Milliseconds 500
            if (Test-Path (Join-Path $tmpVerify $jarName)) { break }
        }
        $roundTripHash = (Get-FileHash -Algorithm SHA256 (Join-Path $tmpVerify $jarName)).Hash.ToLower()
        if ($roundTripHash -ne $expectedHash) {
            throw "SHA256 mismatch on $label : expected $expectedHash got $roundTripHash"
        }
        Write-Output ("COPIED_OK [$label]: $jarName size=$((Get-Item (Join-Path $tmpVerify $jarName)).Length) sha256=$roundTripHash")
    } finally {
        Remove-Item -Recurse -Force $tmpTrash -ErrorAction SilentlyContinue
        Remove-Item -Recurse -Force $tmpVerify -ErrorAction SilentlyContinue
    }
}

$memCard = $phone.GetFolder.Items() | Where-Object { $_.Name -like '*Memory card*' -or $_.Name -like '*MEMORY CARD*' -or $_.Name -like '*Thẻ nhớ*' } | Select-Object -First 1
if (-not $memCard) { $memCard = $phone.GetFolder.Items() | Select-Object -First 1 }
$gameRoot = $memCard.GetFolder.Items() | Where-Object { $_.Name -like '*Game*' } | Select-Object -First 1
if ($gameRoot) {
    $targetItem = $gameRoot.GetFolder.Items() | Where-Object { $_.Name -eq 'Gundam J2ME' } | Select-Object -First 1
    if (-not $targetItem) {
        $gameRoot.GetFolder.NewFolder('Gundam J2ME')
        Start-Sleep -Milliseconds 500
        $targetItem = $gameRoot.GetFolder.Items() | Where-Object { $_.Name -eq 'Gundam J2ME' } | Select-Object -First 1
    }
    Copy-AndVerifyWpdFolder $targetItem.GetFolder 'Memory card\Game - Trò chơi\Gundam J2ME'
} else {
    Copy-AndVerifyWpdFolder $memCard.GetFolder 'Memory card'
}

$phoneMem = $phone.GetFolder.Items() | Where-Object { $_.Name -like '*Phone memory*' -or $_.Name -like '*Bộ nhớ máy*' } | Select-Object -First 1
if ($phoneMem) {
    $installsDir = $phoneMem.GetFolder.Items() | Where-Object { $_.Name -eq 'Installs' } | Select-Object -First 1
    if ($installsDir) { Copy-AndVerifyWpdFolder $installsDir.GetFolder 'Phone memory\Installs' }
}

Write-Output 'E72_STATUS: PART2_MAX_FULL_VERIFIED'
