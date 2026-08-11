# Connect to Power BI Desktop local Analysis Services
[System.Reflection.Assembly]::LoadWithPartialName('Microsoft.AnalysisServices.Tabular') | Out-Null

$server = New-Object Microsoft.AnalysisServices.Tabular.Server
$server.Connect('localhost:52043')

Write-Host "=== Connected to Power BI Desktop ==="
Write-Host ""

foreach ($db in $server.Databases) {
    Write-Host "Database: $($db.Name)"
    Write-Host "Database ID: $($db.ID)"
    Write-Host ""
    
    $model = $db.Model
    Write-Host "=== Tables ==="
    foreach ($t in $model.Tables) {
        $colCount = $t.Columns.Count
        $measCount = $t.Measures.Count
        Write-Host "  Table: $($t.Name) | Columns: $colCount | Measures: $measCount"
        
        Write-Host "    Columns:"
        foreach ($c in $t.Columns) {
            Write-Host "      - $($c.Name) [$($c.DataType)]"
        }
        
        if ($measCount -gt 0) {
            Write-Host "    Measures:"
            foreach ($m in $t.Measures) {
                Write-Host "      - $($m.Name) = $($m.Expression)"
            }
        }
        Write-Host ""
    }
    
    Write-Host "=== Relationships ==="
    foreach ($r in $model.Relationships) {
        Write-Host "  $($r.FromTable.Name)[$($r.FromColumn.Name)] -> $($r.ToTable.Name)[$($r.ToColumn.Name)]"
    }
}

$server.Disconnect()
