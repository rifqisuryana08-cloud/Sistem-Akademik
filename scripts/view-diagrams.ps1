# Script to view and manage UML diagrams
# Usage: .\scripts\view-diagrams.ps1

param(
    [string]$Action = "menu",
    [string]$Format = "html"
)

function Show-Menu {
    Clear-Host
    Write-Host "╔════════════════════════════════════════════════════════╗" -ForegroundColor Cyan
    Write-Host "║        Akademik - UML Diagram Viewer & Export          ║" -ForegroundColor Cyan
    Write-Host "╚════════════════════════════════════════════════════════╝" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "Available Diagrams:" -ForegroundColor Yellow
    Write-Host "  [1] Class Diagram (Mermaid)" -ForegroundColor Green
    Write-Host "  [2] KRS Validation Sequence" -ForegroundColor Green
    Write-Host "  [3] Use Case Diagram" -ForegroundColor Green
    Write-Host "  [4] Use Case Sequence" -ForegroundColor Green
    Write-Host ""
    Write-Host "Actions:" -ForegroundColor Yellow
    Write-Host "  [5] View all diagrams in browser" -ForegroundColor Cyan
    Write-Host "  [6] Export diagrams to PNG/SVG" -ForegroundColor Cyan
    Write-Host "  [7] Edit diagrams" -ForegroundColor Cyan
    Write-Host "  [8] Open Mermaid Live Editor" -ForegroundColor Cyan
    Write-Host "  [0] Exit" -ForegroundColor Red
    Write-Host ""
}

function View-Mermaid-Diagram {
    param([string]$File)
    
    $htmlContent = @"
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Akademik - UML Diagram</title>
    <script src="https://cdn.jsdelivr.net/npm/mermaid/dist/mermaid.min.js"></script>
    <style>
        body {
            margin: 0;
            padding: 20px;
            background: #f5f5f5;
            font-family: Arial, sans-serif;
        }
        .container {
            max-width: 1400px;
            margin: 0 auto;
            background: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        }
        h1 {
            color: #333;
            margin-top: 0;
        }
        .diagram {
            margin: 20px 0;
            text-align: center;
        }
        .mermaid {
            background: #fafafa;
            padding: 20px;
            border-radius: 4px;
            border: 1px solid #ddd;
        }
        .info {
            color: #666;
            font-size: 12px;
            margin-top: 10px;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>📊 Akademik - UML Diagram</h1>
        <p>File: <code>$File</code></p>
        <div class="diagram">
            <div class="mermaid" id="mermaid-diagram"></div>
        </div>
        <div class="info">
            <p>💡 Tip: Right-click to save as image. Use zoom controls to navigate.</p>
            <p><a href="https://mermaid.live/" target="_blank">Open in Mermaid Live Editor</a></p>
        </div>
    </div>
    
    <script>
        // Load diagram content
        const diagramText = `$(Get-Content -Path $File -Raw | Out-String)`;
        document.getElementById('mermaid-diagram').textContent = diagramText;
        mermaid.contentLoaded();
    </script>
</body>
</html>
"@

    $tempFile = "$env:TEMP\akademik_diagram_$(Get-Random).html"
    Set-Content -Path $tempFile -Value $htmlContent
    Start-Process $tempFile
}

function Open-Mermaid-Live {
    $File = "diagrams/class_diagram.mmd"
    if (Test-Path $File) {
        $content = Get-Content -Path $File -Raw
        $encoded = [System.Uri]::EscapeDataString($content)
        Start-Process "https://mermaid.live/edit#pako:..."
        Write-Host "Opening Mermaid Live Editor..." -ForegroundColor Cyan
        Write-Host "📝 Copy-paste your diagram content to edit" -ForegroundColor Yellow
    }
}

function Export-Diagrams {
    Write-Host "🔄 Exporting diagrams..." -ForegroundColor Cyan
    
    # Check if mermaid-cli is installed
    $mmdc = Get-Command mmdc -ErrorAction SilentlyContinue
    
    if (-not $mmdc) {
        Write-Host "⚠️  mermaid-cli not installed. Install with:" -ForegroundColor Yellow
        Write-Host "   npm install -g @mermaid-js/mermaid-cli" -ForegroundColor White
        return
    }
    
    $diagrams = @(
        "diagrams/class_diagram.mmd"
    )
    
    foreach ($diagram in $diagrams) {
        if (Test-Path $diagram) {
            $outputFile = $diagram -replace "\.mmd$", ".svg"
            Write-Host "  Exporting: $diagram -> $outputFile" -ForegroundColor Green
            & mmdc -i $diagram -o $outputFile
        }
    }
    
    Write-Host "✅ Export complete!" -ForegroundColor Green
}

function Edit-Diagrams {
    $File = "diagrams/class_diagram.mmd"
    if (Test-Path $File) {
        code $File
        Write-Host "📝 Opening $File in VS Code..." -ForegroundColor Cyan
    }
}

function View-All-Diagrams {
    Write-Host "📂 Opening diagrams folder..." -ForegroundColor Cyan
    explorer.exe "diagrams"
}

# Main loop
do {
    Show-Menu
    $choice = Read-Host "Choose an option"
    
    switch ($choice) {
        "1" {
            Write-Host "Opening Class Diagram..." -ForegroundColor Green
            View-Mermaid-Diagram "diagrams/class_diagram.mmd"
            Read-Host "Press Enter to continue"
        }
        "2" {
            Write-Host "Opening KRS Validation Sequence..." -ForegroundColor Green
            Start-Process "https://www.plantuml.com/plantuml/uml/$(Get-Content diagrams/sequence_validasi_krs.puml -Raw | ConvertTo-PlantUMLEncoded)"
            Read-Host "Press Enter to continue"
        }
        "5" {
            View-All-Diagrams
            Read-Host "Press Enter to continue"
        }
        "6" {
            Export-Diagrams
            Read-Host "Press Enter to continue"
        }
        "7" {
            Edit-Diagrams
            break
        }
        "8" {
            Open-Mermaid-Live
            Read-Host "Press Enter to continue"
        }
        "0" {
            Write-Host "Goodbye! 👋" -ForegroundColor Yellow
            break
        }
        default {
            Write-Host "Invalid option. Please try again." -ForegroundColor Red
            Start-Sleep -Seconds 2
        }
    }
} while ($choice -ne "0" -and $choice -ne "7")
