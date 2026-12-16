// Trợ lý Điều hành AI — Công ty TNHH MTV TM DV Hoàng Cầu (MSDN: 3700789258)
// Chế độ Offline (tra cứu trực tiếp từ assistant_kb.json) & Gemini AI (tùy chọn).

const STATE = {
  kb: null,
  activeAgentId: "giam-doc-dieu-hanh",
  apiKey: localStorage.getItem("hc_tmdv_gemini_key") || "",
  model: localStorage.getItem("hc_tmdv_gemini_model") || "gemini-2.5-flash",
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
  if (n === null || n === undefined || Number.isNaN(Number(n))) return "Không có số liệu";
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
    const raw = lines[i];
    const line = raw.trimEnd();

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

function inlineFmt(text) {
  let s = escapeHtml(text);
  s = s.replace(/`([^`]+)`/g, "<code>$1</code>");
  s = s.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
  return s;
}

function normalize(str) {
  return (str || "")
    .toLowerCase()
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .replace(/đ/g, "d");
}

// =========================================================================
// OFFLINE QUERY ENGINE (ZERO-ASSUMPTION)
// =========================================================================
function answerOffline(query, agentId) {
  const q = normalize(query);
  const d = STATE.kb.data;
  const k9 = d.kqkd_thang_9_2026;
  const k10 = d.kqkd_thang_10_2026;

  // 1. Specific branch KQKD check
  const branchMap = [
    { keys: ["hc2", "hoang cau 2"], name: "HC2" },
    { keys: ["hc6", "hoang cau 6"], name: "HC6" },
    { keys: ["di an", "xanh di an", "xanh 365 di an"], name: "Xanh 365 - Dĩ An" },
    { keys: ["binh chieu", "xanh binh chieu"], name: "Xanh Bình Chiểu" },
    { keys: ["linh xuan", "xanh linh xuan"], name: "Xanh Linh Xuân" },
    { keys: ["van phong", "vp"], name: "VP" },
  ];

  // Check if user asks about "chi nhánh nào lãi/lỗ" or general KQKD comparison
  if (q.includes("chi nhanh nao") || q.includes("lai") || q.includes("lo") || q.includes("tai sao hc2") || q.includes("tai sao hc6")) {
    return buildBranchProfitComparison(k9, k10);
  }

  // Check if asking about TK 641
  if (q.includes("641") || q.includes("chi phi ban hang")) {
    return buildTk641Report(d.chi_phi_ban_hang_tk641);
  }

  // Check if asking about TK 642
  if (q.includes("642") || q.includes("chi phi quan ly")) {
    return buildTk642Report(d.chi_phi_quan_ly_tk642);
  }

  // Check if asking about Thu nhập khác / O2O / PT51 / Thưởng / Hoa hồng trả góp
  if (q.includes("thu nhap khac") || q.includes("o2o") || q.includes("pt 51") || q.includes("pt51") || q.includes("thuong chi tieu")) {
    return buildOtherIncomeReport(k10);
  }

  // Check if asking about Claim VinFast / Công nợ phải thu VF
  if (q.includes("claim") || q.includes("phai thu vf") || q.includes("phai thu vinfast") || q.includes("cong no vinfast")) {
    return buildVfClaimsReport(d.cong_no_phai_thu_vf);
  }

  // Check if asking about Bù tồn VinFast
  if (q.includes("bu ton") || q.includes("vin")) {
    return buildBuTonReport(d.bu_ton_vinfast_2026);
  }

  // Check if asking about TK 511 / Bán hàng / Trả góp / Nhân viên bán hàng
  if (q.includes("511") || q.includes("tra gop") || q.includes("ngan hang") || q.includes("nhan vien") || q.includes("hdsaison") || q.includes("homecredit")) {
    return build511Report(d.doanh_thu_chi_tiet_511);
  }

  // Check if asking about Tài sản / Nguồn vốn / Hàng tồn kho 10 tháng
  if (q.includes("tai san") || q.includes("nguon von") || q.includes("ton kho") || q.includes("10 thang")) {
    return buildTonKhoCnReport(d.ton_kho_cong_no_tai_san_2026);
  }

  // Check if asking about Tiền mặt / Quỹ 111
  if (q.includes("tien mat") || q.includes("111") || q.includes("thu chi") || q.includes("quy")) {
    return buildCashReport(d.thu_chi_tien_mat);
  }

  // Check if asking about Công nợ phải trả 331
  if (q.includes("331") || q.includes("phai tra") || q.includes("nha cung cap")) {
    return buildPayables331Report(d.cong_no_phai_tra_331);
  }

  // Check if asking about specific branch
  const matchedBranches = branchMap.filter((b) => b.keys.some((k) => q.includes(k)));
  if (matchedBranches.length > 0 && (q.includes("kqkd") || q.includes("doanh thu") || q.includes("chi tiet") || matchedBranches.length === 1)) {
    return buildBranchDetailReport(k9, k10, matchedBranches.map((b) => b.name));
  }

  // Default by agent
  if (agentId === "chi-phi-quy") return buildTk641Report(d.chi_phi_ban_hang_tk641);
  if (agentId === "cong-no-ton-kho") return buildVfClaimsReport(d.cong_no_phai_thu_vf);
  if (agentId === "ban-hang-511") return build511Report(d.doanh_thu_chi_tiet_511);

  return buildKqkdSummaryReport(k9, k10);
}

function buildKqkdSummaryReport(k9, k10) {
  const m9 = k9.key_metrics;
  const m10 = k10.key_metrics;
  const rows = [
    ["Tổng số lượng xe bán (chiếc)", "tong_so_luong_xe_ban", false],
    ["Tổng lượt xe vào dịch vụ", "tong_luot_xe_vao_dich_vu", false],
    ["Tổng doanh thu", "tong_doanh_thu", true],
    ["Tổng giá vốn", "tong_gia_von", true],
    ["Chi phí tài chính (Lãi vay)", "chi_phi_tai_chinh", true],
    ["Tổng chi phí (TK641 + TK642)", "tong_chi_phi", true],
    ["Tổng thu nhập khác", "tong_thu_nhap_khac", true],
    ["Lợi nhuận trước thuế", "loi_nhuan_truoc_thue", true],
    ["Lợi nhuận sau thuế", "loi_nhuan_sau_thue", true],
  ];

  let out = `## Kết quả Kinh doanh Quản trị — T09/2026 vs T10/2026\n\n`;
  out += `| Chỉ tiêu | Tháng 09/2026 | Tháng 10/2026 | Biến động |\n| :--- | ---: | ---: | ---: |\n`;
  for (const [label, key, isVnd] of rows) {
    const v9 = m9[key]?.TOTAL;
    const v10 = m10[key]?.TOTAL;
    let diffStr = "—";
    if (v9 != null && v10 != null) {
      const diff = v10 - v9;
      const sign = diff > 0 ? "+" : "";
      diffStr = isVnd ? `${sign}${fmtVnd(diff)}` : `${sign}${fmtNum(diff)}`;
    }
    out += `| ${label} | ${isVnd ? fmtVnd(v9) : fmtNum(v9)} | ${isVnd ? fmtVnd(v10) : fmtNum(v10)} | ${diffStr} |\n`;
  }
  out += `\nNguồn: Sheet \`KQKD\` (T9/2026) & \`KQKD \` (T10/2026) — File \`KQKD THÁNG 10.2026 điều chỉnh ok 1.xlsx\`.`;
  return out;
}

function buildBranchProfitComparison(k9, k10) {
  const m9 = k9.key_metrics;
  const m10 = k10.key_metrics;
  let out = `## Phân tích Lãi/Lỗ theo Chi nhánh — Tháng 10/2026\n\n`;
  out += `| Chi nhánh | SL Xe (T10) | Doanh thu (T10) | Chi phí 641+642 | Thu nhập khác | LNST T10/2026 | LNST T09/2026 |\n| :--- | ---: | ---: | ---: | ---: | ---: | ---: |\n`;
  for (const b of k10.branches) {
    out += `| **${b}** | ${fmtNum(m10.tong_so_luong_xe_ban?.[b])} | ${fmtVnd(m10.tong_doanh_thu?.[b])} | ${fmtVnd(m10.tong_chi_phi?.[b])} | ${fmtVnd(m10.tong_thu_nhap_khac?.[b])} | **${fmtVnd(m10.loi_nhuan_sau_thue?.[b])}** | ${fmtVnd(m9.loi_nhuan_sau_thue?.[b])} |\n`;
  }
  out += `\n- **Nhóm có lãi T10/2026:** Xanh Linh Xuân (+200,90 tr), Xanh 365 Dĩ An (+158,70 tr), Xanh Bình Chiểu (+95,48 tr), VP (+7,38 tr).\n`;
  out += `- **Nhóm lỗ T10/2026:** HC2 (-91,23 tr — giảm sâu so với lãi T9), HC6 (-21,76 tr). Lưu ý tại HC2, lợi nhuận gộp/xe bán lẻ T10 ghi nhận âm \`-3.504.508 đ/xe\` và sản lượng chỉ đạt 35 xe trong khi tổng chi phí 641+642 là 267,31 tr đ.\n`;
  out += `\nNguồn: Sheet \`KQKD\` & \`KQKD \`.`;
  return out;
}

function buildBranchDetailReport(k9, k10, branchNames) {
  const m10 = k10.key_metrics;
  let out = `## Chi tiết KQKD Tháng 10/2026: ${branchNames.join(", ")}\n\n`;
  out += `| Chỉ tiêu | ${branchNames.join(" | ")} |\n| :--- | ${branchNames.map(() => "---:").join(" | ")} |\n`;
  const list = [
    ["Số lượng xe bán", "tong_so_luong_xe_ban", false],
    ["Lượt xe dịch vụ", "tong_luot_xe_vao_dich_vu", false],
    ["Tổng doanh thu", "tong_doanh_thu", true],
    ["Doanh thu xe máy", "doanh_thu_xe_may", true],
    ["Doanh thu phụ tùng", "doanh_thu_phu_tung", true],
    ["Doanh thu dịch vụ", "doanh_thu_dich_vu", true],
    ["Tổng giá vốn", "tong_gia_von", true],
    ["Chi phí tài chính (lãi vay)", "chi_phi_tai_chinh", true],
    ["Tổng chi phí (641 + 642)", "tong_chi_phi", true],
    ["Tổng thu nhập khác", "tong_thu_nhap_khac", true],
    ["Lợi nhuận sau thuế", "loi_nhuan_sau_thue", true],
  ];
  for (const [label, key, isVnd] of list) {
    const vals = branchNames.map((b) => isVnd ? fmtVnd(m10[key]?.[b]) : fmtNum(m10[key]?.[b]));
    out += `| ${label} | ${vals.join(" | ")} |\n`;
  }
  out += `\nNguồn: Sheet \`KQKD \` (Tháng 10/2026).`;
  return out;
}

function buildOtherIncomeReport(k10) {
  const rows = k10.rows.filter((r) => r.section === "TỔNG THU NHẬP KHÁC" && r.has_numeric);
  let out = `## Chi tiết Thu nhập khác — Tháng 10/2026\n\n`;
  out += `| Khoản mục | Dĩ An | Bình Chiểu | Linh Xuân | HC6 | HC2 | TOTAL |\n| :--- | ---: | ---: | ---: | ---: | ---: | ---: |\n`;
  for (const r of rows) {
    const v = r.values;
    if ((v.TOTAL || 0) === 0 && r.chi_tieu !== "TỔNG THU NHẬP KHÁC") continue;
    out += `| ${r.chi_tieu} | ${fmtVnd(v["Xanh 365 - Dĩ An"])} | ${fmtVnd(v["Xanh Bình Chiểu"])} | ${fmtVnd(v["Xanh Linh Xuân"])} | ${fmtVnd(v.HC6)} | ${fmtVnd(v.HC2)} | **${fmtVnd(v.TOTAL)}** |\n`;
  }
  out += `\nNguồn: Sheet \`KQKD \` (dòng 101–120).`;
  return out;
}

function buildTk641Report(tk641) {
  let out = `## ${tk641.title}\n\n`;
  out += `| Danh mục | HC2 | HC6 | Xanh Dĩ An | Xanh BC | Xanh LX | TOTAL |\n| :--- | ---: | ---: | ---: | ---: | ---: | ---: |\n`;
  for (const r of tk641.rows) {
    const v = r.values;
    const isSL = r.danh_muc.toLowerCase().includes("số lượng xe");
    const f = (x) => isSL ? fmtNum(x) : fmtVnd(x);
    out += `| ${r.danh_muc} | ${f(v.HC2)} | ${f(v.HC6)} | ${f(v["Xanh 365 Dĩ An"])} | ${f(v["Xanh 365 Bình Chiểu"])} | ${f(v["Xanh 365 Linh Xuân"])} | **${f(v.TOTAL)}** |\n`;
  }
  out += `\nNguồn: Sheet \`TK641\`.`;
  return out;
}

function buildTk642Report(tk642) {
  let out = `## ${tk642.title}\n\n`;
  out += `| Diễn giải | Thuyết minh | Văn phòng |\n| :--- | :--- | ---: |\n`;
  for (const r of tk642.rows) {
    if (!r.dien_giai && r.so_tien == null) continue;
    out += `| ${r.dien_giai || "—"} | ${r.thuyet_minh || "—"} | ${fmtVnd(r.so_tien)} |\n`;
  }
  out += `\nNguồn: Sheet \`TK642\`.`;
  return out;
}

function buildVfClaimsReport(vf) {
  const s = vf.summary;
  let out = `## ${vf.title}\n\n`;
  out += `- **Tổng cộng Claim được trừ:** **${fmtVnd(s.tong_cong_duoc_tru)}**\n`;
  out += `- **Đã cấn trừ T10 + T1/2026:** ${fmtVnd(s.da_can_tru_t10_t1_2026)}\n`;
  out += `- **Còn lại phải thu từ VinFast:** **${fmtVnd(s.con_lai_phai_thu_tu_vf)}**\n`;
  if (s.can_thanh_toan_de_mo_don_14_11_2025) {
    out += `- **Lưu ý trên sheet:** Tổng số tiền NPP cần thanh toán để tiếp tục mở đơn tính đến 14/11/2025 là ${fmtVnd(s.can_thanh_toan_de_mo_don_14_11_2025)}.\n`;
  }
  const openClaims = vf.claims.filter((c) => (c.con_lai || 0) > 0);
  if (openClaims.length > 0) {
    out += `\n### Các khoản Claim còn dư phải thu (${openClaims.length} khoản)\n\n| Code | Nội dung | Số tiền | Còn lại |\n| :--- | :--- | ---: | ---: |\n`;
    openClaims.slice(0, 15).forEach((c) => {
      out += `| ${c.code || "—"} | ${c.noi_dung} | ${fmtVnd(c.so_tien)} | **${fmtVnd(c.con_lai)}** |\n`;
    });
  }
  out += `\nNguồn: Sheet \`BC CÔNG NỢ PHẢI THU VF \`.`;
  return out;
}

function buildBuTonReport(bt) {
  let out = `## ${bt.title}\n\n`;
  out += `- **Tổng số xe (VIN):** ${fmtNum(bt.total_vins)} xe\n`;
  out += `- **Tổng giá trị bù tồn (tính từ chi tiết):** **${fmtVnd(bt.calculated_total_bu_ton)}**\n`;
  out += `- **Số ghi nhận tại dòng tổng trên sheet:** ${fmtVnd(bt.sheet_reported_total)}\n\n`;
  out += `### Phân bổ theo Dòng xe\n\n| Dòng xe | Số lượng VIN | Giá trị bù tồn |\n| :--- | ---: | ---: |\n`;
  Object.entries(bt.by_model).forEach(([model, info]) => {
    out += `| ${model} | ${fmtNum(info.count)} | ${fmtVnd(info.amount)} |\n`;
  });
  out += `\n### Phân bổ theo Site\n\n| Site | Số lượng VIN | Giá trị bù tồn |\n| :--- | ---: | ---: |\n`;
  Object.entries(bt.by_site).forEach(([site, info]) => {
    out += `| ${site} | ${fmtNum(info.count)} | ${fmtVnd(info.amount)} |\n`;
  });
  out += `\nNguồn: Sheet \`bu ton2026\`.`;
  return out;
}

function build511Report(s511) {
  const t = s511.totals_vnd;
  let out = `## ${s511.title}\n\n`;
  out += `- **Tổng số giao dịch:** ${fmtNum(s511.total_transactions)} giao dịch\n`;
  out += `- **Tổng tiền xe:** ${fmtVnd(t.so_tien_xe)} | **Tiền đăng ký:** ${fmtVnd(t.so_tien_dang_ky)} | **Tổng tiền:** **${fmtVnd(t.tong_tien_xe)}**\n`;
  out += `- **Tổng tiền trả góp qua NH:** ${fmtVnd(t.tien_tra_gop)} | **Tiền phụ kiện:** ${fmtVnd(t.tien_phu_kien)}\n\n`;
  out += `### Theo Chi nhánh (từ mã chứng từ)\n\n| Chi nhánh | Số GD | Tiền xe | Tiền trả góp |\n| :--- | ---: | ---: | ---: |\n`;
  Object.entries(s511.by_store).forEach(([store, info]) => {
    out += `| ${store} | ${fmtNum(info.count)} | ${fmtVnd(info.tien_xe)} | ${fmtVnd(info.tien_tra_gop)} |\n`;
  });
  out += `\n### Theo Ngân hàng trả góp\n\n| Ngân hàng / Hình thức | Số GD | Tiền trả góp |\n| :--- | ---: | ---: |\n`;
  Object.entries(s511.by_bank).forEach(([bank, info]) => {
    out += `| ${bank} | ${fmtNum(info.count)} | ${fmtVnd(info.tien_tra_gop)} |\n`;
  });
  out += `\n### Top Nhân viên bán hàng (T10/2026)\n\n| Nhân viên | Số xe | Tiền xe | Phụ kiện |\n| :--- | ---: | ---: | ---: |\n`;
  s511.top_staff.slice(0, 10).forEach((s) => {
    out += `| ${s.staff} | ${fmtNum(s.count)} | ${fmtVnd(s.tien_xe)} | ${fmtVnd(s.tien_phu_kien)} |\n`;
  });
  out += `\nNguồn: Sheet \`511\`.`;
  return out;
}

function buildTonKhoCnReport(tk) {
  const keyRows = tk.rows.slice(0, 22);
  let out = `## ${tk.title}\n\n`;
  out += `| Chỉ tiêu | Tháng 10 | Tháng 9 | Tháng 8 | Tháng 1 |\n| :--- | ---: | ---: | ---: | ---: |\n`;
  keyRows.forEach((r) => {
    const m = r.monthly;
    out += `| ${r.chi_tieu} | ${fmtVnd(m["Tháng 10"])} | ${fmtVnd(m["Tháng 9"])} | ${fmtVnd(m["Tháng 8"])} | ${fmtVnd(m["Tháng 1"])} |\n`;
  });
  out += `\nNguồn: Sheet \`TỒN KHO -CN\`.`;
  return out;
}

function buildCashReport(cash) {
  let out = `## Nhật ký Thu - Chi Tiền mặt (TK 111)\n\n`;
  for (const key of ["thang_09_2026", "thang_02_2026", "thang_10_2025"]) {
    const c = cash[key];
    if (!c) continue;
    out += `### ${c.label}\n`;
    out += `- **Tồn đầu:** ${fmtVnd(c.opening_balance)} | **Tổng Thu:** ${fmtVnd(c.total_thu)} | **Tổng Chi:** ${fmtVnd(c.total_chi)} | **Tồn cuối:** **${fmtVnd(c.closing_balance)}** (${c.entries_count} bút toán)\n\n`;
  }
  out += `Nguồn: Sheets \`Sheet7\`, \`111\`, \`Sheet1\`.`;
  return out;
}

function buildPayables331Report(p331) {
  let out = `## ${p331.title}\n\n`;
  if (p331.total) {
    out += `- **Tổng số dư cuối kỳ phải trả:** **${fmtVnd(p331.total.cuoi_ky_co)}** (Đầu kỳ: ${fmtVnd(p331.total.dau_ky_co)})\n\n`;
  }
  out += `| Mã NCC | Tên Nhà cung cấp | Số dư cuối kỳ (Có) |\n| :--- | :--- | ---: |\n`;
  p331.suppliers.slice(0, 15).forEach((s) => {
    out += `| ${s.ma_ncc || "—"} | ${s.ten_ncc} | ${fmtVnd(s.cuoi_ky_co)} |\n`;
  });
  out += `\nNguồn: Sheet \`Sheet3\`.`;
  return out;
}

// =========================================================================
// GEMINI AI MODE (OPTIONAL)
// =========================================================================
async function askGemini(query, agent) {
  const compactContext = {
    company: STATE.kb.company,
    msdn: STATE.kb.msdn,
    source_file: STATE.kb.source_file,
    kqkd_thang_9_2026_key: STATE.kb.data.kqkd_thang_9_2026.key_metrics,
    kqkd_thang_10_2026_key: STATE.kb.data.kqkd_thang_10_2026.key_metrics,
    chi_phi_ban_hang_tk641: STATE.kb.data.chi_phi_ban_hang_tk641,
    chi_phi_quan_ly_tk642: STATE.kb.data.chi_phi_quan_ly_tk642,
    cong_no_phai_thu_vf_summary: STATE.kb.data.cong_no_phai_thu_vf.summary,
    bu_ton_vinfast_2026: STATE.kb.data.bu_ton_vinfast_2026,
    doanh_thu_chi_tiet_511: STATE.kb.data.doanh_thu_chi_tiet_511,
    cong_no_phai_tra_331: STATE.kb.data.cong_no_phai_tra_331,
  };

  const systemInstruction = [
    `Bạn là "${agent.role_title}" của ${STATE.kb.company} (MSDN: ${STATE.kb.msdn}).`,
    `Nhiệm vụ: ${agent.description}`,
    STATE.kb.zero_assumption_rule,
    `DỮ LIỆU THỰC TẾ:\n${JSON.stringify(compactContext)}`,
  ].join("\n\n");

  const url = `https://generativelanguage.googleapis.com/v1beta/models/${encodeURIComponent(STATE.model)}:generateContent?key=${encodeURIComponent(STATE.apiKey)}`;
  const res = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      systemInstruction: { parts: [{ text: systemInstruction }] },
      contents: [{ role: "user", parts: [{ text: query }] }],
      generationConfig: { temperature: 0.1 },
    }),
  });
  if (!res.ok) {
    const errText = await res.text();
    throw new Error(`Gemini API lỗi (${res.status}): ${errText.slice(0, 200)}`);
  }
  const data = await res.json();
  return data.candidates?.[0]?.content?.parts?.[0]?.text || "Không nhận được phản hồi từ Gemini.";
}

// =========================================================================
// UI CONTROLLER
// =========================================================================
function getActiveAgent() {
  return STATE.kb.agents.find((a) => a.agent_id === STATE.activeAgentId) || STATE.kb.agents[0];
}

function renderAgents() {
  els.agentList.innerHTML = "";
  STATE.kb.agents.forEach((a) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = `agent-item ${a.agent_id === STATE.activeAgentId ? "active" : ""}`;
    btn.innerHTML = `
      <span class="agent-icon">${a.icon}</span>
      <span>
        <span class="agent-name">${escapeHtml(a.short_name)}</span>
        <span class="agent-desc">${escapeHtml(a.description)}</span>
      </span>
    `;
    btn.addEventListener("click", () => selectAgent(a.agent_id));
    els.agentList.appendChild(btn);
  });
}

function renderQuickPrompts() {
  const agent = getActiveAgent();
  els.quickPrompts.innerHTML = "";
  (agent.quick_prompts || []).forEach((p) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "quick-prompt-btn";
    btn.textContent = p;
    btn.addEventListener("click", () => {
      els.userInput.value = p;
      handleSend();
      closeMobileSidebar();
    });
    els.quickPrompts.appendChild(btn);
  });
}

function selectAgent(agentId) {
  STATE.activeAgentId = agentId;
  const agent = getActiveAgent();
  els.activeAgentTitle.textContent = `${agent.icon} ${agent.role_title}`;
  els.activeAgentMeta.textContent = agent.description;
  renderAgents();
  renderQuickPrompts();
  renderChatHistory();
  closeMobileSidebar();
}

function renderChatHistory() {
  const agent = getActiveAgent();
  const history = STATE.historyByAgent[agent.agent_id] || [];
  els.chatMessages.innerHTML = "";
  if (history.length === 0) {
    const welcome = `Xin chào! Tôi là **${agent.role_title}** của **${STATE.kb.company}**.\n\n` +
      `Tôi đã ghi nhận toàn bộ dữ liệu từ \`${STATE.kb.source_file}\` (KQKD T9 & T10/2026, Tồn kho - Công nợ 10 tháng, TK 641/642, Claim VinFast, Bù tồn 845 VIN, Chi tiết bán hàng TK 511 và Quỹ tiền mặt TK 111).\n\n` +
      `Hãy chọn một gợi ý bên trái hoặc nhập câu hỏi của bạn.`;
    appendMessageDOM("bot", welcome, "Dữ liệu thực tế Offline");
  } else {
    history.forEach((m) => appendMessageDOM(m.role, m.text, m.meta));
  }
}

function appendMessageDOM(role, text, meta) {
  const div = document.createElement("div");
  div.className = `msg ${role}`;
  const bodyHtml = role === "bot" ? renderMarkdownLite(text) : `<p>${escapeHtml(text)}</p>`;
  div.innerHTML = `<div class="msg-bubble">${bodyHtml}${meta ? `<div class="msg-meta">${escapeHtml(meta)}</div>` : ""}</div>`;
  els.chatMessages.appendChild(div);
  els.chatMessages.scrollTop = els.chatMessages.scrollHeight;
}

async function handleSend() {
  const text = els.userInput.value.trim();
  if (!text) return;
  const agent = getActiveAgent();
  if (!STATE.historyByAgent[agent.agent_id]) STATE.historyByAgent[agent.agent_id] = [];

  els.userInput.value = "";
  STATE.historyByAgent[agent.agent_id].push({ role: "user", text, meta: "" });
  appendMessageDOM("user", text, "");

  els.sendBtn.disabled = true;
  try {
    let reply = "";
    let meta = "";
    if (STATE.apiKey) {
      reply = await askGemini(text, agent);
      meta = `Gemini (${STATE.model})`;
    } else {
      reply = answerOffline(text, agent.agent_id);
      meta = "Tra cứu Nội bộ (Offline)";
    }
    STATE.historyByAgent[agent.agent_id].push({ role: "bot", text: reply, meta });
    appendMessageDOM("bot", reply, meta);
  } catch (err) {
    const fallback = answerOffline(text, agent.agent_id);
    const msg = `⚠️ ${err.message}\n\n---\n\n${fallback}`;
    STATE.historyByAgent[agent.agent_id].push({ role: "bot", text: msg, meta: "Fallback Offline" });
    appendMessageDOM("bot", msg, "Fallback Offline");
  } finally {
    els.sendBtn.disabled = false;
  }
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
    localStorage.setItem("hc_tmdv_gemini_key", STATE.apiKey);
    updateModeBadge();
  });
  els.modelSelect.addEventListener("change", () => {
    STATE.model = els.modelSelect.value;
    localStorage.setItem("hc_tmdv_gemini_model", STATE.model);
    updateModeBadge();
  });
  els.clearChatBtn.addEventListener("click", () => {
    STATE.historyByAgent[STATE.activeAgentId] = [];
    renderChatHistory();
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
    els.activeAgentMeta.textContent = "Hãy chạy qua HTTP server (python3 -m http.server 8090).";
  }
}

init();
