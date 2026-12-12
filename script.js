// ================= URL SCAN FUNCTION =================

document.addEventListener("DOMContentLoaded", function () {

    const scanBtn = document.querySelector("button");   // Scan Now button
    const urlInput = document.querySelector("input");   // URL input field

    scanBtn.addEventListener("click", function () {

        const url = urlInput.value.trim();

        if (!url) {
            alert("Please enter a URL");
            return;
        }

        // Show loading text
        const statusText = document.querySelector(".status-text");
        if (statusText) {
            statusText.innerText = "AI is analyzing the link...";
        }

        // 🔥 CALL BACKEND API
        fetch("/predict", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ url: url })
        })
        .then(response => response.json())
        .then(data => {
            console.log("Response from backend:", data);

            if (data.error) {
                alert("Server Error: " + data.error);
                return;
            }

            if (data.prediction === 1) {
                alert("⚠️ This URL is PHISHING / DANGEROUS!");
            } else {
                alert("✅ This URL is SAFE");
            }

            if (statusText) {
                statusText.innerText = "Scan completed ✔";
            }
        })
        .catch(error => {
            console.error("Fetch Error:", error);
            alert("Server error — check Flask backend");
        });

    });

});