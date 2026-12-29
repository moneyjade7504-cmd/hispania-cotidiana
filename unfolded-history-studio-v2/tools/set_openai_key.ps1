# Save your OpenAI API key for this Windows user (environment variable OPENAI_API_KEY).
# The key is typed by you into a hidden prompt; it is not printed or written to any file.
$secure = Read-Host -AsSecureString 'Paste your OpenAI API key (sk-...) and press Enter'
$ptr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secure)
try { $plain = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($ptr) } finally { [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($ptr) }
$plain = $plain.Trim()
if (-not $plain.StartsWith('sk-')) { Write-Host 'That does not look like an OpenAI key (it should start with sk-). Nothing was saved.' -ForegroundColor Yellow; return }
[Environment]::SetEnvironmentVariable('OPENAI_API_KEY', $plain, 'User')
$plain = $null
Write-Host 'Saved. Now restart the Claude app so the session can use it, then tell Claude: chay' -ForegroundColor Green
