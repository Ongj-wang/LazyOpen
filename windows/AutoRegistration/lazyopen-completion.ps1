$projectRoot = (Resolve-Path (Join-Path $PSScriptRoot "..\.." )).Path

$completionScript = {
    param($wordToComplete, $commandAst, $cursorPosition)

    $commandText = $commandAst.Extent.Text
    if ($commandText -notmatch "(?i)(^|\s)-(open|o|folder|f|del|terminal|teminal|t)(\s|$)") {
        return
    }

    $listFile = Join-Path $projectRoot "lazylist.txt"

    if ($wordToComplete.Contains(".")) {
        $mainScript = Join-Path $projectRoot "main.py"
        $candidates = & python $mainScript -complete $wordToComplete 2>$null
        foreach ($candidate in @($candidates)) {
            if ($candidate) {
                [System.Management.Automation.CompletionResult]::new(
                    $candidate, $candidate, "ParameterValue", $candidate
                )
            }
        }
        return
    }

    if (Test-Path $listFile) {
        $matchingNames = @()
        $exactMatches = @()
        Get-Content $listFile -Encoding UTF8 -ErrorAction SilentlyContinue |
            ForEach-Object {
                $projectName = ($_ -split "\|", 2)[0]
                if ($projectName -and $projectName.StartsWith($wordToComplete, [System.StringComparison]::OrdinalIgnoreCase)) {
                    if ($projectName.Equals($wordToComplete, [System.StringComparison]::OrdinalIgnoreCase)) {
                        $exactMatches += $projectName
                    }
                    else {
                        $matchingNames += $projectName
                    }
                }
            }

        foreach ($projectName in @($matchingNames) + @($exactMatches)) {
            [System.Management.Automation.CompletionResult]::new(
                $projectName, $projectName, "ParameterValue", $projectName
            )
        }
    }
}.GetNewClosure()

Register-ArgumentCompleter -Native -CommandName lazyopen -ScriptBlock $completionScript
Register-ArgumentCompleter -Native -CommandName lazyopen.exe -ScriptBlock $completionScript