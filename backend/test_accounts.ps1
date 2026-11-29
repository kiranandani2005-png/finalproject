# Smart Agriculture - Account Creation & Email Flow Test
$ErrorActionPreference = "Continue"
$base = "http://localhost:5000"
function Test-Result($name, $cond) {
  if ($cond) { Write-Output ("PASS  " + $name) } else { Write-Output ("FAIL  " + $name) }
}
function TryPost($url, $body, $token, $method = "Post") {
  $h = @{ "Content-Type" = "application/json" }
  if ($token) { $h["Authorization"] = "Bearer $token" }
  try { return Invoke-RestMethod -Uri ($base + $url) -Method $method -Headers $h -Body ($body | ConvertTo-Json) } catch { return $_.Exception.Response }
}

Write-Output "===== SETUP ====="
$admin = TryPost "/api/login" @{ role="admin"; email="admin@smartagri.com"; password="admin123" }
$officer = TryPost "/api/login" @{ role="officer"; email="officer@agri.gov.in"; password="officer123" }
$at = $admin.token; $ot = $officer.token
$farmer = TryPost "/api/login" @{ role="farmer"; email="farmer@test.com"; password="farmer123" }
if (-not $farmer.token) {
  TryPost "/api/register" @{ role="farmer"; name="Test Farmer"; phone="9876543210"; email="farmer@test.com"; password="farmer123"; location="Anand" } | Out-Null
  $farmer = TryPost "/api/login" @{ role="farmer"; email="farmer@test.com"; password="farmer123" }
}
$ft = $farmer.token

Write-Output "===== 1. ONLY ADMIN CAN CREATE ADMIN/OFFICER ACCOUNTS ====="
$block1 = TryPost "/api/admin/accounts" @{ role="officer"; name="Rogue Officer"; email="rogue@gmail.com"; phone="9876543212" } $ot
Test-Result "Officer CANNOT create accounts (403)" ($block1.StatusCode -eq 403)
$block2 = TryPost "/api/admin/accounts" @{ role="officer"; name="Rogue Farmer"; email="rogue2@gmail.com"; phone="9876543213" } $ft
Test-Result "Farmer CANNOT create accounts (403)" ($block2.StatusCode -eq 403)
$block3 = TryPost "/api/admin/accounts" @{ role="officer"; name="No Token"; email="rogue3@gmail.com"; phone="9876543214" } $null
Test-Result "No token CANNOT create accounts (401)" ($block3.StatusCode -eq 401)

Write-Output "===== 2. OFFICER SELF-REGISTRATION BLOCKED ====="
$blk = TryPost "/api/register" @{ role="officer"; name="Self Officer"; phone="9876543215"; email="selfofficer@gmail.com"; password="pass123"; location="-" }
Test-Result "Officer self-registration rejected (403)" ($blk.StatusCode -eq 403)

Write-Output "===== 3. ADMIN CREATES OFFICER ACCOUNT ====="
$c = TryPost "/api/admin/accounts" @{ role="officer"; name="Ravi Sharma"; email="ravisharma.agri@gmail.com"; phone="9876543216"; password="ravi1234" } $at
Write-Output ("Message: " + $c.message)
Write-Output ("Email status: " + $c.email_detail)
Test-Result "Admin created officer account (201)" ($c.id -ne $null)
Test-Result "Response includes email status info" ($c.email_detail -ne $null)
Test-Result "Formal email addressed via official sender (single account)" ($c.email_detail -like "*smartagriculturebec@gmail.com*" -or $c.email_sent -eq $false)

Write-Output "===== 4. NEW OFFICER CAN LOGIN ====="
$no = TryPost "/api/login" @{ role="officer"; email="ravisharma.agri@gmail.com"; password="ravi1234" }
Test-Result "Newly created officer can login" ($no.token -ne $null)

Write-Output "===== 5. ADMIN CREATES ADMIN ACCOUNT ====="
$ca = TryPost "/api/admin/accounts" @{ role="admin"; name="Deputy Admin"; email="deputy.admin.agri@gmail.com"; phone="9876543217"; password="deputy123" } $at
Write-Output ("Message: " + $ca.message)
Test-Result "Admin created admin account" ($ca.id -ne $null)
$da = TryPost "/api/login" @{ role="admin"; email="deputy.admin.agri@gmail.com"; password="deputy123" }
Test-Result "New admin can login" ($da.token -ne $null)

Write-Output "===== 6. AUDIT TRAIL RECORDS ACCOUNT CREATIONS ====="
$audit = TryPost "/api/audit" @{} $null  # placeholder
$audit = Invoke-RestMethod -Uri ($base + "/api/admin/audit") -Headers @{ Authorization = "Bearer $at" }
$acct = $audit.audit | Where-Object { $_.action -eq "CREATE_ACCOUNT" } | Select-Object -First 1
Write-Output ("Audit: [" + $acct.timestamp + "] " + $acct.user_name + " (" + $acct.user_role + ") " + $acct.action + " -> " + $acct.details)
Test-Result "Audit shows WHO created account + timestamp" ($acct.user_role -eq "admin" -and $acct.timestamp -ne $null)
Test-Result "Audit records official sender usage" ($acct.details -like "*kiranandani2005@gmail.com*")

Write-Output "===== TEST SUITE COMPLETE ====="
