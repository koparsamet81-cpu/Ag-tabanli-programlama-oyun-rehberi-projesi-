(() => {
  const bosses = [
    { name: "Margit, the Fell Omen", x: 37, y: 45, type: "great" },
    { name: "Godrick the Grafted", x: 39, y: 43, type: "great" },
    { name: "Red Wolf of Radagon", x: 42, y: 47, type: "great" },
    { name: "Rennala, Queen of the Full Moon", x: 43, y: 49, type: "great" },
    { name: "Draconic Tree Sentinel", x: 51, y: 39, type: "great" },
    { name: "Godfrey, First Elden Lord (Golden Shade)", x: 53, y: 31, type: "great" },
    { name: "Morgott, the Omen King", x: 51, y: 34, type: "great" },
    { name: "Fire Giant", x: 65, y: 23, type: "great" },
    { name: "Godskin Duo", x: 92, y: 47, type: "great" },
    { name: "Maliketh, the Black Blade", x: 90, y: 50, type: "great" },
    { name: "Sir Gideon Ofnir, the All-Knowing", x: 53, y: 32, type: "great" },
    { name: "Godfrey, First Elden Lord / Hoarah Loux", x: 52, y: 30, type: "great" },
    { name: "Radagon of the Golden Order", x: 54, y: 30, type: "great" },
    { name: "Elden Beast", x: 55, y: 29, type: "great" },

    { name: "Flying Dragon Agheel", x: 44, y: 61, type: "legendary" },
    { name: "Decaying Ekzykes", x: 65, y: 67, type: "legendary" },
    { name: "Glintstone Dragon Smarag", x: 47, y: 46, type: "legendary" },
    { name: "Borealis the Freezing Fog", x: 61, y: 20, type: "legendary" },
    { name: "Great Wyrm Theodorix", x: 23, y: 25, type: "legendary" },
    { name: "Dragonlord Placidusax", x: 88, y: 52, type: "legendary" },
    { name: "Astel, Naturalborn of the Void", x: 44, y: 66, type: "legendary" },
    { name: "Astel, Stars of Darkness", x: 26, y: 22, type: "legendary" },
    { name: "Lichdragon Fortissax", x: 49, y: 54, type: "legendary" },
    { name: "Regal Ancestor Spirit", x: 48, y: 67, type: "legendary" },
    { name: "Ancestor Spirit", x: 46, y: 64, type: "legendary" },
    { name: "Mohg, Lord of Blood", x: 42, y: 82, type: "legendary" },
    { name: "Mohg, the Omen", x: 52, y: 40, type: "legendary" },
    { name: "Malenia, Blade of Miquella", x: 27, y: 24, type: "legendary" },
    { name: "Rykard, Lord of Blasphemy", x: 36, y: 31, type: "legendary" },
    { name: "Starscourge Radahn", x: 64, y: 69, type: "legendary" },

    { name: "Bloody Finger Nerijus", x: 43, y: 54, type: "invasion" },
    { name: "Recusant Henricus", x: 40, y: 43, type: "invasion" },
    { name: "Anastasia, Tarnished-Eater (Smoldering Church)", x: 56, y: 60, type: "invasion" },
    { name: "Mad Tongue Alberich (Roundtable Hold)", x: 7, y: 91, type: "invasion" },
    { name: "Ensha of the Royal Remains (Roundtable Hold)", x: 8, y: 90, type: "invasion" },
    { name: "Bloody Finger Ravenmount Assassin", x: 43, y: 48, type: "invasion" },
    { name: "Festering Fingerprint Vyke", x: 33, y: 36, type: "invasion" },
    { name: "Inquisitor Ghiza", x: 37, y: 30, type: "invasion" },
    { name: "Eleonora, Violet Bloody Finger", x: 44, y: 31, type: "invasion" },
    { name: "Magnus the Beast Claw", x: 41, y: 32, type: "invasion" },
    { name: "Rileigh the Idle", x: 45, y: 33, type: "invasion" },
    { name: "Juno Hoslow, Knight of Blood", x: 63, y: 22, type: "invasion" },
    { name: "Bloody Finger Okina", x: 71, y: 23, type: "invasion" },
    { name: "Anastasia, Tarnished-Eater (Corpse-Stench Shack)", x: 53, y: 41, type: "invasion" },
    { name: "Anastasia, Tarnished-Eater (Consecrated Snowfield)", x: 21, y: 27, type: "invasion" },
    { name: "Old Knight Istvan", x: 40, y: 52, type: "invasion" },
    { name: "Vargram the Raging Wolf", x: 53, y: 33, type: "invasion" },
    { name: "Errant Sorcerer Wilhelm", x: 55, y: 34, type: "invasion" },
    { name: "Great Horned Tragoth", x: 46, y: 37, type: "invasion" },
    { name: "Millicent's Challenge", x: 54, y: 36, type: "invasion" },
    { name: "Sanguine Noble (Writheblood Ruins)", x: 43, y: 32, type: "invasion" },
    { name: "Nameless White Mask (West)", x: 39, y: 81, type: "invasion" },
    { name: "Nameless White Mask (South)", x: 42, y: 84, type: "invasion" },
    { name: "Nameless White Mask (East)", x: 45, y: 80, type: "invasion" },
    { name: "Recusant Bernahl (Crumbling Farum Azula)", x: 92, y: 50, type: "invasion" },
    { name: "Dung Eater (Outer Moat)", x: 49, y: 39, type: "invasion" },
    { name: "Invader — North Limgrave", x: 37, y: 53, type: "invasion" },
    { name: "Invader — East Limgrave", x: 51, y: 53, type: "invasion" },
    { name: "Invader — South Limgrave", x: 47, y: 73, type: "invasion" },
    { name: "Invader — Liurnia Highway", x: 38, y: 50, type: "invasion" },
    { name: "Invader — Academy Gate Town", x: 39, y: 47, type: "invasion" },
    { name: "Invader — North Caelid", x: 66, y: 58, type: "invasion" },
    { name: "Invader — Dragonbarrow", x: 71, y: 56, type: "invasion" },
    { name: "Invader — Altus Plateau", x: 42, y: 27, type: "invasion" },
    { name: "Invader — Capital Outskirts", x: 50, y: 36, type: "invasion" },
    { name: "Invader — Mountaintops of the Giants", x: 68, y: 19, type: "invasion" },
    { name: "Invader — Consecrated Snowfield", x: 28, y: 20, type: "invasion" }
  ];

  const mapViewport = document.querySelector("#map-viewport");
  const mapContent = document.querySelector("#map-content");
  const mapPanel = document.querySelector("#map-panel");
  const pinsContainer = document.querySelector("#map-pins");
  const status = document.querySelector("#map-status");
  const pinForm = document.querySelector("#pin-form");
  const pinNameInput = document.querySelector("#pin-name");
  const addPinButton = document.querySelector("#add-pin-button");
  const fullscreenButton = document.querySelector("#fullscreen-toggle");
  const customCount = document.querySelector("#custom-count");
  const zoomLevel = document.querySelector("#zoom-level");
  const storageKey = "elden-ring-map-custom-pins";
  const minZoom = 1;
  const maxZoom = 3;
  let zoom = 1;
  let panX = 0;
  let panY = 0;
  let placingPinName = "";
  let isPanning = false;
  let hasDragged = false;
  let pointerStart = null;
  let selectedPin = null;
  let customPins = [];

  const mapPinImages = {
    great: "../../images/mapgenie-great-boss-pin.png",
    invasion: "../../images/mapgenie-invasion-pin.png",
    legendary: "../../images/mapgenie-legendary-boss-pin.png"
  };
  const categoryVisibility = {
    great: true,
    invasion: true,
    legendary: true,
    custom: true
  };

  function setStatus(message) {
    status.textContent = message;
  }

  function clearSelectedPin() {
    if (!selectedPin) return;
    selectedPin.classList.remove("is-selected");
    selectedPin.setAttribute("aria-pressed", "false");
    selectedPin = null;
  }

  function updateCounts() {
    Object.keys(mapPinImages).forEach((type) => {
      const count = bosses.filter((boss) => boss.type === type).length;
      document.querySelector(`#${type}-count`).textContent = String(count);
    });
    customCount.textContent = String(customPins.length);
  }

  function renderPin(pin, isCustom) {
    const marker = document.createElement("button");
    const icon = document.createElement(isCustom ? "span" : "img");
    marker.type = "button";
    marker.className = `map-pin ${isCustom ? "custom-pin" : `boss-pin ${pin.type}-pin`}`;
    marker.dataset.name = pin.name;
    marker.setAttribute("aria-label", isCustom ? `${pin.name}, kişisel raptiye` : pin.name);
    marker.setAttribute("aria-pressed", "false");
    marker.style.left = `${pin.x}%`;
    marker.style.top = `${pin.y}%`;
    marker.hidden = !categoryVisibility[isCustom ? "custom" : pin.type];
    if (isCustom) marker.dataset.pinId = pin.id;
    icon.setAttribute("aria-hidden", "true");
    if (isCustom) {
      icon.className = "map-pin-icon";
    } else {
      icon.className = "map-pin-image";
      icon.src = mapPinImages[pin.type];
      icon.alt = "";
      icon.draggable = false;
    }
    marker.append(icon);

    marker.addEventListener("click", (event) => {
      event.stopPropagation();
      if (hasDragged) return;

      if (selectedPin === marker && isCustom) {
        removeCustomPin(pin.id);
        return;
      }

      if (selectedPin && selectedPin !== marker) clearSelectedPin();

      if (isCustom) {
        selectedPin = marker;
        marker.classList.add("is-selected");
        marker.setAttribute("aria-pressed", "true");
        setStatus("Raptiyeyi kaldırmak için seçili yeşil raptiyeye tekrar tıkla.");
      } else {
        setStatus(pin.name);
      }
    });

    pinsContainer.append(marker);
  }

  function renderBosses() {
    bosses.forEach((boss) => renderPin(boss, false));
    updateCounts();
  }

  document.querySelectorAll("[data-toggle-category]").forEach((button) => {
    button.addEventListener("click", () => {
      const category = button.dataset.toggleCategory;
      const isVisible = button.getAttribute("aria-pressed") !== "true";
      const label = button.dataset.categoryName;
      const selector = category === "custom" ? ".custom-pin" : `.boss-pin.${category}-pin`;

      categoryVisibility[category] = isVisible;
      button.setAttribute("aria-pressed", String(isVisible));
      button.setAttribute("aria-label", `${label} işaretlerini ${isVisible ? "gizle" : "göster"}`);
      button.title = `${label} işaretlerini ${isVisible ? "gizle" : "göster"}`;
      pinsContainer.querySelectorAll(selector).forEach((marker) => {
        marker.hidden = !isVisible;
        if (!isVisible && marker === selectedPin) {
          clearSelectedPin();
        }
      });
      setStatus(`${label} işaretleri ${isVisible ? "gösteriliyor." : "gizlendi."}`);
    });
  });

  function saveCustomPins() {
    try {
      localStorage.setItem(storageKey, JSON.stringify(customPins));
      return true;
    } catch (error) {
      setStatus("Raptiye eklendi, ancak tarayıcı depolama izni olmadığı için kaydedilemedi.");
      return false;
    }
  }

  function addCustomPin(pin, persist) {
    customPins.push(pin);
    renderPin(pin, true);
    updateCounts();

    return persist ? saveCustomPins() : true;
  }

  function loadCustomPins() {
    let savedPins;
    try {
      const saved = localStorage.getItem(storageKey);
      savedPins = saved ? JSON.parse(saved) : [];
      if (!Array.isArray(savedPins)) throw new Error("Raptiye verisi bir liste değil.");
    } catch (error) {
      setStatus("Kayıtlı raptiyeler okunamadı. Yeni raptiyeler bu oturumda kullanılabilir.");
      return;
    }

    const validPins = savedPins.filter((pin) =>
      pin &&
      typeof pin.id === "string" &&
      typeof pin.name === "string" &&
      pin.name.trim().length > 0 &&
      Number.isFinite(pin.x) &&
      Number.isFinite(pin.y) &&
      pin.x >= 0 && pin.x <= 100 &&
      pin.y >= 0 && pin.y <= 100
    );

    validPins.forEach((pin) => addCustomPin(pin, false));
    if (validPins.length !== savedPins.length) {
      setStatus("Bazı kayıtlı raptiyeler geçersiz olduğu için gösterilmedi.");
    }
  }

  function removeCustomPin(id) {
    customPins = customPins.filter((pin) => pin.id !== id);
    const marker = Array.from(pinsContainer.querySelectorAll(".custom-pin"))
      .find((pin) => pin.dataset.pinId === id);
    if (marker) marker.remove();
    clearSelectedPin();
    const saved = saveCustomPins();
    updateCounts();
    setStatus(saved ? "Raptiye kaldırıldı." : "Raptiye bu oturumdan kaldırıldı, ancak tarayıcıya kaydedilemedi.");
  }

  function setZoom(nextZoom) {
    zoom = Math.min(maxZoom, Math.max(minZoom, nextZoom));
    const maxPanX = mapViewport.clientWidth * (zoom - 1) / 2;
    const maxPanY = mapViewport.clientHeight * (zoom - 1) / 2;
    panX = Math.min(maxPanX, Math.max(-maxPanX, panX));
    panY = Math.min(maxPanY, Math.max(-maxPanY, panY));
    mapContent.style.transform = `translate(${panX}px, ${panY}px) scale(${zoom})`;
    zoomLevel.value = `${Math.round(zoom * 100)}%`;
    zoomLevel.textContent = `${Math.round(zoom * 100)}%`;
  }

  function cancelPinPlacement() {
    placingPinName = "";
    mapViewport.classList.remove("is-placing");
    addPinButton.removeAttribute("aria-pressed");
  }

  function placePin(event) {
    const bounds = mapViewport.getBoundingClientRect();
    const x = ((event.clientX - bounds.left - bounds.width / 2 - panX) / zoom + bounds.width / 2) / bounds.width * 100;
    const y = ((event.clientY - bounds.top - bounds.height / 2 - panY) / zoom + bounds.height / 2) / bounds.height * 100;
    if (x < 0 || x > 100 || y < 0 || y > 100) {
      setStatus("Harita dışına raptiye koyamazsın. Haritanın görünen alanında bir konum seç.");
      return;
    }

    const pin = {
      id: `${Date.now()}-${Math.random().toString(36).slice(2, 8)}`,
      name: placingPinName,
      x,
      y
    };
    const saved = addCustomPin(pin, true);
    cancelPinPlacement();
    pinNameInput.value = "";
    const saveMessage = saved ? "" : " Değişiklik tarayıcıya kaydedilemedi.";
    setStatus(`"${pin.name}" raptiyesi eklendi.${saveMessage} Kaldırmak için yeşil raptiyeye tıkla.`);
  }

  renderBosses();
  loadCustomPins();

  pinForm.addEventListener("submit", (event) => {
    event.preventDefault();
    const name = pinNameInput.value.trim();
    if (!name) {
      pinNameInput.focus();
      setStatus("Raptiye eklemek için önce bir isim yaz.");
      return;
    }

    placingPinName = name;
    mapViewport.classList.add("is-placing");
    addPinButton.setAttribute("aria-pressed", "true");
    setStatus(`"${name}" için haritada bir konuma tıkla. Vazgeçmek için Ekle düğmesine tekrar bas.`);
  });

  addPinButton.addEventListener("click", (event) => {
    if (!placingPinName) return;
    event.preventDefault();
    cancelPinPlacement();
    setStatus("Raptiye ekleme iptal edildi.");
  });

  mapViewport.addEventListener("click", (event) => {
    if (event.target.closest(".map-tools")) return;

    if (hasDragged) {
      hasDragged = false;
      return;
    }

    if (placingPinName && !event.target.closest(".map-pin")) placePin(event);
    else if (!event.target.closest(".map-pin")) clearSelectedPin();
  });

  mapViewport.addEventListener("pointerdown", (event) => {
    if (event.target.closest(".map-tools")) return;
    if (event.target.closest(".map-pin")) {
      hasDragged = false;
      return;
    }
    if (placingPinName) return;
    isPanning = true;
    hasDragged = false;
    pointerStart = { x: event.clientX, y: event.clientY, panX, panY };
    mapViewport.classList.add("is-panning");
    mapViewport.setPointerCapture(event.pointerId);
  });

  mapViewport.addEventListener("pointermove", (event) => {
    if (!isPanning || !pointerStart) return;
    const moveX = event.clientX - pointerStart.x;
    const moveY = event.clientY - pointerStart.y;
    if (Math.abs(moveX) + Math.abs(moveY) > 4) hasDragged = true;
    panX = pointerStart.panX + moveX;
    panY = pointerStart.panY + moveY;
    setZoom(zoom);
  });

  function endPan() {
    if (!isPanning) return;
    isPanning = false;
    pointerStart = null;
    mapViewport.classList.remove("is-panning");
  }

  mapViewport.addEventListener("pointerup", endPan);
  mapViewport.addEventListener("pointercancel", endPan);
  document.querySelector("#zoom-in").addEventListener("click", () => setZoom(zoom + 0.25));
  document.querySelector("#zoom-out").addEventListener("click", () => setZoom(zoom - 0.25));

  function updateFullscreenButton() {
    const isFullscreen = document.fullscreenElement === mapPanel;
    fullscreenButton.setAttribute("aria-label", isFullscreen ? "Tam ekrandan çık" : "Haritayı tam ekran yap");
    fullscreenButton.title = isFullscreen ? "Tam ekrandan çık" : "Tam ekran";
  }

  fullscreenButton.addEventListener("click", async () => {
    try {
      if (document.fullscreenElement === mapPanel) {
        await document.exitFullscreen();
      } else if (typeof mapPanel.requestFullscreen === "function") {
        await mapPanel.requestFullscreen();
      } else {
        throw new Error("Tam ekran bu tarayıcıda desteklenmiyor.");
      }
    } catch (error) {
      setStatus(`Harita tam ekrana alınamadı: ${error.message}`);
    }
  });

  document.addEventListener("fullscreenchange", updateFullscreenButton);

  mapViewport.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && placingPinName) {
      cancelPinPlacement();
      setStatus("Raptiye ekleme iptal edildi.");
    }
  });

})();
