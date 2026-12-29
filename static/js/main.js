document.querySelectorAll("[data-generate]").forEach((button) => {
  button.addEventListener("click", async () => {
    const loading = document.getElementById("loading");
    loading.classList.remove("hidden");
    button.disabled = true;
    try {
      const response = await fetch("/generate", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: "{}"
      });
      if (!response.ok) throw new Error("Digest generation failed");
      window.location.href = "/digest";
    } catch (error) {
      loading.textContent = "Unable to generate the digest. Please try again.";
      loading.className = "warning";
    } finally {
      button.disabled = false;
    }
  });
});

