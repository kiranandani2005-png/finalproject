path = r"e:\Major\smart-agriculture\backend\disease\vision_opencv.py"
with open(path, "r", encoding="utf-8") as f:
    text = f.read()

target = '''        note = f"OpenCV Vision: {green_ratio}% green, {yellow_ratio}% chlorosis, {necrotic_ratio}% necrotic spots across {lesion_count} clusters."
        
        return {
            "engine": "opencv",
            "available": True,
            "crop": user_crop or "Crop / Plant",
            "condition": condition,
            "healthy": is_healthy,'''

replacement = '''        if has_mildew:
            symptoms.insert(0, f"White powdery fungal coating on foliage/buds covering {round((mildew_pixels/total_pixels)*100, 1)}% of surface.")
            if is_healthy:
                condition = "Powdery Mildew Coating"
                is_healthy = False

        note = f"OpenCV Vision: {green_ratio}% green, {yellow_ratio}% chlorosis, {necrotic_ratio}% necrotic spots across {lesion_count} clusters."
        
        return {
            "engine": "opencv",
            "available": True,
            "crop": user_crop or "Crop / Plant",
            "condition": condition,
            "healthy": is_healthy,
            "has_mildew": has_mildew,'''

if target in text:
    text = text.replace(target, replacement)
    print("Replaced successfully with CRLF.")
else:
    text_norm = text.replace("\r\n", "\n")
    if target in text_norm:
        text = text_norm.replace(target, replacement)
        print("Replaced with normalized newlines.")
    else:
        print("Failed to find target.")

with open(path, "w", encoding="utf-8") as f:
    f.write(text)
