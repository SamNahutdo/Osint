(() => {
  const dialog = document.getElementById("consent-dialog");
  const btnDialogAllow = document.getElementById("btn-dialog-allow");
  const btnDialogNotNow = document.getElementById("btn-dialog-not-now");
  const btnRequest = document.getElementById("btn-request");
  const btnSample = document.getElementById("btn-sample");
  const status = document.getElementById("status");
  const result = document.getElementById("location-result");
  const latitude = document.getElementById("latitude");
  const longitude = document.getElementById("longitude");
  const accuracy = document.getElementById("accuracy");
  const source = document.getElementById("source");
  const buttons = [btnDialogAllow, btnRequest, btnSample];

  let requestInProgress = false;

  function setStatus(message, kind) {
    status.textContent = message;
    status.className = "status" + (kind ? " " + kind : "");
  }

  function setButtonsDisabled(disabled) {
    buttons.forEach((button) => {
      button.disabled = disabled;
    });
  }

  function showResult(coords, label) {
    latitude.textContent = Number(coords.latitude).toFixed(6);
    longitude.textContent = Number(coords.longitude).toFixed(6);
    accuracy.textContent = Math.round(Number(coords.accuracy)) + " m";
    source.textContent = label;
    result.hidden = false;
    setStatus("The location is displayed in this browser only; it was not uploaded.", "success");
    requestInProgress = false;
    setButtonsDisabled(false);
  }

  function requestLocation() {
    if (requestInProgress) {
      return;
    }
    if (!navigator.geolocation) {
      setStatus("This browser does not support geolocation.", "error");
      return;
    }

    requestInProgress = true;
    setButtonsDisabled(true);
    setStatus("Waiting for your browser's location permission...", "");

    navigator.geolocation.getCurrentPosition(
      (position) => showResult(position.coords, "Browser location"),
      (error) => {
        if (error.code === error.PERMISSION_DENIED) {
          setStatus("Permission was denied. No real location was displayed or uploaded.", "error");
        } else if (error.code === error.POSITION_UNAVAILABLE) {
          setStatus("The browser could not determine a location.", "error");
        } else if (error.code === error.TIMEOUT) {
          setStatus("The location request timed out. You can try again.", "error");
        } else {
          setStatus("The browser could not provide a location.", "error");
        }
        requestInProgress = false;
        setButtonsDisabled(false);
      },
      { enableHighAccuracy: true, timeout: 10000, maximumAge: 0 }
    );
  }

  function showSample() {
    if (requestInProgress) {
      return;
    }
    showResult(
      { latitude: 37.7749, longitude: -122.4194, accuracy: 15 },
      "Simulated sample"
    );
  }

  function closeDialog() {
    if (typeof dialog.close === "function" && dialog.open) {
      dialog.close();
    } else {
      dialog.removeAttribute("open");
    }
  }

  if (typeof dialog.showModal === "function") {
    dialog.showModal();
  } else {
    dialog.setAttribute("open", "");
  }

  btnDialogAllow.addEventListener("click", () => {
    closeDialog();
    requestLocation();
  });
  btnDialogNotNow.addEventListener("click", () => {
    closeDialog();
    setStatus("No location was requested. You can start the demo below whenever you're ready.", "");
  });
  btnRequest.addEventListener("click", requestLocation);
  btnSample.addEventListener("click", showSample);
})();
