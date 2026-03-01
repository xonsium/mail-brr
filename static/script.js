// ---------------- FILE PARSE ----------------
const fileInput = document.getElementById("fileInput");
const columnsDiv = document.getElementById("columns");
let excelRows = [];
let excelColumns = [];
let qrCode = null;

fileInput.addEventListener("change", function (e) {
  const file = e.target.files[0];
  if (!file) return;

  const reader = new FileReader();
  reader.onload = function (evt) {
    const data = new Uint8Array(evt.target.result);
    const workbook = XLSX.read(data, { type: "array" });

    const sheet = workbook.Sheets[workbook.SheetNames[0]];
    const json = XLSX.utils.sheet_to_json(sheet, { header: 1 });

    if (json.length > 0) {
      const headers = json[0];
      excelColumns = headers
      columnsDiv.innerHTML = "";

      headers.forEach(header => {
        const badge = document.createElement("span");
        badge.className = "column-badge";
        badge.textContent = header;
        columnsDiv.appendChild(badge);
      });
    }
    const jsonData = XLSX.utils.sheet_to_json(sheet); // IMPORTANT: no header:1

    excelRows = jsonData;
  };

  reader.readAsArrayBuffer(file);
});

// ---------------- MONACO ----------------
require.config({
  paths: {
    vs: "https://cdn.jsdelivr.net/npm/monaco-editor@0.45.0/min/vs"
  }
});

require(["vs/editor/editor.main"], function () {

  const editor = monaco.editor.create(document.getElementById("editor"), {
    value: `<h1>Hello</h1>\n<p>Edit HTML here...</p>`,
    language: "html",
    theme: "vs-dark",
    automaticLayout: true
  });

  const preview = document.getElementById("preview");

  function updatePreview() {
    preview.srcdoc = editor.getValue();
  }

  editor.onDidChangeModelContent(updatePreview);
  updatePreview();

  document.getElementById("addImg").addEventListener("click", () => {
    editor.trigger("keyboard", "type", {
      text: `<img src="https://via.placeholder.com/150" />`
    });
  });

  document.getElementById("addQr").addEventListener("click", () => {
    if (!excelColumns.length) {
        alert("Upload Excel file first.");
        return;
    }

    const selected = prompt(
        "Enter column name for QR:\n\nAvailable columns:\n" + 
        excelColumns.join(", ")
    );

    if (!selected || !excelColumns.includes(selected)) {
        alert("Invalid column name.");
        return;
    }

    editor.trigger("keyboard", "type", {
      text: `<div style="text-align:center; margin-bottom:25px;">\n<img src="cid:qr_code" width="150" style="display:block; margin:0 auto;">\n<p style="font-size:13px; color:#734610; margin-top:10px;">QR Code Label</p>\n</div>`
    });
    qrCode = selected
  });

  document.getElementById("sendBtn").addEventListener("click", async () => {
  const subject = document.getElementById("subjectInput").value;
  const html = editor.getValue();

  if (!excelRows.length) {
    alert("Upload file first");
    return;
  }
  const response = await fetch("/send-bulk", {
    method: "POST",
    headers: {
      "Content-Type": "application/json"
    },
    body: JSON.stringify({
      rows: excelRows,
      subject: subject,
      html: html,
      qrCode: qrCode
    })
  });

  const result = await response.json();
  alert(result.message);
});
});