(() => {
  const dialog = document.getElementById("consent-dialog");
  const allowButton = document.getElementById("btn-dialog-allow");
  const notNowButton = document.getElementById("btn-dialog-not-now");
  const status = document.getElementById("location-status");
  const params = new URLSearchParams(window.location.search);
  const sessionId = params.get("session");
  const shareToken = params.get("share");
  let requestStarted = false;

  function useImageFallback(image) {
    const fallbackUrl = image.dataset.fallback;
    if (!fallbackUrl || image.dataset.fallbackAttempted === "true") {
      return;
    }
    image.dataset.fallbackAttempted = "true";
    image.src = fallbackUrl;
  }

  document.querySelectorAll("img[data-fallback]").forEach((image) => {
    image.addEventListener("error", () => useImageFallback(image), { once: true });
    if (image.complete && image.naturalWidth === 0) {
      useImageFallback(image);
    }
  });

  function setStatus(message, kind) {
    status.textContent = message;
    status.className = "location-status" + (kind ? " " + kind : "");
  }

  function closeDialog() {
    if (typeof dialog.close === "function" && dialog.open) {
      dialog.close();
    } else {
      dialog.removeAttribute("open");
    }
  }

  function reportLocationError(error) {
    if (error.code === error.PERMISSION_DENIED) {
      setStatus("Browser location permission was denied. No location was sent.", "error");
    } else if (error.code === error.POSITION_UNAVAILABLE) {
      setStatus("The browser could not determine a location. Nothing was sent.", "error");
    } else if (error.code === error.TIMEOUT) {
      setStatus("The location request timed out. Nothing was sent.", "error");
    } else {
      setStatus("The browser could not provide a location. Nothing was sent.", "error");
    }
  }

  async function sendLocation(position) {
    const payload = {
      session_id: sessionId,
      share_token: shareToken,
      latitude: position.coords.latitude,
      longitude: position.coords.longitude,
      accuracy: position.coords.accuracy,
      consent: true,
      share_confirmed: true,
    };

    try {
      const response = await fetch("/api/submit", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "ngrok-skip-browser-warning": "1",
        },
        body: JSON.stringify(payload),
      });

      let responseBody;
      try {
        responseBody = await response.json();
      } catch {
        throw new Error("The demo server returned an invalid response.");
      }

      if (!response.ok) {
        throw new Error(responseBody.error || "The demo server rejected the submission.");
      }

      setStatus("One location was shared with the Kali demo.", "success");
    } catch (error) {
      setStatus(
        error instanceof Error ? error.message : "The location could not be sent.",
        "error"
      );
    }
  }

  function requestLocationOnce() {
    if (requestStarted) {
      return;
    }
    requestStarted = true;
    allowButton.disabled = true;
    notNowButton.disabled = true;
    closeDialog();

    if (!window.isSecureContext || !navigator.geolocation) {
      setStatus("This browser cannot provide location on this connection. Nothing was sent.", "error");
      return;
    }

    setStatus("Waiting for your browser's location permission...");
    try {
      navigator.geolocation.getCurrentPosition(
        (position) => {
          void sendLocation(position);
        },
        reportLocationError,
        { enableHighAccuracy: true, timeout: 10000, maximumAge: 0 }
      );
    } catch {
      setStatus("The browser could not start a location request. Nothing was sent.", "error");
    }
  }

  if (!sessionId || !shareToken) {
    setStatus("No active Kali session link. No location was requested or sent.");
    return;
  }

  setStatus("No location has been requested.");
  if (typeof dialog.showModal === "function") {
    dialog.showModal();
  } else {
    dialog.setAttribute("open", "");
  }

  allowButton.addEventListener("click", requestLocationOnce);
  notNowButton.addEventListener("click", () => {
    if (requestStarted) {
      return;
    }
    requestStarted = true;
    closeDialog();
    setStatus("You chose not to share. No location was requested or sent.");
  });
  dialog.addEventListener("cancel", (event) => {
    event.preventDefault();
    notNowButton.click();
  });
})();
