<#
Simple OpenAPI Reader for Backend
Windows PowerShell Script
#>

Write-Host "Reading OpenAPI specification..."
Write-Host "=" * 60

try {
    # Read the file as text
    $content = Get-Content -Path "openapi_spec.json" -Raw
    
    # Try to parse as JSON
    try {
        $spec = $content | ConvertFrom-Json
        
        Write-Host "✅ OpenAPI spec parsed successfully"
        Write-Host ""
        
        # Display basic info
        Write-Host "Backend API Information:"
        Write-Host "=" * 60
        Write-Host "Title: $($spec.info.title)"
        Write-Host "Version: $($spec.info.version)"
        Write-Host ""
        
        # Display available paths
        if ($spec.paths) {
            Write-Host "Available Routes:"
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
        
    } catch {
        Write-Host "❌ Could not parse as JSON: $_"
        Write-Host ""
        Write-Host "File content (first 500 chars):"
        Write-Host "=" * 60
        Write-Host $content.Substring(0, [Math]::Min(500, $content.Length))
        Write-Host "=" * 60
    }
    
} catch {
    Write-Host "❌ Error reading file: $_"
}

Write-Host ""
Write-Host "Press any key to exit..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")