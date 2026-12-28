# Locate Python once, then pass the original arguments to the launcher.
$ErrorActionPreference = 'Stop'
$entryName = $args[0]
$launcherArgs = @($args | Select-Object -Skip 1)
$scriptDirectory = Split-Path -Parent $PSScriptRoot

function Get-CondaConfigHome {
    if ($env:OS -eq 'Windows_NT' -or -not $env:SUDO_UID -or $env:SUDO_UID -eq '0' -or (id -u) -ne '0') {
        return $HOME
    }
    if ($IsMacOS) {
        $record = dscacheutil -q user -a uid $env:SUDO_UID | Where-Object { $_ -like 'dir: *' }
        if ($record) { return $record.Substring(5) }
    } else {
        $record = getent passwd $env:SUDO_UID
        if ($record) { return $record.Split(':')[5] }
    }
    throw "Cannot resolve the home directory for sudo UID $env:SUDO_UID."
}

function Test-LauncherSettingsCopyNeeded {
    param([string]$ConfigParent)
    if ($launcherArgs.Count -eq 1 -and $launcherArgs[0] -in '-h', '--help') { return $false }
    if (Test-Path -LiteralPath (Join-Path $ConfigParent 'PyOmniToolbox')) { return $false }
    return Test-Path -LiteralPath (Join-Path $ConfigParent 'PersonalScripts') -PathType Container
}

function Get-SystemPython {
    $conda = if ($env:CONDA_EXE -and (Test-Path -LiteralPath $env:CONDA_EXE -PathType Leaf)) {
        $env:CONDA_EXE
    } else {
        Get-Command conda -ErrorAction SilentlyContinue
    }
    if ($conda) {
        $parent = Join-Path (Get-CondaConfigHome) '.config'
        if (Test-LauncherSettingsCopyNeeded $parent) {
            # Select the environment only after the complete settings tree is available.
            & $conda run --no-capture-output -n base python -I -c $copySettings $scriptDirectory | Out-Host
            if ($LASTEXITCODE -ne 0) { throw 'Cannot initialize launcher settings.' }
        }
        $configFile = Join-Path $parent 'PyOmniToolbox/conda-env.txt'
        $name = 'base'
        if (Test-Path -LiteralPath $configFile) {
            $value = [IO.File]::ReadAllText($configFile).Trim()
            if ($value) { $name = $value }
        }
        if ($name -match '[\\/\r\n]' -or $name.StartsWith('-')) {
            throw "Expected one Conda environment name in $configFile."
        }
        $prefix = $null
        if ($name -ceq 'base') {
            $condaPath = if ($conda -is [string]) { $conda } else { $conda.Path }
            if ($condaPath) {
                $root = Split-Path -Parent (Split-Path -Parent $condaPath)
                if ($root -and (Test-Path -LiteralPath (Join-Path $root 'conda-meta') -PathType Container)) {
                    $prefix = $root
                }
            }
            if (-not $prefix) {
                $prefix = & $conda info --base
                if ($LASTEXITCODE -ne 0) { throw 'Cannot locate the Conda base environment.' }
            }
        } else {
            # Conda resolves custom envs_dirs. Only this fixed probe goes through conda run.
            $prefix = & $conda run --no-capture-output -n $name python -c "import os; print(os.environ['CONDA_PREFIX'])"
            if ($LASTEXITCODE -ne 0) { throw "Cannot locate Conda environment '$name' ($configFile)." }
        }
        if (-not $prefix) { throw "Cannot locate Conda environment '$name' ($configFile)." }
        $relative = if ($env:OS -eq 'Windows_NT') { 'python.exe' } else { 'bin/python' }
        $candidate = Join-Path $prefix.Trim() $relative
        if (Test-Path -LiteralPath $candidate -PathType Leaf) { return $candidate }
        throw "No Python in Conda environment '$name' at $candidate."
    }

    foreach ($command in 'python', 'python3') {
        $python = Get-Command $command -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
        if ($python) { return $python.Source }
    }
    throw 'Cannot find bundled Python, Conda, or Python on PATH.'
}

$copySettings = 'import sys; sys.path.insert(0, sys.argv[1]); from launcher.catalog import migrate_launcher_settings; migrate_launcher_settings()'
$bundled = foreach ($relative in 'deps/python/python.exe', 'deps/python/bin/python', 'deps/python/bin/python3') {
    $candidate = Join-Path $scriptDirectory $relative
    if (Test-Path -LiteralPath $candidate -PathType Leaf) { $candidate; break }
}
$previousPythonPath = $env:PYTHONPATH
$previousHome = $env:PYTHONHOME
$previousUserSite = $env:PYTHONNOUSERSITE
$previousPath = $env:PATH
try {
    $pythonCmd = if ($bundled) {
        $env:PYTHONHOME = $null
        $env:PYTHONNOUSERSITE = '1'
        $bin = Split-Path -Parent $bundled
        $env:PATH = "$bin$([IO.Path]::PathSeparator)$previousPath"
        if ($env:OS -eq 'Windows_NT') {
            $env:PATH = "$(Join-Path $bin 'Scripts');$env:PATH"
        }
        $bundled
    } else {
        Get-SystemPython
    }
    $env:PYTHONPATH = $scriptDirectory
    if ($entryName -eq 'pyomni-gui.py' -and $env:OS -eq 'Windows_NT' -and !$launcherArgs.Count) {
        $windowed = Join-Path (Split-Path -Parent $pythonCmd) 'pythonw.exe'
        if (Test-Path -LiteralPath $windowed) {
            # Report the first copy in this console before launching without one.
            if (Test-LauncherSettingsCopyNeeded (Join-Path $HOME '.config')) {
                & $pythonCmd -I -c $copySettings $scriptDirectory
                if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
            }
            Start-Process -FilePath $windowed -ArgumentList ('"' + (Join-Path $scriptDirectory $entryName) + '"') -WorkingDirectory $scriptDirectory
            exit 0
        }
    }
    & $pythonCmd (Join-Path $scriptDirectory $entryName) @launcherArgs
    exit $LASTEXITCODE
} finally {
    $env:PYTHONPATH = $previousPythonPath
    if ($bundled) {
        $env:PYTHONHOME = $previousHome
        $env:PYTHONNOUSERSITE = $previousUserSite
        $env:PATH = $previousPath
    }
}
