const API = "http://127.0.0.1:8000";

// Init
document.addEventListener("DOMContentLoaded", () => {
    loadFiles();
    setupDrop();
});

// File input
document.getElementById("fileInput").addEventListener("change", e => {
    if (e.target.files[0]) upload(e.target.files[0]);
});

// Drag & drop
function setupDrop() {
    const dz = document.getElementById("dropzone");
    dz.addEventListener("dragover", e => { e.preventDefault(); dz.classList.add("over"); });
    dz.addEventListener("dragleave", () => dz.classList.remove("over"));
    dz.addEventListener("drop", e => {
        e.preventDefault();
        dz.classList.remove("over");
        if (e.dataTransfer.files[0]) upload(e.dataTransfer.files[0]);
    });
}

// Upload
async function upload(file) {
    const status = document.getElementById("uploadStatus");
    const bar = document.getElementById("progressBar");
    const msg = document.getElementById("progressMsg");

    status.style.display = "block";
    bar.style.width = "30%";
    msg.textContent = `Processing "${file.name}"...`;

    try {
        const fd = new FormData();
        fd.append("file", file);
        bar.style.width = "60%";

        const res = await fetch(`${API}/upload/`, { method: "POST", body: fd });
        const data = await res.json();

        if (res.ok) {
            bar.style.width = "100%";
            msg.textContent = "Done!";
            toast(data.message, "ok");
            loadFiles();
        } else {
            throw new Error(data.detail || "Upload failed");
        }
    } catch (e) {
        toast("Upload failed: " + e.message, "err");
    } finally {
        setTimeout(() => { status.style.display = "none"; bar.style.width = "0%"; }, 1200);
        document.getElementById("fileInput").value = "";
    }
}

// Files list
async function loadFiles() {
    try {
        const res = await fetch(`${API}/files/`);
        const data = await res.json();
        document.getElementById("fileCount").textContent = data.total;
        const list = document.getElementById("filesList");

        if (!data.files.length) {
            list.innerHTML = '<p class="empty">No documents uploaded</p>';
            return;
        }

        const icons = { PDF:"📕", DOCX:"📘", TXT:"📝", CSV:"📊", XLSX:"📊", XLS:"📊", PNG:"🖼️", JPG:"🖼️", JPEG:"🖼️" };
        list.innerHTML = data.files.map(f => `
            <div class="file-item">
                <div class="icon">${icons[f.type] || "📄"}</div>
                <div class="info">
                    <div class="name" title="${f.name}">${f.name}</div>
                    <div class="meta">${f.chunks} chunks · ${fmtSize(f.size)}</div>
                </div>
                <button class="del" onclick="delFile('${f.name}')" title="Delete">✕</button>
            </div>
        `).join("");
    } catch (e) { console.error(e); }
}

// Delete file
async function delFile(name) {
    if (!confirm(`Delete "${name}"?`)) return;
    try {
        const res = await fetch(`${API}/files/${encodeURIComponent(name)}`, { method: "DELETE" });
        const data = await res.json();
        if (res.ok) { toast(data.message, "ok"); loadFiles(); }
        else throw new Error(data.detail);
    } catch (e) { toast("Delete failed: " + e.message, "err"); }
}

// Chat
async function ask() {
    const input = document.getElementById("queryInput");
    const q = input.value.trim();
    if (!q) return;

    const msgs = document.getElementById("messages");
    const welcome = msgs.querySelector(".welcome");
    if (welcome) welcome.remove();

    msgs.innerHTML += `<div class="msg user">${esc(q)}</div>`;
    input.value = "";
    scroll();

    // Typing indicator
    const tid = "t" + Date.now();
    msgs.innerHTML += `<div class="msg bot" id="${tid}"><span class="typing"><span></span><span></span><span></span></span></div>`;
    scroll();
    setStatus(true);
    document.getElementById("sendBtn").disabled = true;

    try {
        const res = await fetch(`${API}/chat/`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ query: q })
        });
        const data = await res.json();
        document.getElementById(tid)?.remove();

        if (res.ok) {
            let srcHtml = "";
            if (data.sources?.length) {
                srcHtml = `<div class="sources">${data.sources.map(s => `<span class="src">📄 ${s}</span>`).join("")}</div>`;
            }
            msgs.innerHTML += `<div class="msg bot">${esc(data.answer)}${srcHtml}</div>`;
        } else {
            msgs.innerHTML += `<div class="msg bot">Error: ${esc(data.detail || "Something went wrong")}</div>`;
        }
    } catch (e) {
        document.getElementById(tid)?.remove();
        msgs.innerHTML += `<div class="msg bot">Connection error: ${esc(e.message)}</div>`;
    } finally {
        setStatus(false);
        document.getElementById("sendBtn").disabled = false;
        scroll();
    }
}

// Helpers
function scroll() {
    const m = document.getElementById("messages");
    setTimeout(() => m.scrollTop = m.scrollHeight, 30);
}
function setStatus(busy) {
    const s = document.getElementById("statusBadge");
    s.textContent = busy ? "● Thinking..." : "● Ready";
    s.className = "status" + (busy ? " busy" : "");
}
function esc(t) { return t.replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;"); }
function fmtSize(b) {
    if (!b) return "0 B";
    const u = ["B","KB","MB"];
    const i = Math.floor(Math.log(b) / Math.log(1024));
    return (b / 1024**i).toFixed(1) + " " + u[i];
}
function toast(msg, type) {
    const t = document.createElement("div");
    t.className = "toast " + type;
    t.textContent = msg;
    document.body.appendChild(t);
    setTimeout(() => t.remove(), 3000);
}