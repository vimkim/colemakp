[CmdletBinding()]
param(
    [ValidateSet("colemakp", "colemakp-caps-bksp")]
    [string]$Variant = "colemakp",
    [string]$DistDir,
    [switch]$SkipUserList
)

$ErrorActionPreference = "Stop"

$VariantMeta = @{
    "colemakp" = @{
        Dll         = "colemakp.dll"
        LayoutText  = "Colemakp"
        KlidPrefix  = "a001"
    }
    "colemakp-caps-bksp" = @{
        Dll         = "colemakp_caps_bksp.dll"
        LayoutText  = "Colemakp (Caps->Bksp)"
        KlidPrefix  = "a002"
    }
}

$meta = $VariantMeta[$Variant]
$winRoot = Split-Path -Parent $PSScriptRoot
if (-not $DistDir) {
    $DistDir = Join-Path $winRoot "dist"
}

$x64Dll = Join-Path $DistDir "x64\$($meta.Dll)"
$wow64Dll = Join-Path $DistDir "wow64\$($meta.Dll)"
if (-not (Test-Path -LiteralPath $x64Dll)) {
    throw "Missing x64 DLL at '$x64Dll'. Run build.ps1 first or use install-release.ps1."
}

function Copy-DllReplaceLocked {
    param(
        [Parameter(Mandatory = $true)][string]$Source,
        [Parameter(Mandatory = $true)][string]$Destination
    )
    $destDir = Split-Path -Parent $Destination
    $dllName = Split-Path -Leaf $Destination
    Get-ChildItem -LiteralPath $destDir -Filter "$dllName.old.*" -ErrorAction SilentlyContinue | ForEach-Object {
        Remove-Item -LiteralPath $_.FullName -Force -ErrorAction SilentlyContinue
    }
    try {
        Copy-Item -LiteralPath $Source -Destination $Destination -Force -ErrorAction Stop
    } catch {
        if (Test-Path -LiteralPath $Destination) {
            $backup = "$Destination.old.$([DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds())"
            Move-Item -LiteralPath $Destination -Destination $backup -Force
            Copy-Item -LiteralPath $Source -Destination $Destination -Force -ErrorAction Stop
        } else {
            throw
        }
    }
}

$layoutsKey = "HKLM:\SYSTEM\CurrentControlSet\Control\Keyboard Layouts"

function Find-ExistingKlid {
    param([string]$DllName)
    $found = $null
    Get-ChildItem -LiteralPath $layoutsKey | ForEach-Object {
        $props = Get-ItemProperty -LiteralPath $_.PSPath -ErrorAction SilentlyContinue
        if ($props.'Layout File' -eq $DllName) {
            $found = $_.PSChildName
        }
    }
    return $found
}

$principal = New-Object Security.Principal.WindowsPrincipal([Security.Principal.WindowsIdentity]::GetCurrent())
$isAdmin = $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)

if (-not $isAdmin) {
    $pwshExe = (Get-Process -Id $PID).Path
    $argList = @(
        "-NoLogo", "-NoProfile", "-ExecutionPolicy", "Bypass",
        "-File", "`"$PSCommandPath`"",
        "-Variant", $Variant,
        "-DistDir", "`"$DistDir`"",
        "-SkipUserList"
    )
    $proc = Start-Process -FilePath $pwshExe -Verb RunAs -Wait -PassThru -ArgumentList $argList
    if ($proc.ExitCode -ne 0) {
        throw "Elevated install failed with exit code $($proc.ExitCode)"
    }
    $existingKlid = Find-ExistingKlid -DllName $meta.Dll
    if (-not $existingKlid) {
        throw "Elevated install succeeded, but no HKLM keyboard layout was found for '$($meta.Dll)'."
    }
} else {
    $sys32Target = Join-Path $env:SystemRoot "System32\$($meta.Dll)"
    Copy-DllReplaceLocked -Source $x64Dll -Destination $sys32Target

    if (Test-Path -LiteralPath $wow64Dll) {
        $sysWow64Target = Join-Path $env:SystemRoot "SysWOW64\$($meta.Dll)"
        if (Test-Path -LiteralPath (Split-Path -Parent $sysWow64Target)) {
            Copy-DllReplaceLocked -Source $wow64Dll -Destination $sysWow64Target
        }
    }

    $existingKlid = $null
    $usedIds = New-Object 'System.Collections.Generic.HashSet[int]'

    Get-ChildItem -LiteralPath $layoutsKey | ForEach-Object {
        $props = Get-ItemProperty -LiteralPath $_.PSPath -ErrorAction SilentlyContinue
        if ($props.'Layout File' -eq $meta.Dll) {
            $existingKlid = $_.PSChildName
        }
        if ($props.'Layout Id') {
            try {
                $idVal = [Convert]::ToInt32([string]$props.'Layout Id', 16)
                [void]$usedIds.Add($idVal)
            } catch {}
        }
    }

    if (-not $existingKlid) {
        $layoutIdInt = $null
        for ($candidate = 0x00C0; $candidate -le 0x00FF; $candidate++) {
            if (-not $usedIds.Contains($candidate)) {
                $layoutIdInt = $candidate
                break
            }
        }
        if ($null -eq $layoutIdInt) {
            throw "No free Windows Layout Id (00c0..00ff) available."
        }

        $klid = $null
        for ($prefix = 0xA001; $prefix -le 0xA0FF; $prefix++) {
            $candKlid = "{0:x4}0409" -f $prefix
            if (-not (Test-Path -LiteralPath (Join-Path $layoutsKey $candKlid))) {
                $klid = $candKlid
                break
            }
        }
        if (-not $klid) {
            throw "No free en-US KLID (a0010409..a0ff0409) available."
        }

        $newKey = Join-Path $layoutsKey $klid
        New-Item -Path $newKey -Force | Out-Null
        Set-ItemProperty -LiteralPath $newKey -Name "Layout File" -Value $meta.Dll -Type String
        Set-ItemProperty -LiteralPath $newKey -Name "Layout Text" -Value $meta.LayoutText -Type String
        Set-ItemProperty -LiteralPath $newKey -Name "Layout Id" -Value ("{0:x4}" -f $layoutIdInt) -Type String
        $existingKlid = $klid
        Write-Host "Registered keyboard layout $existingKlid ($($meta.LayoutText))"
    } else {
        $existingKey = Join-Path $layoutsKey $existingKlid
        Set-ItemProperty -LiteralPath $existingKey -Name "Layout Text" -Value $meta.LayoutText -Type String
        foreach ($staleProp in @(
            "Layout Display Name",
            "Custom Language Display Name",
            "Layout Product Code",
            "Custom Language Name"
        )) {
            Remove-ItemProperty -LiteralPath $existingKey -Name $staleProp -ErrorAction SilentlyContinue
        }
        Write-Host "Updated DLL and metadata for existing keyboard layout $existingKlid ($($meta.LayoutText))"
    }
}

if (-not $SkipUserList) {
    $tip = "0409:$existingKlid"
    $langs = Get-WinUserLanguageList
    $en = $langs | Where-Object { $_.LanguageTag -eq "en-US" } | Select-Object -First 1
    if (-not $en) {
        $newEn = New-WinUserLanguageList -Language "en-US"
        $en = $newEn[0]
        $en.InputMethodTips.Clear()
        $langs.Add($en)
    }
    if ($en.InputMethodTips -notcontains $tip) {
        $en.InputMethodTips.Add($tip)
        Set-WinUserLanguageList -LanguageList $langs -Force
        Write-Host "Added $tip to en-US input methods"
    }
}
