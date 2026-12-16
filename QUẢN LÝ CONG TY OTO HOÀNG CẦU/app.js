// Trợ lý Điều hành AI — Công ty TNHH Ô Tô Xe Máy Hoàng Cầu (196 Nguyễn Trãi - P. Dĩ An - Tp. HCM)
// Chế độ Offline (tra cứu trực tiếp từ assistant_kb.json) & Gemini AI (tùy chọn).

const STATE = {
  kb: null,
  activeAgentId: "giam-doc-dieu-hanh",
  apiKey: localStorage.getItem("hc_oto_gemini_key") || "",
  model: localStorage.getItem("hc_oto_gemini_model") || "gemini-2.5-flash",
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
  const bcqt = d.bcqt_2026;
  const s9 = bcqt.summary_9m;

  // 1. Check specific branch query (HC8, HC9, HC11, HC4, HC10)
  const branchMatch = q.match(/\b(hc\s?8|hc\s?9|hc\s?11|hc\s?4|hc\s?10)\b/);
  if (branchMatch && !q.includes("so sanh") && !q.includes("tat ca") && !q.includes("lai vay") && !q.includes("4 chi nhanh")) {
    const bKey = branchMatch[1].replace(/\s+/g, "").toUpperCase();
    const bInfo = bcqt.branch_9m_summary[bKey];
    if (bInfo) {
      let out = `### Báo cáo Chi nhánh ${bKey} — Lũy kế 9 Tháng 2026\n\n`;
      out += `| Chỉ tiêu | Giá trị 9T/2026 |\n| :--- | ---: |\n`;
      out += `| Tổng SL xe bán | ${fmtNum(bInfo.sl_xe_ban)} xe (Bán lẻ: ${fmtNum(bInfo.sl_ban_le)} • Bán sỉ: ${fmtNum(bInfo.sl_ban_si)}) |\n`;
      out += `| Tổng Doanh thu | ${fmtVnd(bInfo.tong_doanh_thu)} |\n`;
      out += `| Tổng Giá vốn | ${fmtVnd(bInfo.tong_gia_von)} |\n`;
      out += `| Tổng Lợi nhuận gộp | ${fmtVnd(bInfo.tong_loi_nhuan_gop)} |\n`;
      out += `| Lãi vay phân bổ | ${fmtVnd(bInfo.lai_vay)} |\n`;
      out += `| Tổng Chi phí hoạt động | ${fmtVnd(bInfo.tong_chi_phi)} |\n`;
      out += `| Tổng Thu nhập khác | ${fmtVnd(bInfo.tong_thu_nhap_khac)} |\n`;
      out += `| **Lợi nhuận sau thuế** | **${fmtVnd(bInfo.loi_nhuan_sau_thue)}** |\n\n`;

      out += `### Diễn biến từng tháng của ${bKey} (T01 – T09/2026)\n\n`;
      out += `| Tháng | SL Xe | Doanh thu | Chi phí | Thu nhập khác | LN Sau thuế |\n| :--- | ---: | ---: | ---: | ---: | ---: |\n`;
      bcqt.active_months.forEach((m) => {
        const bm = bcqt.monthly_summary[m].by_branch[bKey];
        if (bm) {
          out += `| Tháng ${m} | ${fmtNum(bm.sl_xe)} | ${fmtVnd(bm.doanh_thu)} | ${fmtVnd(bm.tong_chi_phi)} | ${fmtVnd(bm.thu_nhap_khac)} | **${fmtVnd(bm.loi_nhuan_sau_thue)}** |\n`;
        }
      });
      return out;
    }
  }

  // 2. Month-specific query (e.g., Tháng 09, Tháng 10...)
  const monthMatch = q.match(/(?:thang|t)\s*0?(\d{1,2})\b/);
  if (monthMatch && !q.includes("9 thang") && !q.includes("tu t01") && !q.includes("10 thang") && !q.includes("cong no") && !q.includes("lai vay")) {
    const mNum = parseInt(monthMatch[1], 10);
    if (mNum >= 10 && mNum <= 12) {
      return (
        `### KQKD Tháng ${String(mNum).padStart(2, "0")}/2026 — Công ty TNHH Ô Tô Xe Máy Hoàng Cầu\n\n` +
        `- **Trạng thái dữ liệu:** **Chưa có số liệu thực tế** trong file \`DATA/KQKD QT HC8, HC9, HC11 NĂM 2026.xlsx\` (các cột Tháng ${String(mNum).padStart(2, "0")} hiện đang để \`0\` hoặc \`#VALUE!\`).\n` +
        `- Theo nguyên tắc **Zero-Assumption**, hệ thống không suy diễn hoặc ước lượng số liệu cho các tháng chưa cập nhật.`
      );
    }
    if (mNum >= 1 && mNum <= 9) {
      const mKey = String(mNum).padStart(2, "0");
      const ms = bcqt.monthly_summary[mKey];
      let out = `### KQKD Quản trị Tháng ${mKey}/2026 — Ô Tô Hoàng Cầu\n\n`;
      out += `| Chỉ tiêu | Tháng ${mKey}/2026 |\n| :--- | ---: |\n`;
      out += `| Tổng SL xe bán | ${fmtNum(ms.sl_xe_ban)} chiếc |\n`;
      out += `| Tổng Doanh thu | ${fmtVnd(ms.tong_doanh_thu)} |\n`;
      out += `| Tổng Giá vốn | ${fmtVnd(ms.tong_gia_von)} |\n`;
      out += `| Tổng Lợi nhuận gộp | ${fmtVnd(ms.tong_loi_nhuan_gop)} |\n`;
      out += `| Lãi vay | ${fmtVnd(ms.lai_vay)} |\n`;
      out += `| Tổng Chi phí hoạt động | ${fmtVnd(ms.tong_chi_phi)} |\n`;
      out += `| Tổng Thu nhập khác | ${fmtVnd(ms.tong_thu_nhap_khac)} |\n`;
      out += `| **Lợi nhuận sau thuế** | **${fmtVnd(ms.loi_nhuan_sau_thue)}** |\n\n`;

      out += `### Chi tiết theo Chi nhánh (Tháng ${mKey}/2026)\n\n`;
      out += `| Chi nhánh | SL Xe | Doanh thu | LN Gộp | Chi phí | Thu nhập khác | LN Sau thuế |\n| :--- | ---: | ---: | ---: | ---: | ---: | ---: |\n`;
      Object.entries(ms.by_branch).forEach(([b, info]) => {
        out += `| **${b}** | ${fmtNum(info.sl_xe)} | ${fmtVnd(info.doanh_thu)} | ${fmtVnd(info.loi_nhuan_gop)} | ${fmtVnd(info.tong_chi_phi)} | ${fmtVnd(info.thu_nhap_khac)} | **${fmtVnd(info.loi_nhuan_sau_thue)}** |\n`;
      });
      if (mKey === "09") {
        out += `\n- **Lưu ý Tháng 09/2026:** Toàn công ty lỗ **${fmtVnd(ms.loi_nhuan_sau_thue)}** do sản lượng HC8 giảm mạnh xuống còn 237 xe (so với 633 xe tháng 08), cùng với mức lỗ tại HC11 (-136,8 triệu), HC8 (-69,2 triệu), HC10 (-52,5 triệu) và HC9 (-2,9 triệu); chỉ có HC4 lãi +10,2 triệu.`;
      }
      return out;
    }
  }

  // 3. Phân bổ lãi vay & Tồn kho
  if (q.includes("lai vay") || q.includes("ton kho") || q.includes("pb lai vay")) {
    let out = `### Bảng Phân bổ Lãi vay theo Tồn kho (T01 – T09/2026)\n\n`;
    out += `| Tháng | Tổng Tồn kho | Tổng Lãi vay | HC8 | HC9 | HC11 | HC4 |\n| :--- | ---: | ---: | ---: | ---: | ---: | ---: |\n`;
    d.phan_bo_lai_vay_2026.forEach((row) => {
      out += `| **T${row.month}.26** | ${fmtVnd(row.tong_ton_kho)} | **${fmtVnd(row.tong_lai_vay)}** | ${fmtVnd(row.branches.HC8?.lai_vay)} | ${fmtVnd(row.branches.HC9?.lai_vay)} | ${fmtVnd(row.branches.HC11?.lai_vay)} | ${fmtVnd(row.branches.HC4?.lai_vay)} |\n`;
    });
    const t9 = d.phan_bo_lai_vay_2026.find((x) => x.month === "09");
    if (t9) {
      out += `\n### Chi tiết Tồn kho & Lãi vay Tháng 09/2026\n\n`;
      out += `| Chi nhánh | Giá trị Tồn kho T09 | Lãi vay phân bổ T09 |\n| :--- | ---: | ---: |\n`;
      Object.entries(t9.branches).forEach(([b, v]) => {
        out += `| **${b}** | ${fmtVnd(v.ton_kho)} | ${fmtVnd(v.lai_vay)} |\n`;
      });
    }
    return out;
  }

  // 4. Chi phí hoạt động
  if (q.includes("chi phi") || q.includes("luong") || q.includes("quang cao")) {
    let out = `### Cơ cấu Chi phí Hoạt động 9 Tháng 2026 (Tổng: ${fmtVnd(s9.tong_chi_phi)})\n\n`;
    out += `| Khoản mục Chi phí | Lũy kế 9T/2026 | HC8 | HC9 | HC11 | HC4 |\n| :--- | ---: | ---: | ---: | ---: | ---: |\n`;
    bcqt.expenses_9m.filter((e) => e.total_9m > 0).slice(0, 15).forEach((e) => {
      out += `| ${e.chi_tieu} | **${fmtVnd(e.total_9m)}** | ${fmtVnd(e.by_branch_9m.HC8)} | ${fmtVnd(e.by_branch_9m.HC9)} | ${fmtVnd(e.by_branch_9m.HC11)} | ${fmtVnd(e.by_branch_9m.HC4)} |\n`;
    });
    return out;
  }

  // 5. Hoa hồng trả góp, Thu nhập khác & CTKM Bản lĩnh Exciter
  if (q.includes("hoa hong") || q.includes("tra gop") || q.includes("thu nhap khac") || q.includes("ban linh") || q.includes("ctkm") || q.includes("chuong trinh")) {
    let out = `### Thu nhập khác & Hoa hồng Trả góp 9 Tháng 2026 (Tổng: ${fmtVnd(s9.tong_thu_nhap_khac)})\n\n`;
    out += `| Khoản mục Thu nhập khác | Lũy kế 9T/2026 |\n| :--- | ---: |\n`;
    bcqt.other_income_9m.forEach((item) => {
      out += `| ${item.chi_tieu} | ${fmtVnd(item.total_9m)} |\n`;
    });
    const ctkm = d.ctkm_ban_linh_exciter;
    out += `\n### CTKM "${ctkm.ten_chuong_trinh}" (Sheet \`bản lĩnh\`)\n\n`;
    out += `- **Tổng số phiếu chi (PCTM):** ${ctkm.so_phieu} phiếu • **Tổng tiền chi:** ${fmtVnd(ctkm.tong_tien_chi)}\n\n`;
    out += `| Ngày | Số chứng từ | Khách hàng | Số tiền chi |\n| :--- | :--- | :--- | ---: |\n`;
    ctkm.vouchers.forEach((v) => {
      out += `| ${v.ngay_chung_tu} | ${v.so_chung_tu} | ${v.khach_hang} | ${fmtVnd(v.so_tien)} |\n`;
    });
    return out;
  }

  // 6. Công nợ nội bộ TMHC
  if (q.includes("cong no") || q.includes("tmhc") || q.includes("noi bo") || q.includes("doi chieu")) {
    const ic = d.cong_no_noi_bo_tmhc;
    if (!ic.available) return "Chưa có dữ liệu đối chiếu công nợ nội bộ TMHC.";
    let out = `### Đối chiếu Công nợ Nội bộ: Ô Tô Hoàng Cầu ↔ TM DV Hoàng Cầu (Tháng 10/2026)\n\n`;
    out += `- **Nguồn:** \`${ic.source_sheet}\`\n`;
    out += `- **Tổng Ô Tô phải thu từ TMHC (T10/2026):** **${fmtVnd(ic.oto_phai_thu_tu_tmhc_t10)}**\n`;
    out += `- **Tổng Ô Tô phải trả cho TMHC (T10/2026):** **${fmtVnd(ic.oto_phai_tra_cho_tmhc_t10)}**\n`;
    out += `- **Chênh lệch ròng Ô Tô còn phải thu TMHC (T10/2026):** **${fmtVnd(ic.oto_rong_phai_thu_t10)}**\n\n`;
    out += `| Khoản mục đối chiếu | T08/2026 | T09/2026 | T10/2026 |\n| :--- | ---: | ---: | ---: |\n`;
    ic.items.forEach((it) => {
      out += `| ${it.mo_ta} | ${fmtVnd(it.by_month["08"])} | ${fmtVnd(it.by_month["09"])} | **${fmtVnd(it.thang_10_2026)}** |\n`;
    });
    return out;
  }

  // 7. Thuê mặt bằng & thuế
  if (q.includes("mat bang") || q.includes("thue nha") || q.includes("gtgt") || q.includes("tncn")) {
    let out = `### Lịch Giá thuê Mặt bằng & Thuế phải đóng (2026 – 2030)\n\n`;
    out += `| Giai đoạn | Kỳ TT | Giá thuê/tháng (chưa thuế) | Doanh thu tính thuế/kỳ | Thuế 5% GTGT | Thuế 5% TNCN | Tổng đóng thuế/kỳ | Ghi chú |\n| :--- | :--- | ---: | ---: | ---: | ---: | ---: | :--- |\n`;
    d.thue_mat_bang.forEach((p) => {
      out += `| ${p.giai_doan} | ${p.ky_thanh_toan} | ${fmtVnd(p.gia_thue_chua_thue_thang)} | ${fmtVnd(p.dt_tinh_thue_ky)} | ${fmtVnd(p.thue_gtgt_5pct)} | ${fmtVnd(p.thue_tncn_5pct)} | **${fmtVnd(p.tong_dong_thue_ky)}** | ${p.ghi_chu} |\n`;
    });
    return out;
  }

  // 8. Cơ cấu doanh thu / tháng / so sánh chi nhánh
  if (q.includes("co cau doanh thu") || q.includes("phu tung") || q.includes("dich vu")) {
    let out = `### Cơ cấu Doanh thu 9 Tháng 2026 (Tổng: ${fmtVnd(s9.tong_doanh_thu)})\n\n`;
    out += `| Nhóm Doanh thu | Giá trị 9T/2026 | Tỷ trọng |\n| :--- | ---: | ---: |\n`;
    const dtTotal = s9.tong_doanh_thu || 1;
    [
      ["Doanh thu Xe máy", s9.dt_xe_may],
      ["Doanh thu Phụ tùng", s9.dt_phu_tung],
      ["Doanh thu Dịch vụ", s9.dt_dich_vu],
      ["Doanh thu Khác (Bảo hiểm, ĐK biển số)", s9.dt_khac],
    ].forEach(([label, val]) => {
      const pct = (((val || 0) / dtTotal) * 100).toFixed(1) + "%";
      out += `| ${label} | ${fmtVnd(val)} | ${pct} |\n`;
    });
    return out;
  }

  // 9. Chi tiết từng tháng T01–T09
  if (q.includes("tung thang") || q.includes("tu t01") || q.includes("dien bien")) {
    let out = `### Diễn biến KQKD từng Tháng (T01 – T09/2026)\n\n`;
    out += `| Tháng | SL Xe | Tổng Doanh thu | LN Gộp | Tổng Chi phí | Thu nhập khác | LN Sau thuế |\n| :--- | ---: | ---: | ---: | ---: | ---: | ---: |\n`;
    bcqt.active_months.forEach((m) => {
      const ms = bcqt.monthly_summary[m];
      out += `| **Tháng ${m}** | ${fmtNum(ms.sl_xe_ban)} | ${fmtVnd(ms.tong_doanh_thu)} | ${fmtVnd(ms.tong_loi_nhuan_gop)} | ${fmtVnd(ms.tong_chi_phi)} | ${fmtVnd(ms.tong_thu_nhap_khac)} | **${fmtVnd(ms.loi_nhuan_sau_thue)}** |\n`;
    });
    out += `\n*Ghi chú: Tháng 10, 11, 12/2026 chưa có số liệu thực tế trong workbook.*`;
    return out;
  }

  // 10. Default: Tổng quan 9 tháng & So sánh chi nhánh
  let out = `### Tổng quan KQKD 9 Tháng 2026 — ${STATE.kb.company}\n\n`;
  out += `| Chỉ tiêu | Lũy kế 9 Tháng (T01–T09/2026) |\n| :--- | ---: |\n`;
  out += `| Tổng số lượng xe bán | ${fmtNum(s9.sl_xe_ban)} chiếc |\n`;
  out += `| Tổng Doanh thu | ${fmtVnd(s9.tong_doanh_thu)} |\n`;
  out += `| Tổng Lợi nhuận gộp | ${fmtVnd(s9.tong_loi_nhuan_gop)} |\n`;
  out += `| Chi phí tài chính (Lãi vay) | ${fmtVnd(s9.lai_vay)} |\n`;
  out += `| Tổng Chi phí hoạt động | ${fmtVnd(s9.tong_chi_phi)} |\n`;
  out += `| Tổng Thu nhập khác | ${fmtVnd(s9.tong_thu_nhap_khac)} |\n`;
  out += `| **Lợi nhuận sau thuế** | **${fmtVnd(s9.loi_nhuan_sau_thue)}** |\n\n`;

  out += `### Hiệu quả theo Chi nhánh (9T/2026)\n\n`;
  out += `| Chi nhánh | SL Xe | Doanh thu | Chi phí | Thu nhập khác | LN Sau thuế |\n| :--- | ---: | ---: | ---: | ---: | ---: |\n`;
  Object.entries(bcqt.branch_9m_summary).forEach(([b, info]) => {
    if (info.sl_xe_ban === 0 && info.tong_doanh_thu === 0) return;
    out += `| **${b}** | ${fmtNum(info.sl_xe_ban)} | ${fmtVnd(info.tong_doanh_thu)} | ${fmtVnd(info.tong_chi_phi)} | ${fmtVnd(info.tong_thu_nhap_khac)} | **${fmtVnd(info.loi_nhuan_sau_thue)}** |\n`;
  });
  return out;
}

async function callGemini(agent, userText) {
  const d = STATE.kb.data;
  const contextPayload = {
    company: STATE.kb.company,
    address: STATE.kb.address,
    zero_assumption_rule: STATE.kb.zero_assumption_rule,
    summary_9m: d.bcqt_2026.summary_9m,
    branch_9m_summary: d.bcqt_2026.branch_9m_summary,
    monthly_summary: d.bcqt_2026.monthly_summary,
    top_expenses_9m: d.bcqt_2026.expenses_9m.slice(0, 15),
    other_income_9m: d.bcqt_2026.other_income_9m,
    phan_bo_lai_vay_2026: d.phan_bo_lai_vay_2026,
    thue_mat_bang: d.thue_mat_bang,
    ctkm_ban_linh_exciter: d.ctkm_ban_linh_exciter,
    cong_no_noi_bo_tmhc: d.cong_no_noi_bo_tmhc,
  };

  const systemPrompt =
    `Bạn là ${agent.role_title} của ${STATE.kb.company} (${STATE.kb.address}).\n` +
    `Nhiệm vụ: ${agent.description}\n` +
    `NGUYÊN TẮC BẤT KHẢ XÂM PHẠM: ${STATE.kb.zero_assumption_rule}\n` +
    `Trả lời bằng tiếng Việt, định dạng Markdown rõ ràng (dùng bảng nếu phù hợp), chỉ dùng số liệu từ JSON dưới đây:\n\n` +
    JSON.stringify(contextPayload);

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
  els.activeAgentMeta.textContent = `${STATE.kb.company} • Dữ liệu thực tế T01–T09/2026 & Đối chiếu T10/2026`;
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
    localStorage.setItem("hc_oto_gemini_key", STATE.apiKey);
    updateModeBadge();
  });
  els.modelSelect.addEventListener("change", () => {
    STATE.model = els.modelSelect.value;
    localStorage.setItem("hc_oto_gemini_model", STATE.model);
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
    els.activeAgentMeta.textContent = "Hãy chạy qua HTTP server (python3 -m http.server 8091).";
  }
}

init();
