import io
import re

raw_body = b'------WebKitFormBoundary7MA4YWxkTrZu0gW\r\nContent-Disposition: form-data; name="subject"\r\n\r\nrose deases\r\n------WebKitFormBoundary7MA4YWxkTrZu0gW\r\nContent-Disposition: form-data; name="category"\r\n\r\nCrop Health & Pest Issues\r\n------WebKitFormBoundary7MA4YWxkTrZu0gW\r\nContent-Disposition: form-data; name="crop_name"\r\n\r\nrose\r\n------WebKitFormBoundary7MA4YWxkTrZu0gW\r\nContent-Disposition: form-data; name="farming_location"\r\n\r\nHandigund\r\n------WebKitFormBoundary7MA4YWxkTrZu0gW\r\nContent-Disposition: form-data; name="priority"\r\n\r\nhigh\r\n------WebKitFormBoundary7MA4YWxkTrZu0gW\r\nContent-Disposition: form-data; name="message"\r\n\r\nhhhhhhhhhhhhhhhhh\r\n------WebKitFormBoundary7MA4YWxkTrZu0gW\r\nContent-Disposition: form-data; name="attachment"; filename="Screenshot 2026-10-29 110359.png"\r\nContent-Type: image/png\r\n\r\nFAKE_PNG_BYTES_HERE\r\n------WebKitFormBoundary7MA4YWxkTrZu0gW--\r\n'

body_str = raw_body.decode("utf-8", errors="ignore")
matches = re.findall(r'name=["\']([^"\']+)["\'](?:\s*;\s*filename=["\']([^"\']+)["\'])?.*?\r?\n\r?\n(.*?)(?=\r?\n------)', body_str, re.DOTALL)
parsed_fields = {}
raw_file_obj = None

for fname, ffilename, fval in matches:
    if not ffilename:
        parsed_fields[fname] = fval.strip()
    elif fname in ("attachment", "image") and ffilename:
        header_pat = rf'Content-Disposition:\s*form-data;\s*name=["\']{fname}["\'];\s*filename=["\']([^"\']+)["\'].*?\r?\n\r?\n'
        m = re.search(header_pat.encode('latin1'), raw_body)
        if m:
            start_pos = m.end()
            boundary_pos = raw_body.find(b"\r\n------", start_pos)
            if boundary_pos != -1:
                file_bytes = raw_body[start_pos:boundary_pos]
                raw_file_obj = (io.BytesIO(file_bytes), ffilename)

print("Parsed fields:", parsed_fields)
print("Parsed file:", raw_file_obj[1], "size:", len(raw_file_obj[0].getvalue()))
assert parsed_fields["subject"] == "rose deases"
assert parsed_fields["crop_name"] == "rose"
assert parsed_fields["message"] == "hhhhhhhhhhhhhhhhh"
assert raw_file_obj[1] == "Screenshot 2026-10-29 110359.png"
assert raw_file_obj[0].getvalue() == b"FAKE_PNG_BYTES_HERE"
print("SUCCESS: Raw multipart parser extracted fields and file bytes flawlessly!")
