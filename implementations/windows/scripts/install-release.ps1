[CmdletBinding()]
param(
    [ValidateSet("colemakp", "colemakp-caps-bksp")]
    [string]$Variant = "colemakp",
    [string]$Tag = "latest",
    [string]$Repo = "vimkim/colemakp",
    [switch]$SkipUserList
)

$ErrorActionPreference = "Stop"

$stageDir = Join-Path $env:TEMP ("colemakp-win-install-" + [Guid]::NewGuid().ToString("N"))
New-Item -ItemType Directory -Force -Path $stageDir | Out-Null

try {
    $releaseApi = if ($Tag -eq "latest") {
        "https://api.github.com/repos/$Repo/releases/latest"
    } else {
        "https://api.github.com/repos/$Repo/releases/tags/$Tag"
    }
    Write-Host "Fetching release metadata from $releaseApi..."
    $release = Invoke-RestMethod -Uri $releaseApi -Headers @{ "User-Agent" = "colemakp-installer" }

    $zipAsset = $release.assets | Where-Object { $_.name -like "colemakp-windows-*.zip" } | Select-Object -First 1
    $shaAsset = $release.assets | Where-Object { $_.name -eq "SHA256SUMS.txt" } | Select-Object -First 1
    if (-not $zipAsset) {
        throw "Could not find colemakp-windows-*.zip asset in release $($release.tag_name)"
    }

    $zipPath = Join-Path $stageDir $zipAsset.name
    Invoke-WebRequest -Uri $zipAsset.browser_download_url -OutFile $zipPath

    if ($shaAsset) {
        $shaPath = Join-Path $stageDir "SHA256SUMS.txt"
        Invoke-WebRequest -Uri $shaAsset.browser_download_url -OutFile $shaPath
        $expectedLine = Get-Content -LiteralPath $shaPath | Where-Object { $_ -match "\s$([regex]::Escape($zipAsset.name))$" } | Select-Object -First 1
        if ($expectedLine) {
            $expectedHash = ($expectedLine -split '\s+')[0].ToLowerInvariant()
            $actualHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $zipPath).Hash.ToLowerInvariant()
            if ($actualHash -ne $expectedHash) {
                throw "SHA256 mismatch for $($zipAsset.name): expected $expectedHash, got $actualHash"
            }
            Write-Host "SHA256 verified: $actualHash"
        }
    }

    $extractDir = Join-Path $stageDir "pkg"
    Expand-Archive -LiteralPath $zipPath -DestinationPath $extractDir -Force
    $installer = Join-Path $extractDir "scripts\install.ps1"
    $distDir = Join-Path $extractDir "dist"

    & $installer -Variant $Variant -DistDir $distDir -SkipUserList:$SkipUserList
} finally {
    if (Test-Path -LiteralPath $stageDir) {
        Remove-Item -LiteralPath $stageDir -Recurse -Force -ErrorAction SilentlyContinue
    }
}
