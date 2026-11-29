import sys

def patch():
    path = "smart-agriculture/backend/management.py"
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()

    old_snippet = """    if module == "personal_advisory":
        module = "advisory\""""

    new_snippet = """    if module == "personal_advisory":
        module = "advisory"
    elif module in ("community_forum", "community_farmer_forum"):
        module = "community_farmer\""""

    c_norm = content.replace("\r\n", "\n")
    old_norm = old_snippet.replace("\r\n", "\n")
    new_norm = new_snippet.replace("\r\n", "\n")

    count = c_norm.count(old_norm)
    print(f"Found {count} occurrences of personal_advisory mapping.")
    if count == 6:
        c_norm = c_norm.replace(old_norm, new_norm)
        with open(path, "w", encoding="utf-8") as f:
            f.write(c_norm)
        print("Updated all 6 occurrences in backend/management.py")
    else:
        print("FAILED: Unexpected occurrence count.")
        sys.exit(1)

if __name__ == "__main__":
    patch()
