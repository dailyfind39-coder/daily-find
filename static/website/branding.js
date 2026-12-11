(function () {
  const body = document.body;
  const festival = body.dataset.festival || "none";
  const customImageUrl = body.dataset.customLogo;
  const decorations = {
    christmas: ["✦", "❄"],
    onam: ["✿", "✦"],
    easter: ["✦", "·"]
  };
  const symbols = decorations[festival] || [];

  document.querySelectorAll(".brand > img:not(.festive-custom-image)").forEach((logo) => {
    const mark = document.createElement("span");
    mark.className = "brand-mark";
    mark.dataset.festival = festival;
    logo.before(mark);
    mark.append(logo);

    symbols.forEach((symbol, index) => {
      const accent = document.createElement("span");
      accent.className = "festive-spark festive-spark-" + (index === 0 ? "one" : "two");
      accent.setAttribute("aria-hidden", "true");
      accent.textContent = symbol;
      mark.append(accent);
    });

    if (festival === "christmas") {
      const santa = document.createElement("span");
      santa.className = "festive-santa";
      santa.setAttribute("aria-hidden", "true");
      santa.textContent = "🎅🛷";
      mark.append(santa);
    }

    if (customImageUrl) {
      const image = document.createElement("img");
      image.className = "festive-custom-image";
      image.src = customImageUrl;
      image.alt = "";
      image.setAttribute("aria-hidden", "true");
      mark.append(image);
    }
  });
})();
