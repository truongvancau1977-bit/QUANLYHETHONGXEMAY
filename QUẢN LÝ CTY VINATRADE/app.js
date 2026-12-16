// Trợ lý Điều hành AI — Công ty TNHH Xuất Nhập Khẩu Vinatrade (MST: 3703318842)
// Chế độ Offline (tra cứu trực tiếp từ assistant_kb.json) & Gemini AI (tùy chọn).

const STATE = {
  kb: null,
  activeAgentId: "giam-doc-dieu-hanh",
  apiKey: localStorage.getItem("vinatrade_gemini_key") || "",
  model: localStorage.getItem("vinatrade_gemini_model") || "gemini-2.5-flash",
  historyByAgent: {},
};

const els = {
  agentList: document.getElementById("agentList"),
  quickPrompts: document.getElementById("quickPrompts"),
  activeAgentTitle: document.getElementById("activeAgentTitle"),
  activeAgentMeta: document.getElementById("activeAgentMeta"),
  chatMessages: document.getElementById("chatMessages"),
  chatForm: document.getElementById("chatForm"),
  userInput: document.getElementById("userInput"),
  sendBtn: document.getElementById("sendBtn"),
  apiKeyInput: document.getElementById("apiKeyInput"),
  saveKeyBtn: document.getElementById("saveKeyBtn"),
  modelSelect: document.getElementById("modelSelect"),
  modeBadge: document.getElementById("modeBadge"),
  clearChatBtn: document.getElementById("clearChatBtn"),
  sidebar: document.getElementById("sidebar"),
  sidebarBackdrop: document.getElementById("sidebarBackdrop"),
  openSidebarBtn: document.getElementById("openSidebarBtn"),
  closeSidebarBtn: document.getElementById("closeSidebarBtn"),
};

function fmtVnd(n) {
  if (n === null || n === undefined || Number.isNaN(Number(n))) return "Chưa có số liệu";
  return Number(n).toLocaleString("vi-VN", { maximumFractionDigits: 0 }) + " đ";
}

function fmtNum(n) {
  if (n === null || n === undefined || Number.isNaN(Number(n))) return "—";
  return Number(n).toLocaleString("vi-VN", { maximumFractionDigits: 0 });
}

function escapeHtml(str) {
  return String(str)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;");
}

function inlineFmt(text) {
  let s = escapeHtml(text);
  s = s.replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>");
  s = s.replace(/`([^`]+)`/g, "<code>$1</code>");
  return s;
}

function renderMarkdownLite(md) {
  const lines = md.split("\n");
  let html = "";
  let inList = false;
  let inTable = false;

  const closeList = () => {
    if (inList) { html += "</ul>"; inList = false; }
  };
  const closeTable = () => {
    if (inTable) { html += "</tbody></table></div>"; inTable = false; }
  };

  for (let i = 0; i < lines.length; i++) {
    const line = lines[i].trimEnd();

    if (line.startsWith("|") && line.endsWith("|")) {
      closeList();
      const cells = line.slice(1, -1).split("|").map((c) => c.trim());
      if (cells.every((c) => /^:?-{2,}:?$/.test(c))) continue;
      if (!inTable) {
        html += '<div class="table-wrap"><table><thead><tr>';
        cells.forEach((c) => { html += `<th>${inlineFmt(c)}</th>`; });
        html += "</tr></thead><tbody>";
        inTable = true;
      } else {
        html += "<tr>";
        cells.forEach((c) => { html += `<td>${inlineFmt(c)}</td>`; });
        html += "</tr>";
      }
      continue;
    } else {
      closeTable();
    }

    if (/^###\s+/.test(line)) { closeList(); html += `<h4>${inlineFmt(line.replace(/^###\s+/, ""))}</h4>`; continue; }
    if (/^##\s+/.test(line)) { closeList(); html += `<h3>${inlineFmt(line.replace(/^##\s+/, ""))}</h3>`; continue; }
    if (/^#\s+/.test(line)) { closeList(); html += `<h3>${inlineFmt(line.replace(/^#\s+/, ""))}</h3>`; continue; }
    if (/^[-*]\s+/.test(line)) {
      if (!inList) { html += "<ul>"; inList = true; }
      html += `<li>${inlineFmt(line.replace(/^[-*]\s+/, ""))}</li>`;
      continue;
    }
    closeList();
    if (line === "") continue;
    html += `<p>${inlineFmt(line)}</p>`;
  }
  closeList();
  closeTable();
  return html;
}

function normalize(s) {
  return (s || "")
    .toLowerCase()
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .replace(/đ/g, "d");
}

function buildOfflineAnswer(query, agentId) {
  const q = normalize(query);
  const d = STATE.kb.data;
  const meta = d.metadata;
  const qds = d.hoan_thue_gtgt || [];
  const qd = qds[0];

  // 1. Các dữ liệu chưa có / KQKD / công nợ / tồn kho
  if (q.includes("chua co") || q.includes("thieu") || q.includes("kqkd") || q.includes("doanh thu") || q.includes("cong no") || q.includes("ton kho") || q.includes("luong")) {
    let out = `### Trạng thái Dữ liệu chưa có trong \`DATA/\` — ${meta.company}\n\n`;
    out += `| Hạng mục | Trạng thái | Ghi chú |\n| :--- | :--- | :--- |\n`;
    (d.data_gaps || []).forEach((g) => {
      out += `| ${g.hang_muc} | **${g.trang_thai}** | ${g.ghi_chu} |\n`;
    });
    out += `\n- Theo nguyên tắc **Zero-Assumption**, hệ thống không tự suy diễn hoặc ước lượng các số liệu chưa có chứng từ trong \`DATA/\`.`;
    return out;
  }

  // 2. Danh mục tệp nguồn DATA/
  if (q.includes("danh muc") || q.includes("tep") || q.includes("file") || q.includes("data/")) {
    const inv = d.data_inventory;
    let out = `### Danh mục Tệp nguồn trong \`DATA/\` (${inv.total_source_files} tệp)\n\n`;
    out += `| STT | Đường dẫn tệp | Định dạng | Dung lượng (bytes) |\n| :---: | :--- | :---: | ---: |\n`;
    inv.files.forEach((f, idx) => {
      out += `| ${idx + 1} | \`${f.relative_path}\` | \`${f.extension}\` | ${fmtNum(f.size_bytes)} |\n`;
    });
    return out;
  }

  // 3. Tài khoản ngân hàng
  if (q.includes("ngan hang") || q.includes("tai khoan") || q.includes("stk") || q.includes("techcombank") || q.includes("chuyen khoan")) {
    const bank = meta.bank_account;
    let out = `### Thông tin Tài khoản Ngân hàng nhận Hoàn thuế — ${meta.company}\n\n`;
    out += `| Hạng mục | Thông tin xác thực |\n| :--- | :--- |\n`;
    out += `| Chủ tài khoản | **${bank.account_holder}** |\n`;
    out += `| Số tài khoản | \`${bank.account_number}\` |\n`;
    out += `| Ngân hàng (KBNN) | ${bank.bank_name} |\n`;
    out += `| Hình thức hoàn trả | Chuyển khoản (Theo Quyết định \`10827/QĐ-TCS26-KDT\`) |\n`;
    return out;
  }

  // 4. Căn cứ pháp lý, cơ quan ban hành, người ký, Điều 2
  if (q.includes("can cu") || q.includes("phap ly") || q.includes("nguoi ky") || q.includes("co quan") || q.includes("dieu 2") || q.includes("thi hanh")) {
    if (!qd) return "Chưa có dữ liệu Quyết định hoàn thuế trong `DATA/`.";
    let out = `### Căn cứ Pháp lý & Hiệu lực — Quyết định \`${qd.so_quyet_dinh}\`\n\n`;
    out += `- **Cơ quan ban hành:** ${qd.co_quan_ban_hanh}\n`;
    out += `- **Ngày ban hành:** ${qd.ngay_ban_hanh_text}\n`;
    out += `- **Người ký:** ${qd.nguoi_ky}\n`;
    out += `- **Đơn vị đề nghị:** ${qd.don_vi_de_nghi}\n`;
    out += `- **Hiệu lực:** ${qd.hieu_luc_va_thi_hanh.hieu_luc}\n\n`;
    out += `### Danh sách Căn cứ pháp lý\n\n`;
    qd.can_cu_phap_ly.forEach((cc) => {
      out += `- ${cc}\n`;
    });
    out += `\n### Đơn vị chịu trách nhiệm thi hành (Điều 2)\n\n`;
    qd.hieu_luc_va_thi_hanh.don_vi_thi_hanh.forEach((dv) => {
      out += `- ${dv}\n`;
    });
    return out;
  }

  // 5. Thông tin pháp nhân
  if (q.includes("phap nhan") || q.includes("ma so thue") || q.includes("mst") || q.includes("dia chi")) {
    let out = `### Hồ sơ Pháp nhân — ${meta.company}\n\n`;
    out += `| Chỉ tiêu | Thông tin gốc |\n| :--- | :--- |\n`;
    out += `| Tên doanh nghiệp | **${meta.company}** |\n`;
    out += `| Mã số thuế (MST) | \`${meta.tax_id}\` |\n`;
    out += `| Địa chỉ trụ sở | ${meta.address} |\n`;
    out += `| Tài khoản ngân hàng | \`${meta.bank_account.account_number}\` — ${meta.bank_account.bank_name} |\n`;
    out += `| Nguồn xác thực | \`DATA/IMG_3479.JPG\` |\n`;
    return out;
  }

  // 6. Chi tiết hoàn thuế GTGT
  if (q.includes("hoan thue") || q.includes("10827") || q.includes("tieu muc") || q.includes("ky hoan") || q.includes("gtgt") || q.includes("ho so") || q.includes("so tien")) {
    if (!qd) return "Chưa có dữ liệu Quyết định hoàn thuế trong `DATA/`.";
    const d1 = qd.dieu_1_chi_tiet;
    const hs = qd.ho_so_hoan_thue;
    const ht = qd.hinh_thuc_hoan_tra;
    let out = `### Chi tiết Quyết định Hoàn thuế GTGT số \`${qd.so_quyet_dinh}\`\n\n`;
    out += `| Hạng mục | Nội dung trích xuất gốc |\n| :--- | :--- |\n`;
    out += `| Cơ quan ban hành | ${qd.co_quan_ban_hanh} |\n`;
    out += `| Ngày ban hành | ${qd.ngay_ban_hanh_text} |\n`;
    out += `| Mã hồ sơ khai thuế | \`${hs.ma_ho_so}\` |\n`;
    out += `| Số giấy đề nghị hoàn trả | \`${hs.so_giay_de_nghi}\` (${hs.ngay_giay_de_nghi_text}) |\n`;
    out += `| Người nộp thuế | **${d1.nguoi_nop_thue}** (MST: \`${d1.ma_so_thue}\`) |\n`;
    out += `| **Tổng tiền được hoàn** | **${fmtVnd(d1.tong_tien_hoan_vnd)}** |\n`;
    out += `| Bằng chữ | *${d1.tong_tien_hoan_bang_chu}* |\n`;
    out += `| Hình thức hoàn trả | ${ht.phuong_thuc} — STK \`${ht.so_tai_khoan}\` (${ht.ngan_hang}) |\n\n`;

    out += `### Bảng kê chi tiết (Điều 1)\n\n`;
    out += `| STT | Tiểu mục | Kỳ hoàn | Số tiền thuế được hoàn | Trường hợp hoàn thuế |\n| :---: | :---: | :---: | ---: | :--- |\n`;
    d1.chi_tiet_bang.forEach((r) => {
      out += `| ${r.stt} | \`${r.tieu_muc}\` | \`${r.ky_hoan}\` | **${fmtVnd(r.so_tien_hoan_vnd)}** | ${r.truong_hop_hoan_thue} |\n`;
    });
    return out;
  }

  // 7. Default: Tổng quan Vinatrade
  const tong = d.tong_hop_hoan_thue;
  const inv = d.data_inventory;
  let out = `### Tổng quan Dữ liệu — ${meta.company}\n\n`;
  out += `| Chỉ tiêu | Giá trị xác thực từ \`DATA/\` |\n| :--- | :--- |\n`;
  out += `| Tên công ty | **${meta.company}** |\n`;
  out += `| Mã số thuế | \`${meta.tax_id}\` |\n`;
  out += `| Địa chỉ | ${meta.address} |\n`;
  out += `| Tài khoản ngân hàng | \`${meta.bank_account.account_number}\` — ${meta.bank_account.bank_name} |\n`;
  out += `| Số tệp nguồn trong \`DATA/\` | ${inv.total_source_files} tệp (\`${meta.source_files.join("`, `")}\`) |\n`;
  out += `| Quyết định hoàn thuế GTGT | \`10827/QĐ-TCS26-KDT\` (ngày 11/12/2026) |\n`;
  out += `| **Tổng số tiền được hoàn** | **${fmtVnd(tong.tong_tien_duoc_hoan_vnd)}** (Kỳ hoàn: \`${tong.cac_ky_hoan.join(", ")}\`) |\n\n`;
  out += `*Ghi chú Zero-Assumption: Hiện \`DATA/\` mới có chứng từ hoàn thuế GTGT (\`IMG_3479.JPG\`). Các dữ liệu KQKD, công nợ, tồn kho và tiền lương chưa có tệp nguồn.*`;
  return out;
}

async function callGemini(agent, userText) {
  const systemPrompt =
    `Bạn là ${agent.role_title} của ${STATE.kb.company} (MST: ${STATE.kb.tax_id}, Địa chỉ: ${STATE.kb.address}).\n` +
    `Nhiệm vụ: ${agent.description}\n` +
    `NGUYÊN TẮC BẤT KHẢ XÂM PHẠM: ${STATE.kb.zero_assumption_rule}\n` +
    `Trả lời bằng tiếng Việt, định dạng Markdown rõ ràng (dùng bảng nếu phù hợp), chỉ dùng dữ liệu từ JSON dưới đây:\n\n` +
    JSON.stringify(STATE.kb.data);

  const url = `https://generativelanguage.googleapis.com/v1beta/models/${encodeURIComponent(STATE.model)}:generateContent?key=${encodeURIComponent(STATE.apiKey)}`;
  const res = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      systemInstruction: { parts: [{ text: systemPrompt }] },
      contents: [{ role: "user", parts: [{ text: userText }] }],
      generationConfig: { temperature: 0.2 },
    }),
  });

  if (!res.ok) {
    const errText = await res.text();
    throw new Error(`Gemini HTTP ${res.status}: ${errText.slice(0, 200)}`);
  }
  const data = await res.json();
  const reply = data?.candidates?.[0]?.content?.parts?.[0]?.text;
  if (!reply) throw new Error("Gemini không trả về nội dung.");
  return reply;
}

function getActiveAgent() {
  return STATE.kb.agents.find((a) => a.agent_id === STATE.activeAgentId) || STATE.kb.agents[0];
}

function renderAgents() {
  els.agentList.innerHTML = "";
  STATE.kb.agents.forEach((a) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "agent-btn" + (a.agent_id === STATE.activeAgentId ? " active" : "");
    btn.innerHTML = `<span class="agent-icon">${a.icon}</span><span class="agent-info"><strong>${escapeHtml(a.short_name)}</strong><small>${escapeHtml(a.description)}</small></span>`;
    btn.addEventListener("click", () => {
      selectAgent(a.agent_id);
      closeMobileSidebar();
    });
    els.agentList.appendChild(btn);
  });
}

function renderQuickPrompts(agent) {
  els.quickPrompts.innerHTML = "";
  agent.quick_prompts.forEach((p) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "prompt-chip";
    btn.textContent = p;
    btn.addEventListener("click", () => {
      els.userInput.value = p;
      handleSend();
      closeMobileSidebar();
    });
    els.quickPrompts.appendChild(btn);
  });
}

function renderChatHistory() {
  const msgs = STATE.historyByAgent[STATE.activeAgentId] || [];
  els.chatMessages.innerHTML = "";
  msgs.forEach((m) => {
    const div = document.createElement("div");
    div.className = `msg ${m.role}`;
    div.innerHTML = `<div class="msg-bubble">${m.role === "assistant" ? renderMarkdownLite(m.text) : escapeHtml(m.text)}</div>`;
    els.chatMessages.appendChild(div);
  });
  els.chatMessages.scrollTop = els.chatMessages.scrollHeight;
}

function selectAgent(agentId) {
  STATE.activeAgentId = agentId;
  const agent = getActiveAgent();
  els.activeAgentTitle.textContent = `${agent.icon} ${agent.role_title}`;
  els.activeAgentMeta.textContent = `${STATE.kb.company} • MST: ${STATE.kb.tax_id} • Nguồn: ${STATE.kb.source_files.join(", ")}`;
  renderAgents();
  renderQuickPrompts(agent);

  if (!STATE.historyByAgent[agentId] || STATE.historyByAgent[agentId].length === 0) {
    STATE.historyByAgent[agentId] = [
      {
        role: "assistant",
        text: `Xin chào! Tôi là **${agent.role_title}**.\n\n${agent.description}\n\nBạn có thể chọn một gợi ý tra cứu nhanh bên trái hoặc nhập câu hỏi bất kỳ bên dưới.`,
      },
    ];
  }
  renderChatHistory();
}

async function handleSend() {
  const text = els.userInput.value.trim();
  if (!text || !STATE.kb) return;
  els.userInput.value = "";

  const hist = STATE.historyByAgent[STATE.activeAgentId];
  hist.push({ role: "user", text });
  hist.push({ role: "assistant", text: "_Đang tra cứu dữ liệu thực tế..._" });
  renderChatHistory();

  const agent = getActiveAgent();
  try {
    let reply;
    if (STATE.apiKey) {
      reply = await callGemini(agent, text);
    } else {
      reply = buildOfflineAnswer(text, agent.agent_id);
    }
    hist[hist.length - 1] = { role: "assistant", text: reply };
  } catch (err) {
    const fallback = buildOfflineAnswer(text, agent.agent_id);
    hist[hist.length - 1] = {
      role: "assistant",
      text: `> ⚠️ Không gọi được Gemini (${escapeHtml(err.message)}). Chuyển sang **Chế độ Tra cứu Nội bộ**:\n\n` + fallback,
    };
  }
  renderChatHistory();
}

function updateModeBadge() {
  if (STATE.apiKey) {
    els.modeBadge.textContent = `Chế độ: Gemini (${STATE.model})`;
    els.modeBadge.className = "mode-badge online";
  } else {
    els.modeBadge.textContent = "Chế độ: Tra cứu Nội bộ";
    els.modeBadge.className = "mode-badge offline";
  }
}

function openMobileSidebar() {
  els.sidebar.classList.add("open");
  els.sidebarBackdrop.hidden = false;
}
function closeMobileSidebar() {
  els.sidebar.classList.remove("open");
  els.sidebarBackdrop.hidden = true;
}

async function init() {
  els.apiKeyInput.value = STATE.apiKey;
  els.modelSelect.value = STATE.model;
  updateModeBadge();

  els.saveKeyBtn.addEventListener("click", () => {
    STATE.apiKey = els.apiKeyInput.value.trim();
    localStorage.setItem("vinatrade_gemini_key", STATE.apiKey);
    updateModeBadge();
  });
  els.modelSelect.addEventListener("change", () => {
    STATE.model = els.modelSelect.value;
    localStorage.setItem("vinatrade_gemini_model", STATE.model);
    updateModeBadge();
  });
  els.clearChatBtn.addEventListener("click", () => {
    STATE.historyByAgent[STATE.activeAgentId] = [];
    selectAgent(STATE.activeAgentId);
  });
  els.chatForm.addEventListener("submit", (e) => { e.preventDefault(); handleSend(); });
  els.userInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); handleSend(); }
  });
  els.openSidebarBtn.addEventListener("click", openMobileSidebar);
  els.closeSidebarBtn.addEventListener("click", closeMobileSidebar);
  els.sidebarBackdrop.addEventListener("click", closeMobileSidebar);

  try {
    const res = await fetch("assistant_kb.json");
    STATE.kb = await res.json();
    selectAgent("giam-doc-dieu-hanh");
  } catch (err) {
    els.activeAgentTitle.textContent = "Lỗi tải assistant_kb.json";
    els.activeAgentMeta.textContent = "Hãy chạy qua HTTP server (python3 -m http.server 8092).";
  }
}

init();
