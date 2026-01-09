<#
Direct Test of LLM Route
Windows PowerShell Script
#>

Write-Host "Testing LLM route directly..."
Write-Host "=" * 60

try {
    # Test our specific LLM route
    $response = Invoke-RestMethod -Uri "http://localhost:8000/llm/generate" -Method Post -Body (@{
        prompt = "Hello from ARCHER"
        model = "llama3:latest"
    } | ConvertTo-Json) -ContentType "application/json"
    
    Write-Host "✅ LLM Route Works!"
    Write-Host "Response: $($response.response)"
    Write-Host "Status: $($response.status)"
    Write-Host "Tokens: $($response.tokens)"
    
} catch {
    Write-Host "❌ LLM Route Error: $_"
    Write-Host ""
    Write-Host "This means:"
    Write-Host "1. Route was added but has issues"
    Write-Host "2. Backend needs debugging"
    Write-Host "3. Check: docker logs archer_backend"
}

Write-Host ""
Write-Host "Press any key to exit..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")