# SPDX-License-Identifier: AGPL-3.0-only
# Product expectations and smoke inputs for the shared Windows installer harness.
@{
    Command = 'htmlcut'
    Environment = 'HTMLCUT'
    Checksums = 'sha256.sum'
    BlockingArguments = 'get h1 -'
    Smoke = {
        param([string]$Executable, [string]$Workspace)
        $page = Join-Path $Workspace 'page.html'
        [IO.File]::WriteAllText($page, '<h1>Installer smoke</h1>', [Text.UTF8Encoding]::new($false))
        $extracted = & $Executable get h1 $page
        Check 'installed executable extracts a heading' ($LASTEXITCODE -eq 0 -and $extracted -ceq '"Installer smoke"')
    }
}
