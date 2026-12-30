[CmdletBinding()]
param(
    [ValidateSet("colemakp", "colemakp-caps-bksp")]
    [string]$Variant = "colemakp",
    [switch]$All,
    [switch]$SkipUserList
)

$ErrorActionPreference = "Stop"

$DllsByVariant = [ordered]@{
    "colemakp"           = "colemakp.dll"
    "colemakp-caps-bksp" = "colemakp_caps_bksp.dll"
}

$targets = if ($All) { @($DllsByVariant.Values) } else { @($DllsByVariant[$Variant]) }

$principal = New-Object Security.Principal.WindowsPrincipal([Security.Principal.WindowsIdentity]::GetCurrent())
$isAdmin = $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)

if (-not $isAdmin) {
    $pwshExe = (Get-Process -Id $PID).Path
    $argList = @(
        "-NoLogo", "-NoProfile", "-ExecutionPolicy", "Bypass",
        "-File", "`"$PSCommandPath`"",
        "-Variant", $Variant
    )
    if ($All) { $argList += "-All" }
    if ($SkipUserList) { $argList += "-SkipUserList" }
    $proc = Start-Process -FilePath $pwshExe -Verb RunAs -Wait -PassThru -ArgumentList $argList
    if ($proc.ExitCode -ne 0) {
        throw "Elevated uninstall failed with exit code $($proc.ExitCode)"
    }
    return
}

$layoutsKey = "HKLM:\SYSTEM\CurrentControlSet\Control\Keyboard Layouts"
$removedKlids = @()

foreach ($dllName in $targets) {
    Get-ChildItem -LiteralPath $layoutsKey | ForEach-Object {
        $props = Get-ItemProperty -LiteralPath $_.PSPath -ErrorAction SilentlyContinue
        if ($props.'Layout File' -eq $dllName) {
            $removedKlids += $_.PSChildName
            Remove-Item -LiteralPath $_.PSPath -Force
            Write-Host "Removed registry layout $($_.PSChildName) ($dllName)"
        }
    }
    foreach ($sysDir in @("System32", "SysWOW64")) {
        $targetDll = Join-Path $env:SystemRoot "$sysDir\$dllName"
        if (Test-Path -LiteralPath $targetDll) {
            Remove-Item -LiteralPath $targetDll -Force -ErrorAction SilentlyContinue
            Write-Host "Removed $targetDll"
        }
    }
}

if (-not $SkipUserList -and $removedKlids.Count -gt 0) {
    $langs = Get-WinUserLanguageList
    $en = $langs | Where-Object { $_.LanguageTag -eq "en-US" } | Select-Object -First 1
    if ($en) {
        $changed = $false
        foreach ($klid in $removedKlids) {
            $tip = "0409:$klid"
            if ($en.InputMethodTips -contains $tip) {
                [void]$en.InputMethodTips.Remove($tip)
                $changed = $true
                Write-Host "Removed $tip from en-US input methods"
            }
        }
        if ($changed) {
            Set-WinUserLanguageList -LanguageList $langs -Force
        }
    }
}
