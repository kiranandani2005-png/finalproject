# Farmer feature pages data-flow test
$base = "http://localhost:5000"
function Test-Result($name, $cond) { if ($cond) { Write-Output ("PASS  " + $name) } else { Write-Output ("FAIL  " + $name) } }

$ot = (Invoke-RestMethod -Uri "$base/api/login" -Method Post -ContentType "application/json" -Body '{"role":"officer","email":"officer@agri.gov.in","password":"officer123"}').token
try { $ft = (Invoke-RestMethod -Uri "$base/api/login" -Method Post -ContentType "application/json" -Body '{"role":"farmer","email":"farmer@test.com","password":"farmer123"}').token } catch { $ft = $null }
if (-not $ft) {
  try { Invoke-RestMethod -Uri "$base/api/register" -Method Post -ContentType "application/json" -Body '{"role":"farmer","name":"Test Farmer","phone":"9876543210","email":"farmer@test.com","password":"farmer123","location":"Anand"}' | Out-Null } catch {}
  $ft = (Invoke-RestMethod -Uri "$base/api/login" -Method Post -ContentType "application/json" -Body '{"role":"farmer","email":"farmer@test.com","password":"farmer123"}').token
}
Write-Output "Tokens: officer=$([bool]$ot) farmer=$([bool]$ft)"

# Officer publishes one item per farmer feature category
Invoke-RestMethod -Uri "$base/api/officer/info" -Method Post -Headers @{Authorization="Bearer $ot"} -ContentType "application/json" -Body '{"title":"Tomato Rates - Ahmedabad Mandi","category":"Market Price","content":"Tomato: Rs 28/kg, Onion: Rs 22/kg","audience":"farmer"}' | Out-Null
Invoke-RestMethod -Uri "$base/api/officer/info" -Method Post -Headers @{Authorization="Bearer $ot"} -ContentType "application/json" -Body '{"title":"Rain Alert - North Gujarat","category":"Weather Advisory","content":"Heavy rain expected in next 48 hours. Delay harvesting.","audience":"farmer"}' | Out-Null
Invoke-RestMethod -Uri "$base/api/officer/info" -Method Post -Headers @{Authorization="Bearer $ot"} -ContentType "application/json" -Body '{"title":"PM-KISAN 18th Installment","category":"Subsidy / Scheme","content":"Beneficiaries receive Rs 6000 yearly. Check portal.","audience":"farmer"}' | Out-Null
Invoke-RestMethod -Uri "$base/api/officer/info" -Method Post -Headers @{Authorization="Bearer $ot"} -ContentType "application/json" -Body '{"title":"Kharif: Groundnut advised","category":"Crop Advisory","content":"Groundnut suits sandy loam this season; urea dose 45kg/acre.","audience":"farmer"}' | Out-Null
Invoke-RestMethod -Uri "$base/api/officer/info" -Method Post -Headers @{Authorization="Bearer $ot"} -ContentType "application/json" -Body '{"title":"Agri StartUp Conclave 2026","category":"Other","content":"National agri-news: conclave on 5 Oct.","audience":"farmer"}' | Out-Null
# internal item must never reach farmer
Invoke-RestMethod -Uri "$base/api/officer/info" -Method Post -Headers @{Authorization="Bearer $ot"} -ContentType "application/json" -Body '{"title":"INTERNAL: quota notes","category":"Other","content":"internal only","audience":"internal"}' | Out-Null

$ann = Invoke-RestMethod -Uri "$base/api/farmer/announcements" -Headers @{Authorization="Bearer $ft"}
$titles = $ann.announcements | ForEach-Object { $_.title }
Write-Output ("Farmer announcements (" + $ann.announcements.Count + "): " + ($titles -join " | "))
Test-Result "Farmer sees 5 published items" ($ann.announcements.Count -ge 5)
Test-Result "Internal item NOT visible to farmer" (-not ($titles -contains "INTERNAL: quota notes"))

# Category mapping used by the farmer feature pages
$mp = @{}; $ann.announcements | ForEach-Object { $mp[$_.category] = $mp[$_.category] + 1 }
Test-Result "Weather page data (Weather Advisory)" ($mp["Weather Advisory"] -ge 1)
Test-Result "Mandi page data (Market Price)" ($mp["Market Price"] -ge 1)
Test-Result "Schemes page data (Subsidy / Scheme)" ($mp["Subsidy / Scheme"] -ge 1)
Test-Result "CropMatch + Fertilizer data (Crop Advisory)" ($mp["Crop Advisory"] -ge 1)
Test-Result "News page data (Other)" ($mp["Other"] -ge 1)

# RBAC spot check: farmer cannot read audit
try { Invoke-RestMethod -Uri "$base/api/admin/audit" -Headers @{Authorization="Bearer $ft"} | Out-Null; Write-Output "FAIL  farmer read audit" } catch { Test-Result "Farmer CANNOT read audit (403)" ($_.Exception.Response.StatusCode.value__ -eq 403) }
Write-Output "===== FEATURE DATA-FLOW TEST COMPLETE ====="
