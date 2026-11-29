"""End-to-end verification: auth, location, persistence, lifecycle, images, flags."""
import datetime
import io
import random
import sys

import requests

base = 'http://localhost:5000'
ok = True


def check(label, condition, extra=''):
    global ok
    if not condition:
        ok = False
    print(('PASS ' if condition else 'FAIL ') + label + ((' | ' + str(extra)) if extra else ''), flush=True)


def farmer_session():
    email = 'e2e' + str(random.randint(100000, 999999)) + '@x.com'
    requests.post(base + '/api/register', json={'role': 'farmer', 'name': 'E2E Farmer', 'phone': '9876500000',
                                                'email': email, 'password': 'pass123',
                                                'location': 'Handigund, Belagavi'}, timeout=15)
    return requests.post(base + '/api/login', json={'role': 'farmer', 'email': email, 'password': 'pass123'},
                         timeout=15).json().get('token')


PNG = (b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01'
       b'\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\nIDATx\x9cc\x00\x01'
       b'\x00\x00\x05\x00\x01\r\n-\xb4\x00\x00\x00\x00IEND\xaeB`\x82')

ot = requests.post(base + '/api/login', json={'role': 'officer', 'email': 'officer@agri.gov.in',
                                              'password': 'officer123'}, timeout=15).json().get('token')
at = requests.post(base + '/api/login', json={'role': 'admin', 'email': 'admin@smartagri.com',
                                              'password': 'admin123'}, timeout=15).json().get('token')
ft = farmer_session()
check('auth tokens', bool(ot and at and ft))

r = requests.get(base + '/api/farmer/advisory-location/search', params={'q': 'Handigund'},
                 headers={'Authorization': 'Bearer ' + ft}, timeout=25)
results = r.json().get('results', [])
check('location search returns verified result', r.ok and len(results) >= 1, results[:1])
coords = results[0] if results else {}

start_date = '2026-08-01'
payload = {'crop_name': 'Paddy', 'advisory_type': 'growing_crop', 'crop_start_date': start_date,
           'location_name': coords.get('name', 'Handigund'), 'location_detail': coords.get('location_detail', ''),
           'soil_type': 'Black Soil (Regur)', 'water_supply': 'Borewell',
           'latitude': coords.get('latitude'), 'longitude': coords.get('longitude'),
           'notes': 'Borewell irrigation planned every week'}
r = requests.post(base + '/api/farmer/advisories', json=payload, headers={'Authorization': 'Bearer ' + ft}, timeout=40)
aid = r.json().get('advisory', {}).get('id')
check('create growing-crop advisory', r.status_code == 201 and bool(aid), r.status_code)

for slot in (1, 2):
    r = requests.post(base + '/api/farmer/advisories/%d/soil-image' % aid,
                      headers={'Authorization': 'Bearer ' + ft},
                      files={'image': ('soil%d.png' % slot, io.BytesIO(PNG), 'image/png')},
                      data={'slot': str(slot)}, timeout=20)
    check('soil image slot %d stored' % slot, r.status_code == 200, r.status_code)

r = requests.get(base + '/api/farmer/advisories/%d' % aid, headers={'Authorization': 'Bearer ' + ft}, timeout=25)
a = r.json().get('advisory', {})
report = a.get('report', {})
lc = report.get('lifecycle', {})
check('detail returns 200', r.ok)
check('crop/soil/water persisted', a.get('crop_name') == 'Paddy' and a.get('soil_type') and a.get('water_supply'))
check('crop start date persisted', a.get('crop_start_date') == start_date, a.get('crop_start_date'))
check('2 soil images persisted', len(a.get('soil_images', [])) == 2)
check('weather snapshot stored', a.get('weather_snapshot', {}).get('status') == 'available',
      a.get('weather_snapshot', {}).get('status'))
check('satellite status honest',
      a.get('satellite_snapshot', {}).get('status') in ('unavailable', 'configured', 'available'))
check('lifecycle dated', lc.get('status') in ('active', 'cycle_extended'), lc.get('status'))
check('lifecycle timeline stages', len(lc.get('timeline', [])) >= 5, len(lc.get('timeline', [])))
check('current stage from start date', bool(lc.get('current_stage')), lc.get('current_stage'))
check('interval reference does not create dated irrigation windows',
      not lc.get('irrigation_windows') and lc.get('irrigation_schedule_status') == 'interval_reference_only',
      (lc.get('irrigation_windows'), lc.get('irrigation_schedule_status')))
check('harvest window estimated', bool((lc.get('expected_harvest_window') or {}).get('from')))
check('today summary populated', bool((lc.get('today_summary') or {}).get('actions')))
check('soil analysis not fabricated', report.get('soil_analysis', {}).get('status') == 'not_performed')
check('evidence summary present', bool(report.get('evidence_summary', {}).get('verified_inputs')))
ev = report.get('evidence_summary', {})
check('decision basis names recorded start date',
      'recorded crop start date' in (ev.get('decision_basis') or ''), ev.get('decision_basis'))
check('soil analysis listed as unavailable input',
      any('Soil analysis' in x for x in ev.get('unavailable_inputs', [])), ev.get('unavailable_inputs'))
check('days since start computed at read time',
      report.get('request', {}).get('days_since_start') ==
      (datetime.date.today() - datetime.date(2026, 8, 1)).days,
      report.get('request', {}).get('days_since_start'))
wsnap = a.get('weather_snapshot') or {}
check('weather records requested field coordinates',
      wsnap.get('status') != 'available' or (
          abs(float(wsnap.get('requested_latitude')) - float(a.get('latitude'))) < 1e-9
          and abs(float(wsnap.get('requested_longitude')) - float(a.get('longitude'))) < 1e-9),
      (wsnap.get('requested_latitude'), wsnap.get('requested_longitude'),
       a.get('latitude'), a.get('longitude')))
rules = report.get('report_rules', {})
check('timing flags explicit message', bool(rules.get('message')), rules.get('message'))
print('   timing alerts:', len(rules.get('alerts', [])), [x['rule_id'] for x in rules.get('alerts', [])])
print('   current stage:', lc.get('current_stage'), '| day', lc.get('days_since_start'),
      '| harvest', (lc.get('expected_harvest_window') or {}).get('from'))

r = requests.get(base + '/api/farmer/advisories/%d/soil-image/1?token=%s' % (aid, ft), timeout=15)
check('image served via ?token=', r.status_code == 200 and len(r.content) > 30, r.status_code)
r2 = requests.get(base + '/api/farmer/advisories/%d/soil-image/1' % aid, timeout=15)
check('image blocked without auth', r2.status_code in (401, 403), r2.status_code)

original = a.get('weather_snapshot', {}).get('retrieved_at')
r = requests.post(base + '/api/farmer/advisories/%d/weather-refresh' % aid,
                  headers={'Authorization': 'Bearer ' + ft}, timeout=30)
check('weather refresh stored separately',
      r.status_code == 201 and len(r.json().get('weather_updates', [])) == 1, r.status_code)
a2 = requests.get(base + '/api/farmer/advisories/%d' % aid, headers={'Authorization': 'Bearer ' + ft},
                  timeout=25).json().get('advisory', {})
check('original snapshot preserved', a2.get('weather_snapshot', {}).get('retrieved_at') == original, original)
check('weather_updates exposed', len(a2.get('weather_updates', [])) == 1)

r = requests.post(base + '/api/farmer/advisories', json={'crop_name': 'Tomato', 'advisory_type': 'new_crop',
                                                         'location_name': 'Handigund', 'soil_type': 'Red Soil',
                                                         'water_supply': 'Canal'},
                  headers={'Authorization': 'Bearer ' + ft}, timeout=40)
aid2 = r.json().get('advisory', {}).get('id')
lc2 = requests.get(base + '/api/farmer/advisories/%d' % aid2, headers={'Authorization': 'Bearer ' + ft},
                   timeout=25).json().get('advisory', {}).get('report', {}).get('lifecycle', {})
check('new crop lifecycle awaiting start date', lc2.get('status') == 'awaiting_start_date', lc2.get('status'))
check('new crop relative stages', all('offset_from_days' in t for t in lc2.get('timeline', [])))
check('new crop relative stages use planning status',
      bool(lc2.get('timeline')) and all(t.get('status') == 'planning' for t in lc2.get('timeline', [])),
      [t.get('status') for t in lc2.get('timeline', [])])
check('new crop makes no dated lifecycle claims',
      lc2.get('current_stage') is None and lc2.get('days_since_start') is None
      and not lc2.get('next_actions') and not lc2.get('later_actions')
      and not lc2.get('irrigation_windows'),
      (lc2.get('current_stage'), lc2.get('days_since_start')))
t2 = lc2.get('today_summary') or {}
check('new crop today explains no date-based action',
      not t2.get('actions') and bool(t2.get('note')), t2)
check('new crop start-date kind is unset',
      lc2.get('start_date_kind') == 'planned_or_unset', lc2.get('start_date_kind'))
rep2 = requests.get(base + '/api/farmer/advisories/%d' % aid2, headers={'Authorization': 'Bearer ' + ft},
                    timeout=25).json().get('advisory', {}).get('report', {})
ev2 = rep2.get('evidence_summary', {})
check('no-start-date recorded as unavailable input',
      any('start date' in x for x in ev2.get('unavailable_inputs', [])), ev2.get('unavailable_inputs'))
check('decision basis states relative planning',
      'relative planning' in (ev2.get('decision_basis') or ''), ev2.get('decision_basis'))

r = requests.post(base + '/api/farmer/advisories', json={'crop_name': 'Dragonfruit', 'advisory_type': 'growing_crop',
                                                         'crop_start_date': '2026-06-01',
                                                         'location_name': 'Handigund'},
                  headers={'Authorization': 'Bearer ' + ft}, timeout=40)
aid3 = r.json().get('advisory', {}).get('id')
lc3 = requests.get(base + '/api/farmer/advisories/%d' % aid3, headers={'Authorization': 'Bearer ' + ft},
                   timeout=25).json().get('advisory', {}).get('report', {}).get('lifecycle', {})
check('unknown crop insufficient_data', lc3.get('status') == 'insufficient_data', lc3.get('status'))

requests.post(base + '/api/officer/advisories/%d/guidance' % aid,
              json={'guidance_type': 'Irrigation review',
                    'content': 'Check field moisture; stored forecast shows rain soon.'},
              headers={'Authorization': 'Bearer ' + ot}, timeout=15)
g = requests.get(base + '/api/farmer/advisories/%d' % aid, headers={'Authorization': 'Bearer ' + ft},
                 timeout=25).json().get('advisory', {}).get('guidance', [])
check('officer guidance visible to farmer', len(g) == 1 and g[0].get('officer_name'), g[:1])

r = requests.get(base + '/api/officer/advisories/%d' % aid, headers={'Authorization': 'Bearer ' + ot}, timeout=25)
check('officer detail has lifecycle+images',
      r.ok and len(r.json()['advisory'].get('soil_images', [])) == 2
      and bool(r.json()['advisory'].get('report', {}).get('lifecycle')))
r = requests.get(base + '/api/admin/advisories/%d' % aid, headers={'Authorization': 'Bearer ' + at}, timeout=25)
check('admin detail accessible', r.ok)
r = requests.get(base + '/api/officer/advisories/%d' % aid, headers={'Authorization': 'Bearer ' + ft}, timeout=15)
check('farmer blocked from officer route', r.status_code == 403, r.status_code)

gid = (g[0] or {}).get('id') if g else None
r = requests.delete(base + '/api/officer/guidance/%d' % gid,
                    headers={'Authorization': 'Bearer ' + ot}, timeout=15)
check('officer guidance deleted persistently', r.ok, (r.status_code, r.text[:120]))
g_after = requests.get(base + '/api/farmer/advisories/%d' % aid, headers={'Authorization': 'Bearer ' + ft},
                       timeout=25).json().get('advisory', {}).get('guidance', [])
check('deleted guidance no longer shown to farmer', not g_after, g_after)

rows = requests.get(base + '/api/farmer/advisories', headers={'Authorization': 'Bearer ' + ft},
                    timeout=15).json().get('advisories', [])
check('history keeps separate records', len(rows) >= 3, len(rows))
found = requests.get(base + '/api/farmer/advisories/search', params={'q': 'Paddy'},
                     headers={'Authorization': 'Bearer ' + ft}, timeout=15).json().get('advisories', [])
check('history search returns stored record', len(found) >= 1)

# --- Satellite Environmental Evidence: real MOSDAC mdapi workflow ---
sat = a.get('satellite_snapshot') or {}
obs = sat.get('observation') or {}
check('satellite provider is mosdac', sat.get('provider') == 'mosdac', sat.get('provider'))
check('satellite available with real EVI observation',
      sat.get('status') == 'available' and isinstance(obs.get('evi'), (int, float))
      and obs.get('scene') and obs.get('pixel_latitude') is not None,
      sat.get('message'))
check('satellite dataset is verified E06OCM_L2C_LAC_EV',
      (sat.get('granule') or {}).get('dataset') == 'E06OCM_L2C_LAC_EV',
      (sat.get('granule') or {}).get('dataset'))
check('satellite message names scene and observation time',
      'E06OCML2EV' in (sat.get('message') or '') and 'observed' in (sat.get('message') or ''),
      sat.get('message'))
check('report evidence lists verified satellite observation',
      any('MOSDAC' in x for x in report.get('evidence_summary', {}).get('verified_inputs', [])))
check('decision basis marks satellite as evidence only',
      'environmental evidence only' in
      (report.get('evidence_summary', {}).get('decision_basis') or ''),
      report.get('evidence_summary', {}).get('decision_basis'))

# Unavailable case: a location no candidate scene covers (no fabricated data).
r = requests.get(base + '/api/farmer/advisory-location/search', params={'q': 'Kargil'},
                 headers={'Authorization': 'Bearer ' + ft}, timeout=25)
kres = r.json().get('results', [])
check('kargil location resolved for unavailable case', r.ok and len(kres) >= 1, kres[:1])
kcoords = kres[0] if kres else {}
r = requests.post(base + '/api/farmer/advisories',
                  json={'crop_name': 'Apple', 'advisory_type': 'new_crop',
                        'location_name': kcoords.get('name', 'Kargil'),
                        'location_detail': kcoords.get('location_detail', ''),
                        'soil_type': 'Loamy Soil', 'water_supply': 'Canal',
                        'latitude': kcoords.get('latitude'), 'longitude': kcoords.get('longitude'),
                        'notes': 'High altitude orchard'},
                  headers={'Authorization': 'Bearer ' + ft}, timeout=90)
sat2 = (r.json().get('advisory') or {}).get('satellite_snapshot') or {}
check('satellite unavailable outside coverage without fabricated data',
      r.status_code == 201 and sat2.get('status') == 'unavailable'
      and not sat2.get('observation') and bool(sat2.get('message')),
      sat2.get('message'))

print('\nRESULT:', 'ALL CHECKS PASSED' if ok else 'SOME CHECKS FAILED')
sys.exit(0 if ok else 1)



