# Smart Agriculture - Final Feature Endpoint Test
# Tests all 5 feature section APIs with real authentication

$BASE = "http://localhost:5000"
$PASS = $true

function Test-Endpoint($label, $url, $method="GET", $body=$null, $token=$null) {
    $headers = @{}
    if ($token) { $headers["Authorization"] = "Bearer $token" }
    try {
        if ($body) {
            $resp = Invoke-WebRequest -Uri "$BASE$url" -Method $method -Body $body -ContentType "application/json" -Headers $headers -UseBasicParsing -ErrorAction Stop
        } else {
            $resp = Invoke-WebRequest -Uri "$BASE$url" -Method $method -Headers $headers -UseBasicParsing -ErrorAction Stop
        }
        $data = $resp.Content | ConvertFrom-Json
        Write-Host "  [PASS] $label (HTTP $($resp.StatusCode))" -ForegroundColor Green
        return $data
    } catch {
        $code = $_.Exception.Response.StatusCode.value__
        Write-Host "  [FAIL] $label (HTTP $code) - $($_.Exception.Message.Split([char]10)[0])" -ForegroundColor Red
        $script:PASS = $false
        return $null
    }
}

Write-Host "`n=== Smart Agriculture Feature API Test ===" -ForegroundColor Cyan

# 1. Login as admin
Write-Host "`n-- Authentication --" -ForegroundColor Yellow
$loginData = Test-Endpoint "Admin Login" "/api/login" "POST" '{"email":"admin@smartagri.com","password":"admin123","role":"admin"}'
$adminToken = if ($loginData) { $loginData.token } else { "" }

# 2. Login as farmer (if farmer account exists)
$farmerLogin = Test-Endpoint "Farmer Login Attempt" "/api/login" "POST" '{"email":"verify@x.com","password":"pass123","role":"farmer"}'
$farmerToken = if ($farmerLogin) { $farmerLogin.token } else { $adminToken }

Write-Host "`n-- Direct Marketplace --" -ForegroundColor Yellow
$mp = Test-Endpoint "GET /api/farmer/marketplace/listings" "/api/farmer/marketplace/listings" "GET" $null $adminToken
if ($mp) { Write-Host "    total=$($mp.total) matched=$($mp.matched) transactions_supported=$($mp.transactions_supported)" }

Test-Endpoint "GET /api/officer/marketplace/listings (staff)" "/api/officer/marketplace/listings" "GET" $null $adminToken | Out-Null

Write-Host "`n-- AI Crop Match --" -ForegroundColor Yellow
$cmOpts = Test-Endpoint "GET /api/farmer/cropmatch/options" "/api/farmer/cropmatch/options" "GET" $null $adminToken
if ($cmOpts) { Write-Host "    crops_covered=$($cmOpts.crops_covered) seasons=$($cmOpts.seasons.Count)" }

$prefill = Test-Endpoint "GET /api/farmer/cropmatch/prefill (BUG FIX)" "/api/farmer/cropmatch/prefill" "GET" $null $adminToken
if ($prefill) { Write-Host "    prefill keys: $($prefill.prefill.PSObject.Properties.Name -join ', ')" }

$loc = Test-Endpoint "GET /api/farmer/cropmatch/location/search?q=Mandya" "/api/farmer/cropmatch/location/search?q=Mandya" "GET" $null $adminToken
if ($loc) { Write-Host "    results=$($loc.results.Count)" }

$cmBody = '{"location_name":"Mandya","soil_type":"Red Loamy Soil","water_supply":"Borewell/Groundwater","season":"Kharif (Monsoon)","duration_preference":"any"}'
$cm = Test-Endpoint "POST /api/farmer/cropmatch" "/api/farmer/cropmatch" "POST" $cmBody $adminToken
if ($cm) { Write-Host "    total_matched=$($cm.total_matched) location_status=$($cm.location.status)" }

Write-Host "`n-- Fertilizer Guide --" -ForegroundColor Yellow
$fg = Test-Endpoint "GET /api/farmer/fertilizer/guide" "/api/farmer/fertilizer/guide" "GET" $null $adminToken
if ($fg) { Write-Host "    total=$($fg.total) matched=$($fg.matched) categories=$($fg.categories.Count)" }

$fgCrop = Test-Endpoint "GET /api/farmer/fertilizer/guide/rice" "/api/farmer/fertilizer/guide/rice" "GET" $null $adminToken
if ($fgCrop) { Write-Host "    crop_name=$($fgCrop.crop_name) stages=$($fgCrop.stages.Count) source=$($fgCrop.source.Substring(0,[Math]::Min(40,$fgCrop.source.Length)))" }

$fgBody = '{"crop_key":"rice","N":"30","P":"20","K":"10","area":"2","area_unit":"acre"}'
$fgCalc = Test-Endpoint "POST /api/farmer/fertilizer/analysis" "/api/farmer/fertilizer/analysis" "POST" $fgBody $adminToken
if ($fgCalc) { Write-Host "    analysis.available=$($fgCalc.analysis.available)" }

Write-Host "`n-- Agriculture News --" -ForegroundColor Yellow
$news = Test-Endpoint "GET /api/farmer/news" "/api/farmer/news" "GET" $null $adminToken
if ($news) { Write-Host "    total=$($news.total) matched=$($news.matched) featured_alerts=$($news.featured_alerts.Count)" }

$newsCat = Test-Endpoint "GET /api/farmer/news?category=Weather" "/api/farmer/news?category=Weather" "GET" $null $adminToken
if ($newsCat) { Write-Host "    filtered matched=$($newsCat.matched)" }

Write-Host "`n-- Community Forum --" -ForegroundColor Yellow
$fCats = Test-Endpoint "GET /api/farmer/forum/categories" "/api/farmer/forum/categories" "GET" $null $adminToken
if ($fCats) { Write-Host "    categories=$($fCats.categories.Count)" }

$fPosts = Test-Endpoint "GET /api/farmer/forum/posts" "/api/farmer/forum/posts" "GET" $null $adminToken
if ($fPosts) { Write-Host "    total=$($fPosts.total) posts=$($fPosts.posts.Count)" }

$fReports = Test-Endpoint "GET /api/admin/forum/reports (admin)" "/api/admin/forum/reports" "GET" $null $adminToken
if ($fReports) { Write-Host "    reports=$($fReports.reports.Count)" }

# Test POST forum (create discussion)
$fPostBody = '{"title":"Test Kharif Crop Question","content":"Which crops are best for Kharif season in red soil?","category":"Crop Cultivation"}'
$newPost = Test-Endpoint "POST /api/farmer/forum/posts (create)" "/api/farmer/forum/posts" "POST" $fPostBody $adminToken
if ($newPost) { Write-Host "    created post id=$($newPost.id)" }

Write-Host "`n-- Summary --" -ForegroundColor Cyan
if ($script:PASS) {
    Write-Host "ALL TESTS PASSED - All 5 feature section APIs are functional." -ForegroundColor Green
} else {
    Write-Host "SOME TESTS FAILED - Review errors above." -ForegroundColor Red
}
