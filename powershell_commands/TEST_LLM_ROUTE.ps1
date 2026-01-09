<#
Test LLM Generation Route
Windows PowerShell Script
#>

Write-Host "Testing LLM generation route..."
Write-Host "=" * 60

try {
    # Use Invoke-RestMethod instead of curl for proper JSON handling
    $response = Invoke-RestMethod -Uri "http://localhost:8000/llm/generate" -Method Post -Body (@{
        prompt = "test"
        model = "llama3:latest"
    } | ConvertTo-Json) -ContentType "application/json"
    
    Write-Host "✅ Route works!"
    Write-Host "Response: $($response.response)"
    Write-Host "Status: $($response.status)"
    Write-Host "Tokens: $($response.tokens)"
    
} catch {
    Write-Host "❌ Error: $_"
    Write-Host ""
    Write-Host "Possible issues:"
    Write-Host "1. Backend not running (check: docker ps)"
    Write-Host "2. Route not added correctly"
    Write-Host "3. Ollama not available"
    Write-Host "4. Check backend logs: docker logs archer_backend"
}

Write-Host ""
Write-Host "Press any key to exit..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")