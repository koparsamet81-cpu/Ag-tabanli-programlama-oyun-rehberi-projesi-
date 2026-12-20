(() => {
  const root = document.documentElement;
  const toggle = document.querySelector(".theme-toggle");
  const themeColor = document.querySelector('meta[name="theme-color"]');

  const storageKey = "oyun-atlasi-theme";
  let darkTheme = false;

  try {
    darkTheme = localStorage.getItem(storageKey) === "dark";
  } catch (error) {
    console.warn("Tema tercihi okunamadı; bu oturum için varsayılan tema kullanılıyor.", error);
  }

  function applyTheme() {
    root.classList.toggle("dark-theme", darkTheme);
    if (toggle) {
      toggle.setAttribute("aria-pressed", String(darkTheme));
      toggle.setAttribute("aria-label", darkTheme ? "Açık temaya geç" : "Koyu temaya geç");
      toggle.title = darkTheme ? "Açık temaya geç" : "Koyu temaya geç";
    }
    if (themeColor) themeColor.content = darkTheme ? "#16344d" : "#00528d";
  }

  if (toggle) {
    toggle.addEventListener("click", () => {
      darkTheme = !darkTheme;
      applyTheme();

      try {
        localStorage.setItem(storageKey, darkTheme ? "dark" : "light");
      } catch (error) {
        console.warn("Tema tercihi kaydedilemedi; seçim yalnızca bu oturum için geçerli.", error);
      }
    });
  }

  applyTheme();

  const accountStorageKey = "oyun-atlasi-users";
  const activeUserStorageKey = "oyun-atlasi-active-user";
  const avatar = document.querySelector(".profile-avatar");
  const profileName = document.createElement("span");
  profileName.className = "profile-name";
  profileName.hidden = true;
  if (avatar) avatar.before(profileName);

  function showFormMessage(form, message, isError) {
    let status = form.querySelector("[data-form-status]");
    if (!status) {
      status = document.createElement("p");
      status.className = "form-status";
      status.dataset.formStatus = "";
      status.setAttribute("role", "status");
      status.setAttribute("aria-live", "polite");
      form.append(status);
    }
    status.textContent = message;
    status.classList.toggle("is-error", Boolean(isError));
  }

  function setTextLink(link, text) {
    Array.from(link.childNodes).forEach((node) => {
      if (node.nodeType === Node.TEXT_NODE) node.remove();
    });
    link.append(document.createTextNode(text));
  }

  function updateProfile() {
    let username = "";
    try {
      username = localStorage.getItem(activeUserStorageKey) || "";
    } catch (error) {
      console.warn("Oturum bilgisi okunamadı.", error);
    }

    profileName.textContent = username;
    profileName.hidden = !username;
    if (avatar) avatar.alt = username ? `${username} profili` : "Profil";

    const loginLink = document.querySelector('header nav a[href$="giris.html"], header nav a[href="#logout"]');
    if (!loginLink) return;
    if (username) {
      loginLink.href = "#logout";
      setTextLink(loginLink, "Çıkış");
    } else {
      loginLink.href = "../anasayfa/giris.html";
      setTextLink(loginLink, "Giriş");
    }
  }

  const loginLinks = document.querySelectorAll('header nav a[href$="giris.html"]');
  updateProfile();
  window.addEventListener("storage", updateProfile);

  loginLinks.forEach((link) => {
    link.addEventListener("click", (event) => {
      if (link.getAttribute("href") !== "#logout") return;
      event.preventDefault();
      try {
        localStorage.removeItem(activeUserStorageKey);
        updateProfile();
      } catch (error) {
        console.error("Oturum kapatılamadı.", error);
      }
    });
  });

  function getUsers() {
    const savedUsers = localStorage.getItem(accountStorageKey);
    if (!savedUsers) return [];
    const users = JSON.parse(savedUsers);
    if (!Array.isArray(users)) throw new Error("Kullanıcı kayıtları geçersiz.");
    return users;
  }

  async function hashPassword(password, salt) {
    if (!window.crypto || !window.crypto.subtle) {
      throw new Error("Güvenli parola işlemi için siteyi Live Server veya HTTPS üzerinden açın.");
    }
    const key = await window.crypto.subtle.importKey(
      "raw",
      new TextEncoder().encode(password),
      "PBKDF2",
      false,
      ["deriveBits"]
    );
    const bits = await window.crypto.subtle.deriveBits(
      { name: "PBKDF2", hash: "SHA-256", salt, iterations: 100000 },
      key,
      256
    );
    return Array.from(new Uint8Array(bits), (byte) => byte.toString(16).padStart(2, "0")).join("");
  }

  function encodeBytes(bytes) {
    return Array.from(bytes, (byte) => byte.toString(16).padStart(2, "0")).join("");
  }

  function clearFormDrafts(form) {
    form.querySelectorAll("input, select, textarea").forEach((field) => {
      if (field.type === "password" || field.type === "submit" || field.type === "button" || field.id === "pin-name") return;
      try {
        localStorage.removeItem(storageKeyForField(form, field));
      } catch (error) {
        console.warn("Form taslağı temizlenemedi.", error);
      }
    });
  }

  async function handleRegistration(form) {
    const username = form.elements.username.value.trim();
    const email = form.elements.email.value.trim();
    const password = form.elements.password.value;
    if (!username || !email || !password) return;

    try {
      const users = getUsers();
      const normalizedUsername = username.toLocaleLowerCase("tr");
      if (users.some((user) => user.username.toLocaleLowerCase("tr") === normalizedUsername)) {
        showFormMessage(form, "Bu kullanıcı adı zaten kayıtlı.", true);
        return;
      }

      if (!window.crypto || !window.crypto.subtle) {
        throw new Error("Güvenli parola işlemi için siteyi Live Server veya HTTPS üzerinden açın.");
      }
      const salt = window.crypto.getRandomValues(new Uint8Array(16));
      const passwordHash = await hashPassword(password, salt);
      users.push({ username, email, salt: encodeBytes(salt), passwordHash });
      localStorage.setItem(accountStorageKey, JSON.stringify(users));
      localStorage.setItem(activeUserStorageKey, username);
      updateProfile();
      form.reset();
      clearFormDrafts(form);
      showFormMessage(form, "Kayıt başarılı; bu tarayıcıda oturum açıldı.");
    } catch (error) {
      showFormMessage(form, `Kayıt tamamlanamadı: ${error.message}`, true);
    }
  }

  async function handleLogin(form) {
    const username = form.elements.username.value.trim();
    const password = form.elements.password.value;
    if (!username || !password) return;

    try {
      const normalizedUsername = username.toLocaleLowerCase("tr");
      const user = getUsers().find((item) => item.username.toLocaleLowerCase("tr") === normalizedUsername);
      if (!user) {
        showFormMessage(form, "Kullanıcı adı veya şifre hatalı.", true);
        return;
      }

      const salt = Uint8Array.from(user.salt.match(/.{2}/g), (byte) => parseInt(byte, 16));
      if (await hashPassword(password, salt) !== user.passwordHash) {
        showFormMessage(form, "Kullanıcı adı veya şifre hatalı.", true);
        return;
      }

      localStorage.setItem(activeUserStorageKey, user.username);
      updateProfile();
      form.reset();
      clearFormDrafts(form);
      showFormMessage(form, "Giriş başarılı.");
    } catch (error) {
      showFormMessage(form, `Giriş yapılamadı: ${error.message}`, true);
    }
  }

  function storageKeyForField(form, field) {
    const formName = form.id || form.getAttribute("name") || `form-${Array.from(document.forms).indexOf(form)}`;
    const fieldName = field.name || field.id;
    return `oyun-atlasi-draft:${location.pathname}:${formName}:${fieldName}`;
  }

  document.querySelectorAll("form").forEach((form) => {
    form.querySelectorAll("input, select, textarea").forEach((field) => {
      if (field.type === "password" || field.type === "submit" || field.type === "button" || field.id === "pin-name") return;
      const draftKey = storageKeyForField(form, field);
      try {
        const savedValue = localStorage.getItem(draftKey);
        if (savedValue !== null) {
          field.value = savedValue;
          field.dispatchEvent(new Event("input", { bubbles: true }));
        }
      } catch (error) {
        console.warn("Form taslağı geri yüklenemedi.", error);
      }
      field.addEventListener("input", () => {
        try {
          localStorage.setItem(draftKey, field.value);
        } catch (error) {
          showFormMessage(form, "Taslak tarayıcıya kaydedilemedi; depolama alanınızı kontrol edin.", true);
        }
      });
      field.addEventListener("change", () => {
        try {
          localStorage.setItem(draftKey, field.value);
        } catch (error) {
          showFormMessage(form, "Taslak tarayıcıya kaydedilemedi; depolama alanınızı kontrol edin.", true);
        }
      });
    });
  });

  const registrationForm = document.querySelector("form:has(#email):has(#password)");
  if (registrationForm) {
    registrationForm.addEventListener("submit", (event) => {
      event.preventDefault();
      handleRegistration(registrationForm);
    });
  }

  const loginForm = document.querySelector("form:has(#username):has(#password):not(:has(#email))");
  if (loginForm) {
    loginForm.addEventListener("submit", (event) => {
      event.preventDefault();
      handleLogin(loginForm);
    });
  }

  const contactForm = document.querySelector("form:has(#gamename):has(#yorum)");
  if (contactForm) {
    contactForm.addEventListener("submit", (event) => {
      event.preventDefault();
      try {
        const savedMessages = localStorage.getItem("oyun-atlasi-contact-messages");
        const messages = savedMessages ? JSON.parse(savedMessages) : [];
        if (!Array.isArray(messages)) throw new Error("İletişim kayıtları geçersiz.");
        messages.push({
          name: contactForm.elements.name.value.trim(),
          email: contactForm.elements.email.value.trim(),
          game: contactForm.elements.gamename.value,
          comment: contactForm.elements.yorum.value.trim(),
          createdAt: new Date().toISOString()
        });
        localStorage.setItem("oyun-atlasi-contact-messages", JSON.stringify(messages));
        contactForm.reset();
        clearFormDrafts(contactForm);
        showFormMessage(contactForm, "Mesaj bu tarayıcıda kaydedildi. Teşekkür ederiz.");
      } catch (error) {
        showFormMessage(contactForm, `Mesaj kaydedilemedi: ${error.message}`, true);
      }
    });
  }

  const homeSearch = document.querySelector("#game-search-form");
  if (homeSearch) {
    const searchInput = homeSearch.querySelector("input[type=search]");
    const table = document.querySelector("#game-list");
    const rows = table ? Array.from(table.rows).slice(1) : [];
    const applySearch = () => {
      const query = searchInput.value.trim().toLocaleLowerCase("tr");
      let matches = 0;
      const gameCount = rows[0] ? rows[0].cells.length : 0;
      for (let column = 0; column < gameCount; column += 1) {
        const content = rows.map((row) => row.cells[column] ? row.cells[column].textContent : "").join(" ");
        const visible = !query || content.toLocaleLowerCase("tr").includes(query);
        rows.forEach((row) => {
          if (row.cells[column]) row.cells[column].hidden = !visible;
        });
        if (visible) matches += 1;
      }
      showFormMessage(homeSearch, query ? `${matches} oyun bulundu.` : "Tüm oyunlar gösteriliyor.");
      try {
        localStorage.setItem("oyun-atlasi-last-game-search", searchInput.value);
      } catch (error) {
        showFormMessage(homeSearch, "Arama çalıştı ancak yerel arama kaydedilemedi.", true);
      }
    };
    homeSearch.addEventListener("submit", (event) => {
      event.preventDefault();
      applySearch();
    });
    searchInput.addEventListener("input", applySearch);
    applySearch();
  }

  const oreSearch = document.querySelector("#ore-search-form");
  if (oreSearch) {
    const searchInput = oreSearch.querySelector("input[type=search]");
    const oreRows = Array.from(document.querySelectorAll("#ores tbody tr"));
    const applySearch = () => {
      const query = searchInput.value.trim().toLocaleLowerCase("tr");
      let matches = 0;
      oreRows.forEach((row) => {
        const visible = !query || row.textContent.toLocaleLowerCase("tr").includes(query);
        row.hidden = !visible;
        if (visible) matches += 1;
      });
      showFormMessage(oreSearch, query ? `${matches} kaynak bulundu.` : "Tüm kaynaklar gösteriliyor.");
      try {
        localStorage.setItem("oyun-atlasi-last-ore-search", searchInput.value);
      } catch (error) {
        showFormMessage(oreSearch, "Arama çalıştı ancak yerel arama kaydedilemedi.", true);
      }
    };
    oreSearch.addEventListener("submit", (event) => {
      event.preventDefault();
      applySearch();
    });
    searchInput.addEventListener("input", applySearch);
    applySearch();
  }
})();
