(() => {
  const btnGetLocation = document.getElementById("btn-get-location");
  const btnSimulate = document.getElementById("btn-simulate");
  const consentDialog = document.getElementById("consent-dialog");
  const btnDialogAllow = document.getElementById("btn-dialog-allow");
  const btnDialogSimulate = document.getElementById("btn-dialog-simulate");
  const btnDialogClose = document.getElementById("btn-dialog-close");
  const statusBox = document.getElementById("status-box");
  const resultPanel = document.getElementById("result-panel");
  const actionButtons = [btnGetLocation, btnSimulate];

  let requestInProgress = false;

  function setStatus(message, level) {
    statusBox.textContent = message;
    statusBox.className = "status-box " + level;
  }

  function setButtonsDisabled(disabled) {
    actionButtons.forEach((button) => {
      button.disabled = disabled;
    });
  }

  function closeConsentDialog() {
    if (typeof consentDialog.close === "function" && consentDialog.open) {
      consentDialog.close();
    } else {
      consentDialog.removeAttribute("open");
    }
  }

  async function submitLocation(latitude, longitude, accuracy, simulated) {
    setStatus("[*] Sending your one-time location...", "info");

    try {
      const response = await fetch("/api/submit", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          session_id: window.HWS_SESSION_ID,
          latitude: Number(latitude),
          longitude: Number(longitude),
          accuracy: Number(accuracy),
          consent: true,
          simulated: simulated
        })
      });
      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.error || "Location submission was rejected.");
      }

      setStatus("[+] Your location was shared successfully.", "success");
      resultPanel.classList.remove("hidden");
    } catch (error) {
      const message = error && error.message
        ? error.message
        : "Network error while submitting location.";
      setStatus("[-] " + message, "error");
      requestInProgress = false;
      setButtonsDisabled(false);
    }
  }

  function requestLocation() {
    if (requestInProgress) {
      return;
    }
    if (!navigator.geolocation) {
      setStatus("[-] Geolocation is unavailable in this browser.", "error");
      return;
    }

    requestInProgress = true;
    setButtonsDisabled(true);
    setStatus("[*] Waiting for the browser's location permission...", "info");
    navigator.geolocation.getCurrentPosition(
      (position) => {
        submitLocation(
          position.coords.latitude,
          position.coords.longitude,
          position.coords.accuracy,
          false
        );
      },
      (error) => {
        if (error.code === error.PERMISSION_DENIED) {
          setStatus("[!] Location permission was denied. No real location was sent.", "warn");
        } else if (error.code === error.POSITION_UNAVAILABLE) {
          setStatus("[-] Location information is unavailable.", "error");
        } else if (error.code === error.TIMEOUT) {
          setStatus("[!] The location request timed out.", "warn");
        } else {
          setStatus("[-] Unable to retrieve location.", "error");
        }
        requestInProgress = false;
        setButtonsDisabled(false);
      },
      { enableHighAccuracy: true, timeout: 10000, maximumAge: 0 }
    );
  }

  function shareSimulatedLocation() {
    if (requestInProgress) {
      return;
    }

    requestInProgress = true;
    setButtonsDisabled(true);
    submitLocation(37.7749, -122.4194, 15.0, true);
  }

  if (typeof consentDialog.showModal === "function") {
    consentDialog.showModal();
  } else {
    consentDialog.setAttribute("open", "");
  }

  btnDialogAllow.addEventListener("click", () => {
    closeConsentDialog();
    requestLocation();
  });
  btnDialogSimulate.addEventListener("click", () => {
    closeConsentDialog();
    shareSimulatedLocation();
  });
  btnDialogClose.addEventListener("click", () => {
    closeConsentDialog();
    setStatus("[*] No location was shared. You can choose an option below when ready.", "info");
  });
  consentDialog.addEventListener("click", (event) => {
    if (event.target === consentDialog) {
      closeConsentDialog();
    }
  });

  btnGetLocation.addEventListener("click", requestLocation);
  btnSimulate.addEventListener("click", shareSimulatedLocation);
})();
