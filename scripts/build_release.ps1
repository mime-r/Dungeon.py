# Build the Windows exe and package an itch.io-ready zip in dist/.
#
#   pip install pyinstaller rich tinydb
#   powershell -ExecutionPolicy Bypass -File scripts\build_release.ps1
#
# Output: dist\Dungeon-v<version>-windows.zip containing Dungeon.exe, README.txt,
# LICENSE.txt, .env.example and .itch.toml. Upload that zip to itch.io (or push it
# with butler: butler push dist\<zip> <user>/<game>:windows --userversion <version>).

param([string]$Python = "python")

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

$version = (Select-String -Path "Dungeon\__version__.py" -Pattern '__version__\s*=\s*"([^"]+)"').Matches[0].Groups[1].Value
Write-Host "Building Dungeon.py v$version"

& $Python -m PyInstaller --noconfirm --clean Dungeon.spec
if ($LASTEXITCODE -ne 0) { throw "PyInstaller failed" }

$stage = Join-Path $root "dist\Dungeon-v$version-windows"
if (Test-Path $stage) { Remove-Item -Recurse -Force $stage }
New-Item -ItemType Directory -Force $stage | Out-Null

Copy-Item "dist\Dungeon.exe"            $stage
Copy-Item "packaging\itch\README.txt"   $stage
Copy-Item "packaging\itch\.itch.toml"   $stage
Copy-Item ".env.example"                $stage
Copy-Item "LICENSE"                     (Join-Path $stage "LICENSE.txt")

$zip = "$stage.zip"
if (Test-Path $zip) { Remove-Item -Force $zip }
Compress-Archive -Path (Join-Path $stage "*") -DestinationPath $zip
Write-Host "Packaged $zip"
