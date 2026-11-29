import requests, json, random
base = 'http://localhost:5000'
def log(m): print(m, flush=True)

admin = requests.post(base + '/api/login', json={'role':'admin','email':'admin@smartagri.com','password':'admin123'}, timeout=10).json()
ot = requests.post(base + '/api/login', json={'role':'officer','email':'officer@agri.gov.in','password':'officer123'}, timeout=10).json().get('token')
at = admin.get('token')
ft_email = 'advtest' + str(random.randint(10000,99999)) + '@x.com'
requests.post(base + '/api/register', json={'role':'farmer','name':'Test Farmer','phone':'9876543210','email':ft_email,'password':'pass123','location':'Bangalore, Karnataka'}, timeout=10)
ft = requests.post(base + '/api/login', json={'role':'farmer','email':ft_email,'password':'pass123'}, timeout=10).json().get('token')
log('Tokens: admin=' + str(bool(at)) + ' officer=' + str(bool(ot)) + ' farmer=' + str(bool(ft)))

# Source status
log('\n=== Source Status ===')
r = requests.get(base + '/api/farmer/advisory-sources/status', headers={'Authorization':'Bearer '+ft}, timeout=10)
d = r.json()
log('Weather: ' + str(d.get('weather',{}).get('provider')))
log('Satellite: ' + str(d.get('satellite',{}).get('status')))
log('Report rules: ' + str(d.get('report_rules',{}).get('status')))

# Advisory options + location search (v2)
log('\n=== Advisory Options + Location Search ===')
r = requests.get(base + '/api/farmer/advisory-options', headers={'Authorization':'Bearer '+ft}, timeout=10)
o = r.json()
log('Options status: ' + str(r.status_code) + ' soils=' + str(len(o.get('soil_types',[]))) + ' water=' + str(len(o.get('water_supply_types',[]))))
r = requests.get(base + '/api/farmer/advisory-location/search?q=Bangalore', headers={'Authorization':'Bearer '+ft}, timeout=20)
ls = r.json()
log('Location search status: ' + str(r.status_code) + ' results=' + str(len(ls.get('results',[]))))
if ls.get('results'): log('  first: ' + str(ls['results'][0]))
r = requests.get(base + '/api/farmer/advisories/search?q=Paddy', headers={'Authorization':'Bearer '+ft}, timeout=10)
log('History search status: ' + str(r.status_code))

# Create advisory (v2: no crop_stage/planting_date/lat-lon from the form)
log('\n=== Create Advisory (growing_crop) ===')
payload = {'crop_name':'Paddy','advisory_type':'growing_crop','crop_start_date':'2026-09-01','location_name':'Bangalore, Karnataka','soil_type':'Black Soil (Regur)','water_supply':'Borewell','notes':'Test'}
r = requests.post(base + '/api/farmer/advisories', json=payload, headers={'Authorization':'Bearer '+ft}, timeout=30)
log('Status: ' + str(r.status_code))
adv = r.json().get('advisory', {})
adv_id = adv.get('id')
log('ID=' + str(adv_id) + ' crop=' + str(adv.get('crop_name')) + ' status=' + str(adv.get('status')))
log('Weather available: ' + str(adv.get('weather_available')))

# List advisories
log('\n=== List Advisories ===')
r = requests.get(base + '/api/farmer/advisories', headers={'Authorization':'Bearer '+ft}, timeout=10)
adv_list = r.json().get('advisories', [])
log('Count: ' + str(len(adv_list)))

# Advisory board
log('\n=== Advisory Board ===')
r = requests.get(base + '/api/farmer/advisory-board', headers={'Authorization':'Bearer '+ft}, timeout=10)
b = r.json()
log('Board advisories: ' + str(len(b.get('advisories',[]))))
log('Guidance: ' + str(len(b.get('officer_guidance',[]))))
log('Rule engine: ' + str(b.get('rule_engine',{})))

# Farmer detail
log('\n=== Farmer Advisory Detail ===')
r = requests.get(base + '/api/farmer/advisories/' + str(adv_id), headers={'Authorization':'Bearer '+ft}, timeout=10)
log('Status: ' + str(r.status_code))
if r.ok:
    d = r.json().get('advisory',{})
    log('advisory_type: ' + str(d.get('advisory_type')) + ' crop_start_date: ' + str(d.get('crop_start_date')))
    log('soil_type: ' + str(d.get('soil_type')) + ' water_supply: ' + str(d.get('water_supply')))
    log('days_since_start: ' + str((d.get('report',{}).get('request',{}) or {}).get('days_since_start')))
    log('weather_snapshot keys: ' + str(list(d.get('weather_snapshot',{}).keys())))
    log('satellite_snapshot keys: ' + str(list(d.get('satellite_snapshot',{}).keys())))
    log('guidance count: ' + str(len(d.get('guidance',[]))))
    log('soil_images count: ' + str(len(d.get('soil_images',[]))))
    rep = d.get('report',{}).get('report_rules',{}) or {}
    log('rule pack alerts: ' + str(len(rep.get('alerts',[]))))

# Soil image upload (v2): two slots + farmer-owned download
log('\n=== Soil Image Upload ===')
import io
png = (b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01'
       b'\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\nIDATx\x9cc\x00\x01'
       b'\x00\x00\x05\x00\x01\r\n-\xb4\x00\x00\x00\x00IEND\xaeB`\x82')
for slot in (1, 2):
    r = requests.post(base + '/api/farmer/advisories/' + str(adv_id) + '/soil-image',
                      headers={'Authorization':'Bearer '+ft},
                      files={'image': ('soil' + str(slot) + '.png', io.BytesIO(png), 'image/png')},
                      data={'slot': str(slot)}, timeout=10)
    log('Upload slot ' + str(slot) + ': ' + str(r.status_code) + ' ' + str(r.json().get('message', r.json().get('error',''))))
r = requests.get(base + '/api/farmer/advisories/' + str(adv_id) + '/soil-image/1', headers={'Authorization':'Bearer '+ft}, timeout=10)
log('Farmer download slot 1: ' + str(r.status_code) + ' len=' + str(len(r.content)))
r = requests.get(base + '/api/officer/advisories/' + str(adv_id) + '/soil-image/1', headers={'Authorization':'Bearer '+ot}, timeout=10)
log('Officer download slot 1: ' + str(r.status_code) + ' (expect 200)')
r = requests.get(base + '/api/farmer/advisories/' + str(adv_id) + '/soil-image/1', headers={'Authorization':'Bearer '+ot}, timeout=10)
log('Officer blocked farmer route: ' + str(r.status_code) + ' (expect 403/404)')

# Officer list
log('\n=== Officer Advisory List ===')
r = requests.get(base + '/api/officer/advisories', headers={'Authorization':'Bearer '+ot}, timeout=10)
log('Status: ' + str(r.status_code) + ' count: ' + str(len(r.json().get('advisories',[]))))

# Officer add guidance
log('\n=== Officer Add Guidance ===')
r = requests.post(base + '/api/officer/advisories/' + str(adv_id) + '/guidance', json={'guidance_type':'Irrigation','content':'Check soil moisture before next irrigation. No rain expected in 3 days.'}, headers={'Authorization':'Bearer '+ot}, timeout=10)
log('Status: ' + str(r.status_code) + ' ' + str(r.json().get('message','')))

# Officer detail with guidance
log('\n=== Officer Advisory Detail ===')
r = requests.get(base + '/api/officer/advisories/' + str(adv_id), headers={'Authorization':'Bearer '+ot}, timeout=10)
log('Status: ' + str(r.status_code))
if r.ok:
    a = r.json().get('advisory',{})
    log('farmer_name: ' + str(a.get('farmer_name')))
    log('guidance count: ' + str(len(a.get('guidance',[]))))

# Officer activity
log('\n=== Officer Activity ===')
r = requests.get(base + '/api/officer/advisory-activity', headers={'Authorization':'Bearer '+ot}, timeout=10)
act = r.json().get('activity',[])
log('Activity count: ' + str(len(act)))
for a in act[:5]: log('  ' + str(a.get('action')) + ' | ' + str(a.get('farmer_name')) + ' | ' + str(a.get('actor_name')))

# Admin audit
log('\n=== Admin Advisory Activity ===')
r = requests.get(base + '/api/admin/advisory-activity', headers={'Authorization':'Bearer '+at}, timeout=10)
log('Status: ' + str(r.status_code) + ' count: ' + str(len(r.json().get('activity',[]))))

# Admin detail
log('\n=== Admin Advisory Detail ===')
r = requests.get(base + '/api/admin/advisories/' + str(adv_id), headers={'Authorization':'Bearer '+at}, timeout=10)
log('Status: ' + str(r.status_code))

# RBAC
log('\n=== RBAC ===')
r = requests.get(base + '/api/officer/advisories', headers={'Authorization':'Bearer '+ft}, timeout=10)
log('Farmer->officer: ' + str(r.status_code) + ' (expect 403)')
r = requests.get(base + '/api/admin/advisory-activity', headers={'Authorization':'Bearer '+ft}, timeout=10)
log('Farmer->admin: ' + str(r.status_code) + ' (expect 403)')

# Farmer sees officer guidance after it was added
log('\n=== Farmer sees guidance ===')
r = requests.get(base + '/api/farmer/advisories/' + str(adv_id), headers={'Authorization':'Bearer '+ft}, timeout=10)
if r.ok: log('Guidance count: ' + str(len(r.json().get('advisory',{}).get('guidance',[]))))

# Officer delete guidance
log('\n=== Delete Guidance ===')
r = requests.get(base + '/api/officer/advisories/' + str(adv_id), headers={'Authorization':'Bearer '+ot}, timeout=10)
if r.ok:
    gl = r.json().get('advisory',{}).get('guidance',[])
    if gl:
        gid = gl[0].get('id')
        r = requests.delete(base + '/api/officer/guidance/' + str(gid), headers={'Authorization':'Bearer '+ot}, timeout=10)
        log('Delete guidance: ' + str(r.status_code))

# Officer delete advisory
log('\n=== Delete Advisory ===')
p2 = {'crop_name':'Wheat','advisory_type':'new_crop','location_name':'Mysore','soil_type':'Red Soil','water_supply':'Canal'}
r = requests.post(base + '/api/farmer/advisories', json=p2, headers={'Authorization':'Bearer '+ft}, timeout=30)
adv2 = r.json().get('advisory',{}).get('id')
log('Created advisory 2: ' + str(adv2))
r = requests.delete(base + '/api/officer/advisories/' + str(adv2), headers={'Authorization':'Bearer '+ot}, timeout=10)
log('Delete advisory: ' + str(r.status_code))

# Persisted deletion
log('\n=== Persisted Deletion ===')
r = requests.get(base + '/api/officer/advisories', headers={'Authorization':'Bearer '+ot}, timeout=10)
log('Officer sees: ' + str(len(r.json().get('advisories',[]))) + ' advisories')
r = requests.get(base + '/api/farmer/advisories', headers={'Authorization':'Bearer '+ft}, timeout=10)
log('Farmer sees: ' + str(len(r.json().get('advisories',[]))) + ' advisories')

# Different crops/locations
log('\n=== Different crops/locations ===')
for crop in ['Cotton', 'Sugarcane']:
    r = requests.post(base + '/api/farmer/advisories', json={'crop_name':crop,'advisory_type':'new_crop','location_name':crop + ' region'}, headers={'Authorization':'Bearer '+ft}, timeout=30)
    log('Created ' + crop + ': ' + str(r.status_code))
r = requests.get(base + '/api/farmer/advisories', headers={'Authorization':'Bearer '+ft}, timeout=10)
log('Total farmer advisories: ' + str(len(r.json().get('advisories',[]))))
log('\n=== ALL TESTS COMPLETE ===')
