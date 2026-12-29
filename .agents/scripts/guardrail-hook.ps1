# Antigravity PreToolUse guardrail hook: blocks protected build/firmware edits,
# in-place ADR mutations, and destructive shell / git push commands.
# Supports real agy schema (toolCall.name / toolCall.args / cwd) and mock (toolName / toolInput).
$ErrorActionPreference = 'Stop'

function Emit-Decision([string]$Decision, [string]$Reason) {
    $payload = @{ decision = $Decision }
    if ($Reason) { $payload.reason = $Reason }
    [Console]::Out.WriteLine(($payload | ConvertTo-Json -Compress))
    exit 0
}

try {
    $raw = [Console]::In.ReadToEnd()
    if ([string]::IsNullOrWhiteSpace($raw)) { Emit-Decision 'allow' '' }

    $evt = $raw | ConvertFrom-Json
    if ($evt.toolCall -and $evt.toolCall.name) {
        $tool = [string]$evt.toolCall.name
        $argsObj = $evt.toolCall.args
    } else {
        $tool = [string]$evt.toolName
        $argsObj = $evt.toolInput
    }
    $argsJson = if ($null -ne $argsObj) { $argsObj | ConvertTo-Json -Depth 6 -Compress } else { '' }

    # Hard-block destructive shell operations and remote git pushes
    if ($tool -eq 'run_command') {
        $cmdText = if ($argsObj -and $argsObj.CommandLine) { [string]$argsObj.CommandLine }
                   elseif ($argsObj -and $argsObj.command) { [string]$argsObj.command }
                   else { $argsJson }
        $blockedCmd = '(?i)\b(git\s+(?:-C\s+(?:"[^"]+"|''[^'']+''|\S+)\s+)?push|Remove-Item|rm\s+-rf|del\s+/[fsq]|Format-Volume)\b'
        if ($cmdText -match $blockedCmd) {
            Emit-Decision 'deny' 'Blocked by rd-workflow-guardrails: destructive command or git push is human-owned.'
        }
        Emit-Decision 'allow' ''
    }

    # Check target path field only (avoids false positives on doc content mentioning .c or CMakeLists.txt)
    $targetPath = ''
    if ($argsObj) {
        foreach ($propName in @('Path', 'path', 'TargetFile', 'targetFile', 'filePath')) {
            if ($argsObj.PSObject.Properties.Name -contains $propName -and $argsObj.$propName) {
                $targetPath = [string]$argsObj.$propName
                break
            }
        }
    }
    if (-not $targetPath) { $targetPath = $argsJson }

    # Hard-block writes to protected STM32/build/provenance files
    $protectedPattern = '(?i)(\.(c|h|cpp|hpp|ioc|ld|s|cmake)|(^|[\\/])(Makefile|CMakeLists\.txt|CMakePresets\.json|dvc\.lock))$'
    if ($targetPath -match $protectedPattern) {
        Emit-Decision 'deny' 'Blocked by rd-workflow-guardrails: protected build/firmware file (output manual EDIT proposal only).'
    }

    # Block in-place edits to existing ADRs (new ADR creation passes through to settings.json)
    if ($targetPath -match '(?i)docs[\\/]+adr[\\/]+([^"\\/]+\.md)$') {
        $baseDir = if ($evt.cwd) { [string]$evt.cwd } else { Split-Path -Parent (Split-Path -Parent $PSScriptRoot) }
        $adrPath = Join-Path $baseDir ("docs\adr\" + $Matches[1])
        if (Test-Path -LiteralPath $adrPath) {
            Emit-Decision 'deny' 'Blocked by rd-workflow-guardrails: docs/adr/ is immutable (supersede with a new ADR).'
        }
    }

    # Pass through to settings.json (Deny > Ask > Allow)
    Emit-Decision 'allow' ''
} catch {
    # Fail closed on unexpected parse errors
    Emit-Decision 'deny' ("Guardrail hook error: " + $_.Exception.Message)
}
