<#
Get OpenAPI Specification from Backend
Windows PowerShell Script
#>

Write-Host "Getting OpenAPI specification from backend..."
Write-Host "=" * 60

try {
    # Download the OpenAPI spec
    $response = Invoke-RestMethod -Uri "http://localhost:8000/openapi.json" -Method Get
    
    # Save to file
    $response | ConvertTo-Json -Depth 10 | Out-File -FilePath "openapi_spec.json"
    
    Write-Host "✅ OpenAPI spec downloaded successfully"
    
    # Parse and display the routes
    $spec = Get-Content "openapi_spec.json" | ConvertFrom-Json
    
    if ($spec.paths) {
        Write-Host "Available Backend Routes:"
        Write-Host "=" * 60
        
        foreach ($path in $spec.paths.Keys) {
            Write-Host "Path: $path"
            
            $methods = $spec.paths[$path]
            foreach ($method in $methods.Keys) {
                $details = $methods[$method]
                $summary = if ($details.summary) { $details.summary } else { "No description" }
                Write-Host "  $($method.ToUpper()): $summary"
            }
            Write-Host ""
        }
    } else {
        Write-Host "❌ No paths found in OpenAPI spec"
    }
    
    Write-Host "=" * 60
    Write-Host "OpenAPI spec analysis complete"
    Write-Host ""
    Write-Host "Next step: Check the routes and identify the correct one for LLM generation"
    
} catch {
    Write-Host "❌ Error: $_"
    Write-Host ""
    Write-Host "Possible issues:"
    Write-Host "1. Backend is not running (check: docker ps)"
    Write-Host "2. Backend is not responding (check: docker logs archer_backend)"
    Write-Host "3. Network issue (check: Test-NetConnection -ComputerName localhost -Port 8000)"
}

Write-Host ""
Write-Host "Press any key to exit..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")