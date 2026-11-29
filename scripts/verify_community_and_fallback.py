import io
import sys

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r"e:\Major\smart-agriculture\backend")
from app import app
from auth import create_session
from database import get_conn

def run_tests():
    client = app.test_client()
    farmer_token = create_session({'id': 3, 'name': 'Verify Farmer', 'role': 'farmer', 'location': 'Handigund'})
    
    png_bytes = b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15c4\x00\x00\x00\nIDATx\x9cc\x00\x01\x00\x00\x05\x00\x01\r\n-\xb4\x00\x00\x00\x00IEND\xaeB`\x82"
    
    # CASE 1: Standard multipart/form-data submission from updated api.js
    data1 = {
        'subject': 'rose deases',
        'category': 'Crop Health & Pest Issues',
        'crop_name': 'rose',
        'farming_location': 'Handigund — Handigund → Raibag',
        'priority': 'high',
        'message': 'hhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhh',
        'attachment': (io.BytesIO(png_bytes), 'Screenshot 2026-10-29 110359.png')
    }
    
    res1 = client.post(
        '/api/community/conversations',
        headers={'Authorization': f'Bearer {farmer_token}'},
        data=data1,
        content_type='multipart/form-data'
    )
    print("Case 1 (Standard Multipart) Status:", res1.status_code)
    assert res1.status_code == 201, f"Case 1 failed: {res1.get_json()}"
    c1_id = res1.get_json()["conversation_id"]
    print("Case 1 Conversation ID:", c1_id)

    # CASE 2: Simulating old cached browser that sent Content-Type: application/json on FormData
    raw_multipart_payload = (
        b'------WebKitFormBoundary7MA4YWxkTrZu0gW\r\n'
        b'Content-Disposition: form-data; name="subject"\r\n\r\n'
        b'rose deases cached test\r\n'
        b'------WebKitFormBoundary7MA4YWxkTrZu0gW\r\n'
        b'Content-Disposition: form-data; name="crop_name"\r\n\r\n'
        b'rose\r\n'
        b'------WebKitFormBoundary7MA4YWxkTrZu0gW\r\n'
        b'Content-Disposition: form-data; name="category"\r\n\r\n'
        b'Crop Health & Pest Issues\r\n'
        b'------WebKitFormBoundary7MA4YWxkTrZu0gW\r\n'
        b'Content-Disposition: form-data; name="farming_location"\r\n\r\n'
        b'Handigund \xe2\x80\x94 Handigund \xe2\x86\x92 Raibag\r\n'
        b'------WebKitFormBoundary7MA4YWxkTrZu0gW\r\n'
        b'Content-Disposition: form-data; name="priority"\r\n\r\n'
        b'high\r\n'
        b'------WebKitFormBoundary7MA4YWxkTrZu0gW\r\n'
        b'Content-Disposition: form-data; name="message"\r\n\r\n'
        b'hhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhh\r\n'
        b'------WebKitFormBoundary7MA4YWxkTrZu0gW\r\n'
        b'Content-Disposition: form-data; name="attachment"; filename="Screenshot 2026-10-29 110359.png"\r\n'
        b'Content-Type: image/png\r\n\r\n'
        + png_bytes + b'\r\n'
        b'------WebKitFormBoundary7MA4YWxkTrZu0gW--\r\n'
    )
    
    res2 = client.post(
        '/api/community/conversations',
        headers={
            'Authorization': f'Bearer {farmer_token}',
            'Content-Type': 'application/json' # The exact cause of the user's issue!
        },
        data=raw_multipart_payload
    )
    print("Case 2 (Mismatched Header Fallback) Status:", res2.status_code)
    assert res2.status_code == 201, f"Case 2 failed: {res2.get_json()}"
    c2_id = res2.get_json()["conversation_id"]
    print("Case 2 Conversation ID:", c2_id)

    # 3. Verify Case 2 in Database
    res_get = client.get(f'/api/community/conversations/{c2_id}', headers={'Authorization': f'Bearer {farmer_token}'})
    assert res_get.status_code == 200
    conv2 = res_get.get_json()["conversation"]
    assert conv2["subject"] == "rose deases cached test"
    assert conv2["crop_name"] == "rose"
    assert "Handigund" in conv2["farmer_location"]
    msgs = res_get.get_json()["messages"]
    assert len(msgs) == 1
    assert msgs[0]["has_attachment"] is True
    print("[PASS] Fallback parser correctly handled mismatched header and saved title + attachment!")

    # Cleanup test records
    conn = get_conn()
    conn.execute("DELETE FROM community_messages WHERE conversation_id IN (?, ?)", (c1_id, c2_id))
    conn.execute("DELETE FROM community_conversations WHERE id IN (?, ?)", (c1_id, c2_id))
    conn.commit()
    conn.close()
    print("[PASS] Test conversations cleaned up successfully.")
    print("\nALL VERIFICATIONS PASSED 100%!")

if __name__ == "__main__":
    run_tests()
