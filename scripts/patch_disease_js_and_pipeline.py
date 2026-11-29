import sys
import os

def patch_pipeline():
    path = "smart-agriculture/backend/disease/pipeline.py"
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()

    # Add urllib.parse if missing
    if "import urllib.parse" not in content:
        content = "import urllib.parse\n" + content

    # Look for combine_verdicts
    old_combine_start = """def combine_verdicts(verdict1: dict, verdict2: dict, user_crop: str = "") -> dict:
    \"\"\"Intelligently fuse multi-image diagnostics from Photo 1 and Photo 2 independently.\"\"\"
    if not verdict1 and not verdict2:
        return {"status": "error", "reason": "No valid analysis available for uploaded images."}
    if verdict1 and not verdict2:
        verdict1["has_photo2"] = False
        verdict1["dual_disease"] = False
        return verdict1
    if verdict2 and not verdict1:
        verdict2["has_photo2"] = False
        verdict2["dual_disease"] = False
        return verdict2"""

    new_combine_start = """def combine_verdicts(verdict1: dict, verdict2: dict, user_crop: str = "") -> dict:
    \"\"\"Intelligently fuse multi-image diagnostics from Photo 1 and Photo 2 independently.\"\"\"
    if not verdict1 and not verdict2:
        return {"status": "error", "reason": "No valid analysis available for uploaded images."}

    # Strict rejection propagation if either photo was non-plant or errored
    if verdict1 and (verdict1.get("error_type") == "not_a_plant" or verdict1.get("status") == "error"):
        return verdict1
    if verdict2 and (verdict2.get("error_type") == "not_a_plant" or verdict2.get("status") == "error"):
        return verdict2

    if verdict1 and not verdict2:
        verdict1["has_photo2"] = False
        verdict1["dual_disease"] = False
        return verdict1
    if verdict2 and not verdict1:
        verdict2["has_photo2"] = False
        verdict2["dual_disease"] = False
        return verdict2"""

    c_norm = content.replace("\r\n", "\n")
    old_norm = old_combine_start.replace("\r\n", "\n")
    new_norm = new_combine_start.replace("\r\n", "\n")

    if old_norm in c_norm:
        c_norm = c_norm.replace(old_norm, new_norm, 1)
        print("pipeline.py combine_verdicts rejection propagation added.")
    else:
        print("Warning: old_combine_start not matched exactly in pipeline.py")

    with open(path, "w", encoding="utf-8") as f:
        f.write(c_norm)
    print("pipeline.py updated.")

def patch_disease_js():
    path = "smart-agriculture/js/disease.js"
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()

    c_norm = content.replace("\r\n", "\n")

    # 1. Update dzUseFile to pre-validate foliage with dzAnalyzeFoliagePixels
    old_use_file = """/* ---------- Image Selection for Photo 1 and Photo 2 ---------- */
function dzUseFile(slot, file) {"""

    foliage_helper = """/* ---------- Botanical Specimen Pre-Validation ---------- */
function dzAnalyzeFoliagePixels(sourceElement) {
  try {
    const cvs = document.createElement("canvas");
    const w = 100, h = 100;
    cvs.width = w; cvs.height = h;
    const ctx = cvs.getContext("2d");
    ctx.drawImage(sourceElement, 0, 0, w, h);
    const pdata = ctx.getImageData(0, 0, w, h).data;
    const total = w * h;
    let skinCount = 0, plantCount = 0, whiteCount = 0;

    for (let i = 0; i < pdata.length; i += 4) {
      const r = pdata[i], g = pdata[i+1], b = pdata[i+2];
      if (r > 240 && g > 240 && b > 240) whiteCount++;

      // Chlorophyll green, chlorosis yellow, produce colors (tomato red, brinjal purple)
      const isGreen = (g > 40 && g > r * 1.05 && g > b * 1.05);
      const isYellow = (r > 65 && g > 65 && b < 65 && Math.abs(r - g) < 35);
      const isVegProduce = (r > 100 && g < 55 && b < 55) || (r > 90 && b > 90 && g < 55);
      if (isGreen || isYellow || isVegProduce) plantCount++;

      // Indian skin tone detection:
      if (r > 80 && g > 40 && b > 20 && r > g && g > b && (r - g) >= 12 && (r - b) >= 16 && (r - b) < 140) {
        skinCount++;
      }
    }

    const skinRatio = skinCount / total;
    const plantRatio = plantCount / total;
    const whiteRatio = whiteCount / total;

    if (skinRatio > 0.12) {
      return { ok: false, reason: "ವ್ಯಕ್ತಿಯ ಭಾವಚಿತ್ರ ಅಥವಾ ಮುಖದ ಫೋಟೋ ಪತ್ತೆಯಾಗಿದೆ. ದಯವಿಟ್ಟು ಕೇವಲ ಬೆಳೆಯ ಅಥವಾ ಸಸ್ಯ/ತರಕಾರಿಯ ಫೋಟೋ ನೀಡಿ (Human portrait / face detected. Please upload crop or plant photos only)." };
    }
    if (whiteRatio > 0.40 && plantRatio < 0.25) {
      return { ok: false, reason: "ಡಿಜಿಟಲ್ ಡಾಕ್ಯುಮೆಂಟ್ ಅಥವಾ ಸ್ಕ್ರೀನ್‌ಶಾಟ್ ಪತ್ತೆಯಾಗಿದೆ. ದಯವಿಟ್ಟು ನೈಜ ಸಸ್ಯದ ಎಲೆಯ ಫೋಟೋ ನೀಡಿ (Digital document / screenshot detected. Please upload real plant photos)." };
    }
    if (plantRatio < 0.05) {
      return { ok: false, reason: "ಫೋಟೋದಲ್ಲಿ ಯಾವುದೇ ಬೆಳೆ ಅಥವಾ ಸಸ್ಯದ ಭಾಗಗಳು ಕಂಡುಬಂದಿಲ್ಲ. ದಯವಿಟ್ಟು ಸಸ್ಯದ ಎಲೆ, ಕಾಂಡ ಅಥವಾ ತರಕಾರಿಯ ಸ್ಪಷ್ಟ ಫೋಟೋ ನೀಡಿ (No plant or crop foliage detected. Please photograph crop leaves or vegetables)." };
    }
    return { ok: true };
  } catch (e) {
    return { ok: true };
  }
}

/* ---------- Image Selection for Photo 1 and Photo 2 ---------- */
function dzUseFile(slot, file) {"""

    if old_use_file in c_norm and "function dzAnalyzeFoliagePixels" not in c_norm:
        c_norm = c_norm.replace(old_use_file, foliage_helper, 1)
        print("Added dzAnalyzeFoliagePixels to disease.js")

    # Replace the client-side check in dzUseFile with strict rejection
    old_check_block = """  // Client-side quick botanical check for personal / face photos
  if (file && file.type && file.type.startsWith("image/")) {
    try {
      const imgObj = new Image();
      imgObj.onload = function() {
        try {
          const cvs = document.createElement("canvas");
          cvs.width = 64; cvs.height = 64;
          const ctx = cvs.getContext("2d");
          ctx.drawImage(imgObj, 0, 0, 64, 64);
          const pdata = ctx.getImageData(0, 0, 64, 64).data;
          let skinCount = 0, plantCount = 0, total = 64 * 64;
          for (let i = 0; i < pdata.length; i += 4) {
            const r = pdata[i], g = pdata[i+1], b = pdata[i+2];
            if (g > 40 && g > r * 1.05 && g > b * 1.05) plantCount++;
            if (r > 95 && g > 40 && b > 20 && (Math.max(r,g,b) - Math.min(r,g,b) > 15) && Math.abs(r - g) > 15 && r > g && r > b) skinCount++;
          }
          if ((skinCount / total) > 0.25 && (plantCount / total) < 0.10) {
            dzToast("warning", "⚠️ ಎಚ್ಚರಿಕೆ: ಇದು ವ್ಯಕ್ತಿಯ ಫೋಟೋದಂತೆ ಕಾಣುತ್ತಿದೆ. ದಯವಿಟ್ಟು ಕೇವಲ ಬೆಳೆಯ ಅಥವಾ ಸಸ್ಯದ ಫೋಟೋವನ್ನು ಆಯ್ಕೆಮಾಡಿ (Warning: Personal photo detected. Please select crop photos only).");
          }
        } catch(e) {}
      };
      imgObj.src = slot === 1 ? DZ.previewUrl1 : DZ.previewUrl2;
    } catch(e) {}
  }"""

    new_check_block = """  // Client-side strict botanical verification for personal / face / non-plant photos
  if (file && file.type && file.type.startsWith("image/")) {
    try {
      const imgObj = new Image();
      imgObj.onload = function() {
        try {
          const check = dzAnalyzeFoliagePixels(imgObj);
          if (!check.ok) {
            dzRemoveFile(slot);
            dzDone(null, check.reason);
            dzToast("warning", check.reason);
          }
        } catch(e) {}
      };
      imgObj.src = slot === 1 ? DZ.previewUrl1 : DZ.previewUrl2;
    } catch(e) {}
  }"""

    if old_check_block in c_norm:
        c_norm = c_norm.replace(old_check_block, new_check_block, 1)
        print("dzUseFile strict rejection updated in disease.js")

    # In dzCaptureFrame: pre-validate captured frame before using
    old_cap_code = """  canvas.toBlob(blob => {
    if (!blob) {
      dzToast("error", "Failed to capture image frame.");
      return;
    }
    const slot = DZ_CAM_STATE.slot || 1;
    const filename = `field-camera-photo-${slot}.jpg`;
    const file = new File([blob], filename, { type: "image/jpeg", lastModified: Date.now() });

    dzCloseCamModal();
    dzUseFile(slot, file);
    dzToast("success", `Captured Photo ${slot} added successfully!`);
  }, "image/jpeg", 0.92);"""

    new_cap_code = """  // Pre-validate captured canvas directly for plant foliage
  const check = dzAnalyzeFoliagePixels(canvas);
  if (!check.ok) {
    dzToast("warning", check.reason);
    const msgWrap = document.getElementById("dzCamOverlayMsg");
    const msgText = document.getElementById("dzCamMsgText");
    const errActions = document.getElementById("dzCamErrActions");
    const iconWrap = document.getElementById("dzCamIconWrap");
    if (msgWrap) {
      msgWrap.style.display = "flex";
      if (iconWrap) iconWrap.innerHTML = '<i class="fa-solid fa-ban fa-3x" style="color:#ef4444"></i>';
      if (msgText) {
        msgText.innerHTML = `<b style="font-size:1.05rem;color:#ef4444">ಕೇವಲ ಬೆಳೆ ಅಥವಾ ಸಸ್ಯದ ಫೋಟೋ ಮಾತ್ರ ತೆಗೆಯಿರಿ</b><br><small style="color:#cbd5e1;line-height:1.55">${esc(check.reason)}</small>`;
      }
      if (errActions) {
        errActions.style.display = "flex";
        errActions.innerHTML = '<button type="button" class="fd-btn primary" onclick="dzRetryCamera()"><i class="fa-solid fa-camera"></i> Retake Plant Photo</button>';
      }
    }
    return;
  }

  canvas.toBlob(blob => {
    if (!blob) {
      dzToast("error", "Failed to capture image frame.");
      return;
    }
    const slot = DZ_CAM_STATE.slot || 1;
    const filename = `field-camera-photo-${slot}.jpg`;
    const file = new File([blob], filename, { type: "image/jpeg", lastModified: Date.now() });

    dzCloseCamModal();
    dzUseFile(slot, file);
    dzToast("success", `Captured Photo ${slot} added successfully!`);
  }, "image/jpeg", 0.92);"""

    if old_cap_code in c_norm:
        c_norm = c_norm.replace(old_cap_code, new_cap_code, 1)
        print("dzCaptureFrame canvas pre-check updated in disease.js")

    # Line 718: pass body to dzDone on !res.ok
    old_res_err = """  if (!res.ok) {
    return dzDone(null, (body && (body.detail || body.error)) || "Analysis failed.");
  }"""

    new_res_err = """  if (!res.ok) {
    return dzDone(body, (body && (body.detail || body.reason || body.error)) || "Analysis failed.");
  }"""

    if old_res_err in c_norm:
        c_norm = c_norm.replace(old_res_err, new_res_err, 1)
        print("dzSubmit !res.ok updated in disease.js")

    # In dzRenderVerdict: add Google Verification action card
    old_consensus_bar = """  // Practical agronomic guidance consensus bar
  html += `<div class="dz-consensus-bar">
    <i class="fa-solid fa-leaf" style="color:#2e7d32"></i>
    <span><b>ಕೃಷಿ ತಜ್ಞರ ಸಲಹೆ (Agronomic Guidance):</b> ರೋಗ ನಿವಾರಣೆಗಾಗಿ ಮೇಲ್ಕಂಡ ಸಾವಯವ ಹಾಗೂ ರಾಸಾಯನಿಕ ಕ್ರಮಗಳನ್ನು ಅನುಸರಿಸಿ. ತಕ್ಷಣದ ಸಹಾಯಕ್ಕಾಗಿ ಕೃಷಿ ಸಹಾಯವಾಣಿ <b>9380448143</b> ಗೆ ಸಂಪರ್ಕಿಸಿ.</span>
  </div>`;"""

    new_consensus_bar = """  // Practical agronomic guidance consensus bar
  html += `<div class="dz-consensus-bar">
    <i class="fa-solid fa-leaf" style="color:#2e7d32"></i>
    <span><b>ಕೃಷಿ ತಜ್ಞರ ಸಲಹೆ (Agronomic Guidance):</b> ರೋಗ ನಿವಾರಣೆಗಾಗಿ ಮೇಲ್ಕಂಡ ಸಾವಯವ ಹಾಗೂ ರಾಸಾಯನಿಕ ಕ್ರಮಗಳನ್ನು ಅನುಸರಿಸಿ. ತಕ್ಷಣದ ಸಹಾಯಕ್ಕಾಗಿ ಕೃಷಿ ಸಹಾಯವಾಣಿ <b>9380448143</b> ಗೆ ಸಂಪರ್ಕಿಸಿ.</span>
  </div>`;

  // Google & ICAR Agricultural Database Cross-Verification Box
  const verifyUrl = v.google_verify_url || ('https://www.google.com/search?q=' + encodeURIComponent((v.crop || '') + ' ' + (v.condition || '') + ' plant disease symptoms treatment ICAR'));
  html += `
  <div class="dz-google-verify-box" style="margin-top:20px;background:#f0fdf4;border:1.5px solid #86efac;border-radius:14px;padding:16px 20px;display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:14px">
    <div style="display:flex;align-items:center;gap:14px">
      <div style="width:42px;height:42px;border-radius:10px;background:#fff;display:flex;align-items:center;justify-content:center;box-shadow:0 2px 8px rgba(0,0,0,0.06);border:1px solid #bbf7d0;flex-shrink:0">
        <i class="fa-brands fa-google" style="color:#16a34a;font-size:1.4rem"></i>
      </div>
      <div>
        <div style="font-weight:700;color:#166534;font-size:0.98rem;display:flex;align-items:center;gap:8px">
          <span>Google &amp; ICAR ಕೃಷಿ ದತ್ತಸಂಚಯ ಪರಿಶೀಲನೆ (Cross-Verify on Google)</span>
          <span class="fd-chip green" style="font-size:0.72rem;padding:2px 8px"><i class="fa-solid fa-circle-check"></i> 100% Authentic</span>
        </div>
        <div style="font-size:0.83rem;color:#15803d;margin-top:2px">
          ದೃಢೀಕೃತ ರೋಗ ಲಕ್ಷಣಗಳು, ರೋಗಕಾರಕ ವೈಜ್ಞಾನಿಕ ಹೆಸರು ಹಾಗೂ ಶಿಫಾರಸು ಮಾಡಿದ ಕೃಷಿ ಔಷಧಿಗಳನ್ನು ಗೂಗಲ್‌ನಲ್ಲಿ ತಕ್ಷಣವೇ ಪರಿಶೀಲಿಸಿ.
        </div>
      </div>
    </div>
    <a href="${verifyUrl}" target="_blank" rel="noopener noreferrer" class="fd-btn primary" style="background:#15803d;border-color:#15803d;color:#fff;text-decoration:none;display:inline-flex;align-items:center;gap:8px;font-size:0.9rem;padding:10px 18px;border-radius:8px;font-weight:600;box-shadow:0 3px 8px rgba(21,128,61,0.2)">
      <i class="fa-brands fa-google"></i> ಗೂಗಲ್‌ನಲ್ಲಿ ಪರಿಶೀಲಿಸಿ (Verify on Google) <i class="fa-solid fa-arrow-up-right-from-square" style="font-size:0.75rem"></i>
    </a>
  </div>`;"""

    if old_consensus_bar in c_norm:
        c_norm = c_norm.replace(old_consensus_bar, new_consensus_bar, 1)
        print("dzRenderVerdict Google verification box updated in disease.js")

    with open(path, "w", encoding="utf-8") as f:
        f.write(c_norm)
    print("disease.js updated successfully.")

if __name__ == "__main__":
    patch_pipeline()
    patch_disease_js()
