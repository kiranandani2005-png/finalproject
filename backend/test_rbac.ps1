# Smart Agriculture - RBAC Live Test Suite (part 1)
$ErrorActionPreference = "Continue"
$base = "http://localhost:5000"

function Test-Result($name, $cond) {
  if ($cond) { Write-Output ("PASS  " + $name) } else { Write-Output ("FAIL  " + $name) }
}
function Post($url, $body, $token) {
  $h = @{ "Content-Type" = "application/json" }
  if ($token) { $h["Authorization"] = "Bearer $token" }
  try { return Invoke-RestMethod -Uri ($base + $url) -Method Post -Headers $h -Body ($body | ConvertTo-Json) } catch { return $_.Exception.Response }
}
function GetApi($url, $token) {
  $h = @{}
  if ($token) { $h["Authorization"] = "Bearer $token" }
  try { return Invoke-RestMethod -Uri ($base + $url) -Method Get -Headers $h } catch { return $_.Exception.Response }
}

Write-Output "===== 1. LOGINS ====="
$admin = Post "/api/login" @{ role="admin"; email="admin@smartagri.com"; password="admin123" }
$officer = Post "/api/login" @{ role="officer"; email="officer@agri.gov.in"; password="officer123" }
Test-Result "Admin login" ($admin.token -ne $null)
Test-Result "Officer login" ($officer.token -ne $null)
$at = $admin.token; $ot = $officer.token

Write-Output "===== 2. REGISTER FARMER ====="
$reg = Post "/api/register" @{ role="farmer"; name="Test Farmer"; phone="9876543210"; email="farmer@test.com"; password="farmer123"; location="Anand, Gujarat" }
Write-Output ("Register: " + $reg.message)
$farmer = Post "/api/login" @{ role="farmer"; email="farmer@test.com"; password="farmer123" }
Test-Result "Farmer login" ($farmer.token -ne $null)
$ft = $farmer.token

Write-Output "===== 3. OFFICER ADDS INFO (farmer-facing + internal) ====="
$c1 = Post "/api/officer/info" @{ title="Kharif Advisory 2026"; category="Crop Advisory"; content="Use drought-resistant seed varieties this season."; audience="farmer" } $ot
$c2 = Post "/api/officer/info" @{ title="Internal Inspection Notes"; category="Other"; content="INTERNAL ONLY - must NOT be visible to farmers."; audience="internal" } $ot
Test-Result "Officer created farmer-facing info" ($c1.id -ne $null)
Test-Result "Officer created internal info" ($c2.id -ne $null)

Write-Output "===== 4. FARMER SEES ONLY FARMER-FACING INFO ====="
$ann = GetApi "/api/farmer/announcements" $ft
$titles = ($ann.announcements | ForEach-Object { $_.title }) -join "; "
Write-Output ("Farmer sees: " + $titles)
Test-Result "Farmer sees farmer-facing info" (($ann.announcements | Where-Object { $_.title -eq "Kharif Advisory 2026" } | Measure-Object).Count -eq 1)
Test-Result "Farmer does NOT see internal info" (($ann.announcements | Where-Object { $_.title -eq "Internal Inspection Notes" } | Measure-Object).Count -eq 0)


Write-Output "===== 5. ROLE-BASED ACCESS DENIAL ====="
$blocked1 = Post "/api/officer/info" @{ title="Hack attempt"; category="X"; content="farmer trying to write"; audience="internal" } $ft
Test-Result "Farmer CANNOT create info (403)" ($blocked1.StatusCode -eq 403)
$blocked2 = GetApi "/api/admin/audit" $ft
Test-Result "Farmer CANNOT read audit log (403)" ($blocked2.StatusCode -eq 403)
$blocked3 = GetApi "/api/admin/users" $ot
Test-Result "Officer CANNOT manage users (403)" ($blocked3.StatusCode -eq 403)
$blocked4 = GetApi "/api/farmer/announcements" $null
Test-Result "No token CANNOT read farmer info (401)" ($blocked4.StatusCode -eq 401)
$blocked5 = Post "/api/admin/info" @{ title="x"; category="x"; content="officer trying admin write" } $ot
Test-Result "Officer CANNOT use admin write API (403)" ($blocked5.StatusCode -eq 403)

Write-Output "===== 6. OFFICER UPDATES -> IMMEDIATE FARMER VISIBILITY ====="
try {
  $upd = Invoke-RestMethod -Uri ($base + "/api/officer/info/" + $c1.id) -Method Put -Headers @{ Authorization = "Bearer $ot" } -ContentType "application/json" -Body ('{"title":"Kharif Advisory 2026 (Updated)","audience":"farmer"}')
  Write-Output ("Update: " + $upd.message)
  $updOk = $true
} catch { $updOk = $false }
Test-Result "Officer update accepted (PUT)" $updOk
$ann2 = GetApi "/api/farmer/announcements" $ft
Test-Result "Farmer sees the update immediately" (($ann2.announcements | Where-Object { $_.title -like "*Updated*" } | Measure-Object).Count -eq 1)

Write-Output "===== 7. ADMIN: FULL VISIBILITY + AUDIT TRAIL ====="
$ainfo = GetApi "/api/admin/info" $at
Test-Result "Admin sees ALL info incl. internal" (($ainfo.info | Where-Object { $_.audience -eq "internal" } | Measure-Object).Count -ge 1)
$updater = $ainfo.info | Where-Object { $_.id -eq $c1.id }
Write-Output ("Created by: " + $updater.created_by_name + " | Updated by: " + $updater.updated_by_name + " | At: " + $updater.updated_at)
Test-Result "Admin sees WHO updated (officer)" ($updater.updated_by_name -eq "Demo Officer")
$audit = GetApi "/api/admin/audit" $at
$last = $audit.audit | Select-Object -First 1
Write-Output ("Latest audit: [" + $last.timestamp + "] " + $last.user_name + " (" + $last.user_role + ") " + $last.action + " -> " + $last.details)
Test-Result "Audit log records officer change with timestamp" ($last.user_role -eq "officer" -and $last.timestamp -ne $null)
$stats = GetApi "/api/admin/stats" $at
Write-Output ("Stats: users=" + $stats.users_total + " farmers=" + $stats.farmers + " officers=" + $stats.officers + " info=" + $stats.info_total)
Test-Result "Admin stats work" ($stats.users_total -ge 3)

Write-Output "===== 8. ADMIN CRUD ====="
$ac = Post "/api/admin/info" @{ title="National Scheme Notice"; category="Subsidy / Scheme"; content="PM-Kisan beneficiaries list announced."; audience="farmer" } $at
Test-Result "Admin can create info" ($ac.id -ne $null)
$ann3 = GetApi "/api/farmer/announcements" $ft
Test-Result "Admin-created info visible to farmer" (($ann3.announcements | Where-Object { $_.title -eq "National Scheme Notice" } | Measure-Object).Count -eq 1)

Write-Output "===== 9. OFFICER REGISTRATION BLOCKED (Admin-only creation rule) ====="
$oreg = Post "/api/register" @{ role="officer"; name="New Officer"; phone="9876543211"; email="newofficer@agri.gov.in"; password="officer999"; location="-" }
Test-Result "Officer self-registration rejected (403)" ($oreg.StatusCode -eq 403)
$ofail = Post "/api/login" @{ role="officer"; email="newofficer@agri.gov.in"; password="officer999" }
Test-Result "Unregistered officer CANNOT login" ($ofail.StatusCode -eq 401 -or $ofail.StatusCode -eq 403)

Write-Output "===== 10. DELETE (CRUD completeness) ====="
try { Invoke-RestMethod -Uri ($base + "/api/officer/info/" + $c1.id) -Method Delete -Headers @{ Authorization = "Bearer $ot" } | Out-Null; Write-Output "PASS  Officer delete works" } catch { Write-Output "FAIL  Officer delete" }
try { Invoke-RestMethod -Uri ($base + "/api/officer/info/" + $c2.id) -Method Delete -Headers @{ Authorization = "Bearer $ot" } | Out-Null; Write-Output "PASS  Officer delete 2" } catch { Write-Output "FAIL  Officer delete 2" }

Write-Output "===== TEST SUITE COMPLETE ====="
