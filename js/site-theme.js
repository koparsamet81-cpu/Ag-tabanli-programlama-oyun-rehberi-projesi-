(() => {
  const root = document.documentElement;
  const toggle = document.querySelector(".theme-toggle");
  const themeColor = document.querySelector('meta[name="theme-color"]');
  if (!toggle) return;

  const storageKey = "oyun-atlasi-theme";
  let darkTheme = false;

  try {
    darkTheme = localStorage.getItem(storageKey) === "dark";
  } catch (error) {
    console.warn("Tema tercihi okunamadı; bu oturum için varsayılan tema kullanılıyor.", error);
  }

  function applyTheme() {
    root.classList.toggle("dark-theme", darkTheme);
    toggle.setAttribute("aria-pressed", String(darkTheme));
    toggle.setAttribute("aria-label", darkTheme ? "Açık temaya geç" : "Koyu temaya geç");
    toggle.title = darkTheme ? "Açık temaya geç" : "Koyu temaya geç";
    if (themeColor) themeColor.content = darkTheme ? "#171915" : "#00528d";
  }

  toggle.addEventListener("click", () => {
    darkTheme = !darkTheme;
    applyTheme();

    try {
      localStorage.setItem(storageKey, darkTheme ? "dark" : "light");
    } catch (error) {
      console.warn("Tema tercihi kaydedilemedi; seçim yalnızca bu oturum için geçerli.", error);
    }
  });

  applyTheme();
})();
