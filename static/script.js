document.addEventListener("DOMContentLoaded", () => {
    const dropZone = document.getElementById("pdfDropZone");
    const fileInput = document.getElementById("resumeFile");
    const fileInfo = document.getElementById("fileInfo");
    const fileNameDisplay = document.getElementById("fileNameDisplay");
    const removeFileBtn = document.getElementById("removeFileBtn");
    const analyzeForm = document.getElementById("analyzeForm");
    const clientError = document.getElementById("clientError");
    const loadingOverlay = document.getElementById("loadingOverlay");

    const MAX_FILE_SIZE = 5 * 1024 * 1024; // 5 MB in bytes

    // Trigger file input click when dropzone is clicked
    dropZone.addEventListener("click", () => {
        fileInput.click();
    });

    // Handle file selection change
    fileInput.addEventListener("change", () => {
        if (fileInput.files.length > 0) {
            validateAndDisplayFile(fileInput.files[0]);
        }
    });

    // Drag-and-drop handlers
    ["dragenter", "dragover"].forEach(eventName => {
        dropZone.addEventListener(eventName, (e) => {
            e.preventDefault();
            e.stopPropagation();
            dropZone.classList.add("drop-zone-over");
        }, false);
    });

    ["dragleave", "drop"].forEach(eventName => {
        dropZone.addEventListener(eventName, (e) => {
            e.preventDefault();
            e.stopPropagation();
            dropZone.classList.remove("drop-zone-over");
        }, false);
    });

    dropZone.addEventListener("drop", (e) => {
        const dt = e.dataTransfer;
        const files = dt.files;
        if (files.length > 0) {
            fileInput.files = files; // Assign files to file input
            validateAndDisplayFile(files[0]);
        }
    }, false);

    // Remove selected file
    removeFileBtn.addEventListener("click", (e) => {
        e.stopPropagation(); // Prevent triggering dropzone click
        resetFileInput();
    });

    // Validate file size and type
    function validateAndDisplayFile(file) {
        clientError.classList.add("hidden");
        clientError.textContent = "";

        // Check if PDF
        if (file.type !== "application/pdf" && !file.name.toLowerCase().endsWith(".pdf")) {
            showError("Invalid file type. Only PDF (.pdf) files are supported.");
            resetFileInput();
            return;
        }

        // Check file size
        if (file.size > MAX_FILE_SIZE) {
            showError("File is too large. Maximum size allowed is 5 MB.");
            resetFileInput();
            return;
        }

        // Show file details in UI
        fileNameDisplay.textContent = `${file.name} (${formatBytes(file.size)})`;
        dropZone.classList.add("hidden");
        fileInfo.classList.remove("hidden");
    }

    function resetFileInput() {
        fileInput.value = "";
        fileInfo.classList.add("hidden");
        dropZone.classList.remove("hidden");
    }

    function showError(message) {
        clientError.textContent = message;
        clientError.classList.remove("hidden");
    }

    function formatBytes(bytes, decimals = 2) {
        if (bytes === 0) return '0 Bytes';
        const k = 1024;
        const dm = decimals < 0 ? 0 : decimals;
        const sizes = ['Bytes', 'KB', 'MB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(dm)) + ' ' + sizes[i];
    }

    // Handle form submit (show spinner)
    analyzeForm.addEventListener("submit", (e) => {
        if (fileInput.files.length === 0) {
            e.preventDefault();
            showError("Please upload or drop a PDF resume first.");
            return;
        }

        // Double check size prior to sending
        const file = fileInput.files[0];
        if (file.size > MAX_FILE_SIZE) {
            e.preventDefault();
            showError("File is too large. Maximum size allowed is 5 MB.");
            return;
        }

        // Show loading spinner overlay
        loadingOverlay.classList.remove("hidden");
    });
});
