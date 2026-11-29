/* ============================================
   SMART AGRICULTURE - Auth (connects to Python
   Flask backend API). All credentials are stored
   & verified in the central database (hashed).
   ============================================ */

/* ---------- UI helpers ---------- */
function showAlert(type, message) {
  const box = document.getElementById("alertBox");
  if (!box) return;
  box.className = "alert " + type;
  box.innerHTML = (type === "error" ? '<i class="fa-solid fa-circle-exclamation"></i> ' : '<i class="fa-solid fa-circle-check"></i> ') + message;
}
function clearAlert() {
  const box = document.getElementById("alertBox");
  if (box) { box.className = "alert"; box.innerHTML = ""; }
}
function markInvalid(groupId, invalid, customMsg) {
  const g = document.getElementById(groupId);
  if (!g) return;
  g.classList.toggle("invalid", !!invalid);
  if (customMsg) {
    const err = g.querySelector(".error-msg");
    if (err) err.textContent = customMsg;
  }
}

function setupPasswordToggle(inputSelector, toggleSelector) {
  const toggle = document.querySelector(toggleSelector);
  const pass = document.querySelector(inputSelector);
  if (!toggle || !pass) return;
  toggle.addEventListener("click", () => {
    const show = pass.type === "password";
    pass.type = show ? "text" : "password";
    toggle.className = "fa-solid " + (show ? "fa-eye-slash" : "fa-eye") + " toggle-pass";
  });
}

function togglePassword() {
  setupPasswordToggle("#password", "#togglePass");
  setupPasswordToggle("#confirmPassword", "#toggleConfirmPass");
}

/* ---------- Validation (client-side; backend re-validates) ---------- */
const isEmail = v => /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v);
const isPhone = v => /^[6-9]\d{9}$/.test(v);

// Farmer strict validation helpers
const FARMER_SPECIAL_CHARS = /[!@#$%^&*()_+\-=\[\]{};':"\\|,.<>\/?~`]/;

function validateFarmerPhone(phone) {
  if (!phone || phone.trim() === "") {
    return { ok: false, msg: "Mobile number is required" };
  }
  if (/[^\d]/.test(phone)) {
    return { ok: false, msg: "Phone number must contain digits only (0–9), no letters or symbols" };
  }
  if (phone.length < 10) {
    return { ok: false, msg: `Mobile number must be exactly 10 digits (${phone.length}/10 entered)` };
  }
  if (phone.length > 10) {
    return { ok: false, msg: "Mobile number must be exactly 10 digits" };
  }
  return { ok: true, msg: "" };
}

function validateFarmerPassword(pass) {
  if (!pass || pass.length === 0) {
    return { ok: false, msg: "Password is required" };
  }
  if (pass.length < 6) {
    return { ok: false, msg: `Password must be at least 6 characters (${pass.length}/6)` };
  }
  if (pass.length > 20) {
    return { ok: false, msg: `Password cannot exceed 20 characters (${pass.length}/20)` };
  }
  if (!/[A-Z]/.test(pass)) {
    return { ok: false, msg: "Password must include at least one uppercase letter (A–Z)" };
  }
  if (!/[a-z]/.test(pass)) {
    return { ok: false, msg: "Password must include at least one lowercase letter (a–z)" };
  }
  if (!/\d/.test(pass)) {
    return { ok: false, msg: "Password must include at least one number (0–9)" };
  }
  if (!FARMER_SPECIAL_CHARS.test(pass)) {
    return { ok: false, msg: "Password must include at least one special character (!@#$%^&*...)" };
  }
  return { ok: true, msg: "" };
}

function validateLogin(email, pass) {
  let ok = true;
  const idOk = isEmail(email) || isPhone(email) || /^[a-z0-9_.-]{3,}$/i.test(email);
  markInvalid("group-email", !idOk); if (!idOk) ok = false;
  markInvalid("group-password", pass.length < 6); if (pass.length < 6) ok = false;
  return ok;
}

/* ---------- LOGIN ---------- */
function initLogin(role) {
  togglePassword();
  const form = document.getElementById("loginForm");
  const emailInput = document.getElementById("email");
  const passInput = document.getElementById("password");

  if (role === "farmer") {
    // Real-time typing validation for Farmer Login
    if (emailInput) {
      const validateFarmerLoginIdentifier = () => {
        const val = emailInput.value.trim();
        if (!val) {
          markInvalid("group-email", false);
          return { ok: false, msg: "Please enter your 10-digit mobile number or registered email" };
        }
        if (/^\d+$/.test(val)) {
          if (val.length !== 10) {
            markInvalid("group-email", true, `Phone number must be exactly 10 digits (${val.length}/10 entered)`);
            return { ok: false, msg: `Phone number must be exactly 10 digits (${val.length}/10 entered)` };
          }
          markInvalid("group-email", false);
          return { ok: true, msg: "" };
        }
        if (val.includes("@")) {
          if (!isEmail(val)) {
            markInvalid("group-email", true, "Enter a valid email address (e.g. name@domain.com)");
            return { ok: false, msg: "Enter a valid email address" };
          }
          markInvalid("group-email", false);
          return { ok: true, msg: "" };
        }
        markInvalid("group-email", true, "Enter a valid 10-digit mobile number or email address");
        return { ok: false, msg: "Enter a valid 10-digit mobile number or email address" };
      };

      emailInput.addEventListener("input", () => {
        if (emailInput.value.trim()) validateFarmerLoginIdentifier();
        else markInvalid("group-email", false);
      });
      emailInput.addEventListener("blur", validateFarmerLoginIdentifier);
    }

    if (passInput) {
      const validateFarmerLoginPass = () => {
        const val = passInput.value;
        if (!val) {
          markInvalid("group-password", false);
          return { ok: false, msg: "Password is required" };
        }
        const res = validateFarmerPassword(val);
        markInvalid("group-password", !res.ok, res.msg);
        return res;
      };

      passInput.addEventListener("input", () => {
        if (passInput.value) validateFarmerLoginPass();
        else markInvalid("group-password", false);
      });
      passInput.addEventListener("blur", validateFarmerLoginPass);
    }

    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      clearAlert();

      const rawIdentifier = emailInput.value.trim();
      const pass = passInput.value;
      let ok = true;

      // Validate Identifier
      if (!rawIdentifier) {
        markInvalid("group-email", true, "Please enter your 10-digit mobile number or registered email");
        ok = false;
      } else if (/^\d+$/.test(rawIdentifier)) {
        if (rawIdentifier.length !== 10) {
          markInvalid("group-email", true, `Phone number must be exactly 10 digits (${rawIdentifier.length}/10 entered)`);
          ok = false;
        } else {
          markInvalid("group-email", false);
        }
      } else if (rawIdentifier.includes("@")) {
        if (!isEmail(rawIdentifier)) {
          markInvalid("group-email", true, "Enter a valid email address (e.g. name@domain.com)");
          ok = false;
        } else {
          markInvalid("group-email", false);
        }
      } else {
        markInvalid("group-email", true, "Enter a valid 10-digit mobile number or email address");
        ok = false;
      }

      // Validate Password
      const passRes = validateFarmerPassword(pass);
      markInvalid("group-password", !passRes.ok, passRes.msg);
      if (!passRes.ok) ok = false;

      if (!ok) {
        showAlert("error", "Please fix the highlighted errors below.");
        return;
      }

      const { ok: resOk, data } = await api("/api/login", {
        method: "POST",
        body: JSON.stringify({ role: "farmer", email: rawIdentifier, password: pass })
      });

      if (!resOk) {
        showAlert("error", data.error || "Login failed. Please check credentials.");
        if ((data.error || "").toLowerCase().includes("password")) {
          markInvalid("group-password", true, data.error);
        }
        return;
      }

      saveSession(data.token, data.user);
      showAlert("success", "Welcome back, " + data.user.name + "! Redirecting to dashboard...");
      setTimeout(() => window.location.href = dashboardFor(data.user.role), 1000);
    });

  } else {
    // Preserve default officer / admin login flow unmodified
    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      clearAlert();
      const email = emailInput.value.trim();
      const pass = passInput.value;

      if (!validateLogin(email, pass)) { showAlert("error", "Please fix the highlighted fields."); return; }

      const { ok, data } = await api("/api/login", {
        method: "POST",
        body: JSON.stringify({ role, email, password: pass })
      });

      if (!ok) {
        showAlert("error", data.error || "Login failed. Please try again.");
        if ((data.error || "").toLowerCase().includes("password")) markInvalid("group-password", true);
        return;
      }
      saveSession(data.token, data.user);
      showAlert("success", "Welcome back, " + data.user.name + "! Redirecting...");
      setTimeout(() => window.location.href = dashboardFor(data.user.role), 1000);
    });
  }
}

/* ---------- REGISTER ---------- */
function initRegister() {
  togglePassword();
  let selectedRole = "farmer";
  const locationGroup = document.getElementById("group-location");
  const phoneInput = document.getElementById("phone");
  const passInput = document.getElementById("password");
  const confirmInput = document.getElementById("confirmPassword");

  document.querySelectorAll(".role-option").forEach(opt => {
    opt.addEventListener("click", () => {
      if (opt.dataset.role === "officer") {
        showAlert("error", "Officer/Admin accounts are created ONLY by the Admin. Please contact the System Administrator.");
        return;
      }
      document.querySelectorAll(".role-option").forEach(o => o.classList.remove("active"));
      opt.classList.add("active");
      selectedRole = opt.dataset.role;
      locationGroup.querySelector("input").required = selectedRole === "farmer";
      locationGroup.querySelector("label").innerHTML =
        'Village / District <small style="color:var(--muted)">(' + (selectedRole === "farmer" ? "required for farmers" : "optional") + ")</small>";
      markInvalid("group-location", false);
    });
  });

  // Real-time Phone Validation: strictly 10 digits (0-9), reject non-digits, live error feedback
  if (phoneInput) {
    phoneInput.addEventListener("input", e => {
      const raw = e.target.value;
      const cleaned = raw.replace(/\D/g, "").slice(0, 10);
      if (raw !== cleaned) {
        e.target.value = cleaned;
      }
      if (!cleaned) {
        markInvalid("group-phone", false);
      } else if (cleaned.length < 10) {
        markInvalid("group-phone", true, `Phone number must be exactly 10 digits (${cleaned.length}/10 entered)`);
      } else {
        markInvalid("group-phone", false);
      }
    });

    phoneInput.addEventListener("blur", () => {
      const val = phoneInput.value.trim();
      const res = validateFarmerPhone(val);
      markInvalid("group-phone", !res.ok, res.msg);
    });
  }

  // Real-time Password Validation: 6-20 chars, uppercase, lowercase, number, special char
  if (passInput) {
    passInput.addEventListener("input", () => {
      const val = passInput.value;
      if (!val) {
        markInvalid("group-password", false);
      } else if (selectedRole === "farmer") {
        const res = validateFarmerPassword(val);
        markInvalid("group-password", !res.ok, res.msg);
      } else {
        markInvalid("group-password", val.length < 6, "Password must be at least 6 characters");
      }
      if (confirmInput && confirmInput.value) {
        markInvalid("group-confirm", confirmInput.value !== val, "Passwords do not match");
      }
    });

    passInput.addEventListener("blur", () => {
      const val = passInput.value;
      if (selectedRole === "farmer") {
        const res = validateFarmerPassword(val);
        markInvalid("group-password", !res.ok, res.msg);
      } else {
        markInvalid("group-password", val.length < 6, "Password must be at least 6 characters");
      }
    });
  }

  // Real-time Confirm Password Validation
  if (confirmInput) {
    confirmInput.addEventListener("input", () => {
      const val = confirmInput.value;
      if (!val) {
        markInvalid("group-confirm", false);
      } else if (val !== passInput.value) {
        markInvalid("group-confirm", true, "Passwords do not match");
      } else {
        markInvalid("group-confirm", false);
      }
    });

    confirmInput.addEventListener("blur", () => {
      const val = confirmInput.value;
      if (!val) {
        markInvalid("group-confirm", true, "Please confirm your password");
      } else if (val !== passInput.value) {
        markInvalid("group-confirm", true, "Passwords do not match");
      } else {
        markInvalid("group-confirm", false);
      }
    });
  }

  const form = document.getElementById("registerForm");
  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    clearAlert();

    const name = document.getElementById("fullname").value.trim();
    const phone = phoneInput ? phoneInput.value.trim() : "";
    const email = document.getElementById("email").value.trim();
    const pass = passInput ? passInput.value : "";
    const confirm = confirmInput ? confirmInput.value : "";
    const location = document.getElementById("location").value.trim();
    const terms = document.getElementById("terms").checked;

    let ok = true;
    const nameOk = name.length >= 3;
    markInvalid("group-fullname", !nameOk, "Please enter your full name (at least 3 characters)");
    if (!nameOk) ok = false;

    if (selectedRole === "farmer") {
      const phoneRes = validateFarmerPhone(phone);
      markInvalid("group-phone", !phoneRes.ok, phoneRes.msg);
      if (!phoneRes.ok) ok = false;
    } else {
      const phoneOk = isPhone(phone);
      markInvalid("group-phone", !phoneOk, "Enter a valid 10-digit mobile number");
      if (!phoneOk) ok = false;
    }

    const emailOk = isEmail(email);
    markInvalid("group-email", !emailOk, "Please enter a valid email address");
    if (!emailOk) ok = false;

    if (selectedRole === "farmer") {
      const passRes = validateFarmerPassword(pass);
      markInvalid("group-password", !passRes.ok, passRes.msg);
      if (!passRes.ok) ok = false;
    } else {
      const passOk = pass.length >= 6;
      markInvalid("group-password", !passOk, "Password must be at least 6 characters");
      if (!passOk) ok = false;
    }

    const matchOk = confirm === pass && confirm.length > 0;
    markInvalid("group-confirm", !matchOk, !confirm ? "Please confirm your password" : "Passwords do not match");
    if (!matchOk) ok = false;

    const locOk = selectedRole !== "farmer" || location.length >= 2;
    markInvalid("group-location", !locOk, "Village / District is required for farmers");
    if (!locOk) ok = false;

    document.getElementById("group-terms").style.color = terms ? "" : "var(--error)";
    if (!terms) ok = false;

    if (!ok) {
      showAlert("error", "Please fix the highlighted fields below.");
      return;
    }

    const { ok: resOk, status, data } = await api("/api/register", {
      method: "POST",
      body: JSON.stringify({ role: selectedRole, name, phone, email, password: pass, location, terms: true })
    });

    if (!resOk) {
      if (status === 409) {
        if ((data.error || "").toLowerCase().includes("phone")) {
          markInvalid("group-phone", true, data.error);
        } else {
          markInvalid("group-email", true, data.error);
        }
      }
      showAlert("error", data.error || "Registration failed. Please try again.");
      return;
    }

    showAlert("success", data.message + " Redirecting to login...");
    setTimeout(() => window.location.href = selectedRole + "-login", 1600);
  });
}
