const dropArea = document.getElementById("dropArea");
const fileInput = document.getElementById("fileInput");
const fileList = document.getElementById("fileList");
const API_BASE_URL =
  window.API_BASE_URL || `${window.location.protocol}//${window.location.host}`;

// Handle click to select files
dropArea.addEventListener("click", () => fileInput.click());

// Prevent default drag behaviors
["dragenter", "dragover", "dragleave", "drop"].forEach((eventName) => {
  dropArea.addEventListener(eventName, preventDefaults, false);
  document.body.addEventListener(eventName, preventDefaults, false);
});

// Highlight drop zone when dragging over it
["dragenter", "dragover"].forEach((eventName) => {
  dropArea.addEventListener(eventName, highlight, false);
});
["dragleave", "drop"].forEach((eventName) => {
  dropArea.addEventListener(eventName, unhighlight, false);
});

// Handle dropped files
dropArea.addEventListener("drop", handleDrop, false);
fileInput.addEventListener("change", handleFiles, false);

function preventDefaults(e) {
  e.preventDefault();
  e.stopPropagation();
}

function highlight(e) {
  dropArea.classList.add("dragover");
}
function unhighlight(e) {
  dropArea.classList.remove("dragover");
}

function handleDrop(e) {
  const dt = e.dataTransfer;
  const files = dt.files;
  handleFiles({ target: { files: files } });
}

function handleFiles(e) {
  const files = [...e.target.files];
  files.forEach(uploadFile);
}

function uploadFile(file) {
  const validTypes = ["application/pdf"];
  if (!validTypes.includes(file.type)) {
    alert("Invalid file type. Please upload PDF files only.");
    return;
  }

  const fileItem = document.createElement("div");
  fileItem.className = "file-item";

  const fileDetails = document.createElement("div");
  fileDetails.className = "file-details";

  const fileName = document.createElement("span");
  fileName.textContent = file.name;

  const fileSize = document.createElement("span");
  fileSize.textContent = `${(file.size / 1024).toFixed(2)} KB`;

  const uploadButton = document.createElement("button");
  uploadButton.className = "upload-btn";
  uploadButton.textContent = "Upload";

  const statusIndicator = document.createElement("div");
  statusIndicator.className = "status-indicator";

  fileDetails.appendChild(fileName);
  fileDetails.appendChild(fileSize);
  fileItem.appendChild(fileDetails);
  fileItem.appendChild(uploadButton);
  fileItem.appendChild(statusIndicator);
  fileList.appendChild(fileItem);

  uploadButton.addEventListener("click", () => {
    uploadButton.disabled = true;
    uploadButton.textContent = "Uploading...";

    const formData = new FormData();
    formData.append("files", file);

    statusIndicator.innerHTML = `
      <div class="progress-bar" style="width: 100px; background: #eee; height: 10px; border-radius: 5px;">
        <div class="progress" style="width: 0%; height: 100%; background: #4299e1; transition: width 0.3s;"></div>
      </div>
    `;

    const progressBar = statusIndicator.querySelector(".progress");

    axios
      .post(`${API_BASE_URL}/upload`, formData, {
        headers: {
          accept: "application/json",
        },
        onUploadProgress: function (progressEvent) {
          const percent = Math.round(
            (progressEvent.loaded * 100) / progressEvent.total
          );
          progressBar.style.width = percent + "%";
        },
      })
      .then((response) => {
        uploadButton.textContent = "Uploaded";
        statusIndicator.innerHTML =
          '<span style="color: #48bb78;">✓ Upload Complete</span>';
         showJsonPopup(response.data);
      })
      .catch((error) => {
        uploadButton.textContent = "Retry";
        uploadButton.disabled = false;
        statusIndicator.innerHTML =
          '<span style="color: red;">✗ Upload Failed</span>';
        console.error(
          "Upload Error:",
          error.response ? error.response.data : error.message
        );
      });
  });
}

function showJsonPopup(jsonData) {
  const modal = document.getElementById("jsonModal");
  const content = document.getElementById("jsonContent");
  content.textContent = JSON.stringify(jsonData, null, 2);
  modal.style.display = "block";
}

function closeModal() {
  document.getElementById("jsonModal").style.display = "none";
}
