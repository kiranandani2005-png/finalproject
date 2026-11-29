import sys
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, 'smart-agriculture/backend')

from mandi_sync import resolve_dynamic_fruit_or_crop

print("Testing resolve_dynamic_fruit_or_crop('Alphonso Mango', 'Bagalkote APMC Yard')...")
try:
    res = resolve_dynamic_fruit_or_crop('Alphonso Mango', mandi_name='Bagalkote APMC Yard', user_id=1)
    print("Result:", res)
except Exception as e:
    import traceback
    traceback.print_exc()
