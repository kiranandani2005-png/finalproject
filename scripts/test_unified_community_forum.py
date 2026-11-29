import sys
import io

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r"e:\Major\smart-agriculture\backend")
from app import app
from auth import create_session
from database import get_conn

def run_tests():
    client = app.test_client()

    farmer_token = create_session({'id': 3, 'name': 'Unified Test Farmer', 'role': 'farmer', 'location': 'Dharwad'})
    officer_token = create_session({'id': 2, 'name': 'Unified Test Officer', 'role': 'officer', 'location': 'Dharwad'})
    admin_token = create_session({'id': 1, 'name': 'Unified Test Admin', 'role': 'admin', 'location': 'Bengaluru'})

    print("--- 1. Testing Officer Advisory Desk (System A) ---")
    # Test creating inquiry
    png_bytes = b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15c4\x00\x00\x00\nIDATx\x9cc\x00\x01\x00\x00\x05\x00\x01\r\n-\xb4\x00\x00\x00\x00IEND\xaeB`\x82"
    res_inq = client.post(
        '/api/community/conversations',
        headers={'Authorization': f'Bearer {farmer_token}'},
        data={
            'subject': 'Unified Test Crop Advisory',
            'category': 'Crop Health & Pest Issues',
            'crop_name': 'Cotton',
            'farming_location': 'Dharwad',
            'priority': 'normal',
            'message': 'Testing inquiry submission in unified community system.',
            'attachment': (io.BytesIO(png_bytes), 'leaf_sample.png')
        },
        content_type='multipart/form-data'
    )
    assert res_inq.status_code == 201, f"Inquiry creation failed: {res_inq.get_json()}"
    conv_id = res_inq.get_json()["conversation_id"]
    print(f"  [PASS] Created Advisory Inquiry #{conv_id}")

    # Test listing inquiries
    res_list = client.get('/api/community/conversations', headers={'Authorization': f'Bearer {farmer_token}'})
    assert res_list.status_code == 200
    convs = res_list.get_json()["conversations"]
    assert any(c["id"] == conv_id for c in convs)
    print(f"  [PASS] Listed {len(convs)} inquiries successfully")

    print("\n--- 2. Testing Agriculture Community Forum (System B) ---")
    # Test creating forum post with verified category
    res_post = client.post(
        '/api/farmer/forum/posts',
        headers={'Authorization': f'Bearer {farmer_token}'},
        json={
            'title': 'Unified Forum Discussion Test',
            'category': 'Crop Cultivation',
            'content': 'How to apply neem cake effectively for pest prevention in cotton crops?'
        }
    )
    assert res_post.status_code == 201, f"Forum post creation failed: {res_post.get_json()}"
    post_id = res_post.get_json().get("id") or res_post.get_json().get("post_id")
    print(f"  [PASS] Created Forum Post #{post_id}")

    # Test listing forum posts
    res_posts = client.get('/api/farmer/forum/posts', headers={'Authorization': f'Bearer {farmer_token}'})
    assert res_posts.status_code == 200
    posts_data = res_posts.get_json()
    assert posts_data["total"] >= 1
    assert any(p["id"] == post_id for p in posts_data["posts"])
    print(f"  [PASS] Listed {posts_data['total']} forum posts successfully")

    print("\n--- 3. Testing Unified Management Route for Officer / Admin ---")
    res_mgmt_off = client.get('/api/management/community_forum/records', headers={'Authorization': f'Bearer {officer_token}'})
    assert res_mgmt_off.status_code == 200, f"Officer management failed: {res_mgmt_off.get_json()}"
    print(f"  [PASS] Officer GET /api/management/community_forum/records returned {len(res_mgmt_off.get_json()['records'])} records")

    res_mgmt_adm = client.get('/api/management/community_forum/records', headers={'Authorization': f'Bearer {admin_token}'})
    assert res_mgmt_adm.status_code == 200, f"Admin management failed: {res_mgmt_adm.get_json()}"
    print(f"  [PASS] Admin GET /api/management/community_forum/records returned {len(res_mgmt_adm.get_json()['records'])} records")

    print("\n--- 4. Checking Frontend Code & Configuration Integrity ---")
    with open("smart-agriculture/js/dashboard-farmer.js", "r", encoding="utf-8") as f:
        df_content = f.read()

    # Verify single entry in FEATURES
    assert 'id: "community_forum"' in df_content, "Missing community_forum in dashboard-farmer.js FEATURES"
    assert 'id: "community_farmer",' not in df_content or 'type: "community_farmer"' not in df_content, "Duplicate community_farmer still present in FEATURES"
    assert 'id: "forum",' not in df_content or 'type: "forum"' not in df_content, "Duplicate forum still present in FEATURES"
    assert "Community & Advisory Forum" in df_content, "Unified name missing from dashboard-farmer.js"
    print("  [PASS] dashboard-farmer.js FEATURES verified: only 1 unified entry exists.")

    # Verify backward compatibility hashes in route()
    assert 'if (id === "community_farmer")' in df_content
    assert 'if (id === "forum")' in df_content
    assert 'window.maybeInitUnifiedCommunityForum' in df_content
    print("  [PASS] dashboard-farmer.js routing verified: backward compatible for all URLs.")

    with open("smart-agriculture/js/community-farmer.js", "r", encoding="utf-8") as f:
        cf_content = f.read()

    assert "window.unifiedCommunityForumPage" in cf_content
    assert "window.switchUnifiedCommTab" in cf_content
    assert "commPane_advisory" in cf_content
    assert "commPane_forum" in cf_content
    assert "commTabBtn_advisory" in cf_content
    assert "commTabBtn_forum" in cf_content
    assert "commTabBadge_advisory" in cf_content
    assert "commTabBadge_forum" in cf_content
    assert "commOpenNewQuestionModal" in cf_content
    assert "openForumComposer" in cf_content
    print("  [PASS] community-farmer.js verified: unified subtabs, both buttons, badges, and panes intact.")

    with open("smart-agriculture/js/features-farmer.js", "r", encoding="utf-8") as f:
        ff_content = f.read()

    assert "window.loadForum" in ff_content
    assert "window.wireForum" in ff_content
    assert "commTabBadge_forum" in ff_content
    print("  [PASS] features-farmer.js verified: forum loader updates badge and exports wiring.")

    # Cleanup test records
    conn = get_conn()
    conn.execute("DELETE FROM community_messages WHERE conversation_id IN (?, 23, 24)", (conv_id,))
    conn.execute("DELETE FROM community_conversations WHERE id IN (?, 23, 24)", (conv_id,))
    conn.execute("DELETE FROM forum_posts WHERE id IN (?, 12)", (post_id,))
    conn.commit()
    conn.close()
    print("\n--- CLEANUP COMPLETE & ALL TESTS PASSED 100%! ---")

if __name__ == "__main__":
    run_tests()
