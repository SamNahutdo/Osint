(() => {
  const consentCheck = document.getElementById("consent-check");
  const btnGetLocation = document.getElementById("btn-get-location");
  const btnSimulate = document.getElementById("btn-simulate");
  const btnSubmit = document.getElementById("btn-submit");
  const statusBox = document.getElementById("status-box");
  const previewPanel = document.getElementById("preview-panel");
  const resultPanel = document.getElementById("result-panel");

  const prevLat = document.getElementById("prev-lat");
  const prevLon = document.getElementById("prev-lon");
  const prevAcc = document.getElementById("prev-acc");
  const prevSrc = document.getElementById("prev-src");

  let pendingPayload = null;

  function setStatus(message, level) {
    statusBox.textContent = message;
    statusBox.className = "status-box " + level;
  }

  function showPreview(lat, lon, accuracy, source) {
    pendingPayload = {
      session_id: window.HWS_SESSION_ID,
      latitude: Number(lat),
      longitude: Number(lon),
      accuracy: Number(accuracy),
      consent: true,
      simulated: source === "simulated"
    };

    prevLat.textContent = pendingPayload.latitude.toFixed(6);
    prevLon.textContent = pendingPayload.longitude.toFixed(6);
    prevAcc.textContent = pendingPayload.accuracy.toFixed(1) + " m";
    prevSrc.textContent = source === "simulated" ? "Simulated" : "Browser Geolocation API";
    previewPanel.classList.remove("hidden");
    resultPanel.classList.add("hidden");
  }

  consentCheck.addEventListener("change", () => {
    const enabled = consentCheck.checked;
    btnGetLocation.disabled = !enabled;
    btnSimulate.disabled = !enabled;
    if (enabled) {
      setStatus("[*] Consent acknowledged. Choose a preview method.", "info");
    } else {
      previewPanel.classList.add("hidden");
      pendingPayload = null;
      setStatus("[*] Check the consent box above to enable location preview.", "info");
    }
  });

  btnGetLocation.addEventListener("click", () => {
    if (!navigator.geolocation) {
      setStatus("[-] Geolocation API is unavailable in this browser. You may use simulated coordinates.", "error");
      return;
    }

    setStatus("[*] Requesting one-time location from browser...", "info");
    navigator.geolocation.getCurrentPosition(
      (pos) => {
        showPreview(pos.coords.latitude, pos.coords.longitude, pos.coords.accuracy, "browser");
        setStatus("[+] Location preview ready. Review and confirm below.", "success");
      },
      (err) => {
        if (err.code === err.PERMISSION_DENIED) {
          setStatus("[!] Location permission was denied by the user.", "warn");
        } else if (err.code === err.POSITION_UNAVAILABLE) {
          setStatus("[-] Location information is unavailable.", "error");
        } else if (err.code === err.TIMEOUT) {
          setStatus("[!] Location request timed out.", "warn");
        } else {
          setStatus("[-] Unable to retrieve location.", "error");
        }
      },
      { enableHighAccuracy: true, timeout: 10000, maximumAge: 0 }
    );
  });

  btnSimulate.addEventListener("click", () => {
    // Controlled educational simulation coordinates (e.g. San Francisco)
    showPreview(37.7749, -122.4194, 15.0, "simulated");
    setStatus("[+] Simulated coordinates loaded for preview.", "success");
  });

  btnSubmit.addEventListener("click", async () => {
    if (!pendingPayload || !consentCheck.checked) {
      setStatus("[-] Explicit consent and a location preview are required.", "error");
      return;
    }

    btnSubmit.disabled = true;
    setStatus("[*] Submitting authorized location...", "info");

    try {
      const response = await fetch("/api/submit", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(pendingPayload)
      });
      const data = await response.json();
      if (!response.ok) {
        setStatus("[-] " + (data.error || "Submission rejected."), "error");
        btnSubmit.disabled = false;
        return;
      }

      setStatus("[+] Authorized location recorded successfully.", "success");
      previewPanel.classList.add("hidden");
      resultPanel.classList.remove("hidden");
    } catch (err) {
      setStatus("[-] Network error while submitting location.", "error");
      btnSubmit.disabled = false;
    }
  });
})();
