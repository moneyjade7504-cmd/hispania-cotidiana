# Luu GEMINI_API_KEY vao bien moi truong nguoi dung. Key khong hien tren man hinh.
$sec = Read-Host -AsSecureString "Dan GEMINI API key vao day (se khong hien), roi nhan Enter"
$ptr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($sec)
try {
    $key = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($ptr).Trim()
} finally {
    [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($ptr)
}
if ([string]::IsNullOrWhiteSpace($key)) {
    Write-Host "Chua nhap key. Chay lai lenh nay de thu lai." -ForegroundColor Yellow
    exit 1
}
[Environment]::SetEnvironmentVariable("GEMINI_API_KEY", $key, "User")
$key = $null
$ok = [bool][Environment]::GetEnvironmentVariable("GEMINI_API_KEY", "User")
if ($ok) {
    Write-Host "Da luu GEMINI_API_KEY: True. Hay bao Claude la xong." -ForegroundColor Green
} else {
    Write-Host "Luu khong thanh cong: False." -ForegroundColor Red
}
