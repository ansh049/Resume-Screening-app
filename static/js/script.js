document.addEventListener("DOMContentLoaded", function () {
    const fileInput = document.getElementById("resume");
    const fileNameLabel = document.getElementById("fileName");

    if (fileInput && fileNameLabel) {
        fileInput.addEventListener("change", function () {
            if (fileInput.files.length > 0) {
                fileNameLabel.textContent = "Selected: " + fileInput.files[0].name;
            } else {
                fileNameLabel.textContent = "";
            }
        });
    }
});
