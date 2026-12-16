(() => {
  const STORAGE_KEY_API = 'hcx365_gemini_api_key';
  const STORAGE_KEY_MODEL = 'hcx365_gemini_model';

  const COMPANY_QUICK_PROMPTS = {
    tmdv_xanh365: [
      'Tóm tắt KQKD Tháng 10/2026 so với Tháng 9/2026',
      'Chi tiết KQKD của Xanh 365 Linh Xuân, Dĩ An, Bình Chiểu T10/2026',
      'Tại sao HC2 và HC6 bị lỗ trong Tháng 10/2026?',
      'Chi tiết chi phí bán hàng TK 641 & TK 642 T10/2026',
      'Tình hình công nợ phải thu VinFast & Bù tồn 845 VIN',
      'Thống kê doanh số chi tiết TK 511 & trả góp ngân hàng T10/2026'
    ],
    oto_hoang_cau: [
      'Tóm tắt KQKD 9 tháng đầu năm 2026 của Ô Tô Hoàng Cầu',
      'So sánh hiệu quả 4 chi nhánh HC8, HC9, HC11, HC4 trong 9T/2026',
      'Tại sao Tháng 09/2026 toàn công ty bị lỗ -251 triệu đồng?',
      'Bảng phân bổ lãi vay theo tồn kho các chi nhánh T1–T9/2026',
      'Top các khoản chi phí hoạt động & Hoa hồng trả góp 9T/2026',
      'Đối chiếu công nợ nội bộ Ô Tô Hoàng Cầu <-> TMHC tháng 10/2026'
    ],
    vinatrade: [
      'Tổng hợp KQKD Vinatrade lũy kế 2025 – 2026 (đến Cont 30)',
      'Đối chiếu BCTC Năm 2025: Sổ Quản trị (QT), Tài chính (TC) và Nội bộ (NB)',
      'Chi tiết KQKD Năm 2026 từng Cont (Cont 18 đến Cont 30)',
      'Cơ cấu Chi phí Cont, Chi phí chung & Chi phí sửa kho 2026',
      'Bảng Cân đối kế toán & Lưu chuyển tiền tệ Vinatrade năm 2025',
      'Chi tiết Quyết định hoàn thuế GTGT số 10827/QĐ-TCS26-KDT (15,49 tỷ)'
    ]
  };

  let kb = null;
  let activeCompany = 'tmdv_xanh365';
  let activeModule = 'tmdv';
  let activeAgentId = 'giam-doc-dieu-hanh';
  const histories = {};

  const el = {
    sidebar: document.getElementById('sidebar'),
    backdrop: document.getElementById('sidebarBackdrop'),
    openSidebarBtn: document.getElementById('openSidebarBtn'),
    closeSidebarBtn: document.getElementById('closeSidebarBtn'),
    brandLogo: document.getElementById('brandLogo'),
    companySwitcher: document.getElementById('companySwitcher'),
    kpiStrip: document.getElementById('kpiStrip'),
    agentList: document.getElementById('agentList'),
    quickPrompts: document.getElementById('quickPrompts'),
    apiKeyInput: document.getElementById('apiKeyInput'),
    saveKeyBtn: document.getElementById('saveKeyBtn'),
    modelSelect: document.getElementById('modelSelect'),
    activeAgentTitle: document.getElementById('activeAgentTitle'),
    activeAgentMeta: document.getElementById('activeAgentMeta'),
    modeBadge: document.getElementById('modeBadge'),
    clearChatBtn: document.getElementById('clearChatBtn'),
    chatMessages: document.getElementById('chatMessages'),
    chatForm: document.getElementById('chatForm'),
    userInput: document.getElementById('userInput'),
    sendBtn: document.getElementById('sendBtn')
  };

  function fmtVnd(val) {
    if (val === null || val === undefined || Number.isNaN(Number(val))) {
      return 'Không công bố';
    }
    return Number(val).toLocaleString('vi-VN') + ' đ';
  }

  function escapeHtml(str) {
    return String(str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;');
  }

  function renderMarkdown(md) {
    const lines = escapeHtml(md).split('\n');
    let html = '';
    let inList = false;
    let inTable = false;

    const inlineFormat = (s) =>
      s
        .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
        .replace(/\*([^*]+)\*/g, '<em>$1</em>')
        .replace(/`([^`]+)`/g, '<code>$1</code>');

    for (let i = 0; i < lines.length; i++) {
      const line = lines[i].trimEnd();
      const trimmed = line.trim();

      // Table detection
      if (trimmed.startsWith('|') && trimmed.endsWith('|')) {
        if (inList) {
          html += '</ul>';
          inList = false;
        }
        const cells = trimmed.slice(1, -1).split('|').map((c) => c.trim());
        const isSeparator = cells.every((c) => /^:?-{2,}:?$/.test(c));
        if (isSeparator) continue;

        if (!inTable) {
          html += '<table><thead><tr>' + cells.map((c) => `<th>${inlineFormat(c)}</th>`).join('') + '</tr></thead><tbody>';
          inTable = true;
        } else {
          html += '<tr>' + cells.map((c) => `<td>${inlineFormat(c)}</td>`).join('') + '</tr>';
        }
        continue;
      } else if (inTable) {
        html += '</tbody></table>';
        inTable = false;
      }

      if (trimmed === '---') {
        if (inList) { html += '</ul>'; inList = false; }
        html += '<hr />';
      } else if (trimmed.startsWith('### ')) {
        if (inList) { html += '</ul>'; inList = false; }
        html += `<h3>${inlineFormat(trimmed.slice(4))}</h3>`;
      } else if (trimmed.startsWith('## ')) {
        if (inList) { html += '</ul>'; inList = false; }
        html += `<h2>${inlineFormat(trimmed.slice(3))}</h2>`;
      } else if (trimmed.startsWith('# ')) {
        if (inList) { html += '</ul>'; inList = false; }
        html += `<h1>${inlineFormat(trimmed.slice(2))}</h1>`;
      } else if (/^[-*•]\s+/.test(trimmed)) {
        if (!inList) { html += '<ul>'; inList = true; }
        html += `<li>${inlineFormat(trimmed.replace(/^[-*•]\s+/, ''))}</li>`;
      } else if (trimmed === '') {
        if (inList) { html += '</ul>'; inList = false; }
      } else {
        if (inList) { html += '</ul>'; inList = false; }
        html += `<p>${inlineFormat(trimmed)}</p>`;
      }
    }

    if (inList) html += '</ul>';
    if (inTable) html += '</tbody></table>';
    return html;
  }

  function getActiveAgent() {
    return kb.agents.find((a) => a.agent_id === activeAgentId) || kb.agents[0];
  }

  function updateModeBadge() {
    const hasKey = Boolean(localStorage.getItem(STORAGE_KEY_API));
    el.modeBadge.className = 'mode-badge ' + (hasKey ? 'gemini' : 'offline');
    el.modeBadge.textContent = hasKey
      ? `Chế độ: Gemini AI (${el.modelSelect.value})`
      : 'Chế độ: Tra cứu Nội bộ';
  }

  function getActiveAgent() {
    if (activeCompany === 'vinatrade') {
      const vd = kb.vinatrade_data || {};
      const tk = vd.tong_hop_kqkd || {};
      const tongHt = vd.tong_hop_hoan_thue || {};
      cards = [
        { label: 'DT 2025 (17 Cont)', value: fmtBillion(tk.doanh_thu_2025_qt), sub: `LNST: ${fmtBillion(tk.loi_nhuan_2025_qt)} (QT)` },
        { label: 'DT 2026 (Cont 18–30)', value: fmtBillion(tk.doanh_thu_2026_den_cont_30), sub: `${tk.so_cont_2026 || 0} Cont đã xuất` },
        { label: 'LN tạm tính 2026', value: fmtBillion(tk.loi_nhuan_tam_tinh_2026), cls: (tk.loi_nhuan_tam_tinh_2026 || 0) >= 0 ? 'positive' : 'negative', sub: `Lũy kế 2 năm: ${fmtBillion(tk.tong_loi_nhuan_luy_ke)}` },
        { label: 'Hoàn thuế GTGT 10827', value: fmtBillion(tongHt.tong_tien_duoc_hoan_vnd), cls: 'positive', sub: 'Kỳ Q2/2025–Q3/2026' }
      ];
    } else if (activeCompany === 'oto_hoang_cau') {
      return {
        agent_id: 'oto_hoang_cau',
        role_title: 'Trợ lý Dữ liệu — Công ty TNHH Ô Tô Xe Máy Hoàng Cầu',
        system_prompt:
          'Bạn là Trợ lý Điều hành AI chuyên trách của Công ty TNHH Ô Tô Xe Máy Hoàng Cầu (196 Nguyễn Trãi - P. Dĩ An - Tp. HCM). Chỉ trả lời dựa trên dữ liệu thực tế trong thư mục QUẢN LÝ CONG TY OTO HOÀNG CẦU.',
        description:
          'Tra cứu toàn bộ KQKD 9 tháng 2026 (HC8, HC9, HC11, HC4), phân bổ lãi vay & tồn kho, chi phí hoạt động, hoa hồng trả góp, CTKM Bản lĩnh Exciter, lịch thuê mặt bằng và công nợ nội bộ TMHC.'
      };
    }
    if (activeCompany === 'vinatrade') {
      return {
        agent_id: 'vinatrade',
        role_title: 'Trợ lý Dữ liệu — Công ty TNHH Xuất Nhập Khẩu Vinatrade',
        system_prompt:
          'Bạn là Trợ lý Điều hành AI chuyên trách của Công ty TNHH Xuất Nhập Khẩu Vinatrade (MST: 3703318842, 192 Nguyễn Trãi, Phường Dĩ An, TP Hồ Chí Minh). Chỉ trả lời dựa trên dữ liệu thực tế trong thư mục QUẢN LÝ CTY VINATRADE/DATA.',
        description:
          'Tra cứu hồ sơ pháp nhân Vinatrade (MST 3703318842), Quyết định hoàn thuế GTGT số 10827/QĐ-TCS26-KDT (15.485.492.909 đ), tài khoản ngân hàng nhận hoàn thuế (Techcombank 37386666) và kiểm kê dữ liệu DATA/.'
      };
    }
    return {
      agent_id: 'tmdv_xanh365',
      role_title: 'Trợ lý Dữ liệu — Công ty TNHH MTV TM DV Hoàng Cầu',
      system_prompt:
        'Bạn là Trợ lý Điều hành AI chuyên trách của Công ty TNHH MTV TM DV Hoàng Cầu (MSDN: 3700789258, bao gồm chuỗi Xanh 365). Chỉ trả lời dựa trên dữ liệu thực tế trong thư mục QUẢN LÝ CTY TMDV HOÀNG CẦU.',
      description:
        'Tra cứu toàn bộ KQKD T9 & T10/2026 (HC2, HC6, Xanh 365 Dĩ An, Bình Chiểu, Linh Xuân, VP), chi phí TK 641/642, công nợ Claim VinFast, bù tồn 845 VIN, bán hàng TK 511, quỹ tiền mặt TK 111 và công nợ NCC TK 331.'
    };
  }

  function fmtBillion(val) {
    if (val === null || val === undefined || Number.isNaN(Number(val))) return '—';
    const b = Number(val) / 1e9;
    if (Math.abs(b) >= 1) return b.toLocaleString('vi-VN', { maximumFractionDigits: 2 }) + ' tỷ';
    const m = Number(val) / 1e6;
    return m.toLocaleString('vi-VN', { maximumFractionDigits: 1 }) + ' triệu';
  }

  function renderKpiStrip() {
    if (!el.kpiStrip || !kb) return;
    let cards = [];
    if (activeCompany === 'vinatrade') {
      const vd = kb.vinatrade_data || {};
      const tk = vd.tong_hop_kqkd || {};
      const tongHt = vd.tong_hop_hoan_thue || {};
      cards = [
        { label: 'DT 2025 (17 Cont)', value: fmtBillion(tk.doanh_thu_2025_qt), sub: `LNST: ${fmtBillion(tk.loi_nhuan_2025_qt)} (QT)` },
        { label: 'DT 2026 (Cont 18–30)', value: fmtBillion(tk.doanh_thu_2026_den_cont_30), sub: `${tk.so_cont_2026 || 0} Cont đã xuất` },
        { label: 'LN tạm tính 2026', value: fmtBillion(tk.loi_nhuan_tam_tinh_2026), cls: (tk.loi_nhuan_tam_tinh_2026 || 0) >= 0 ? 'positive' : 'negative', sub: `Lũy kế 2 năm: ${fmtBillion(tk.tong_loi_nhuan_luy_ke)}` },
        { label: 'Hoàn thuế GTGT 10827', value: fmtBillion(tongHt.tong_tien_duoc_hoan_vnd), cls: 'positive', sub: 'Kỳ Q2/2025–Q3/2026' }
      ];
    } else if (activeCompany === 'oto_hoang_cau') {
      const s9 = kb.oto_data?.bcqt_2026?.summary_9m || {};
      const ic = kb.oto_data?.cong_no_noi_bo_tmhc || {};
      const lnst = s9.loi_nhuan_sau_thue || 0;
      cards = [
        { label: 'Doanh thu 9T/2026', value: fmtBillion(s9.tong_doanh_thu), sub: 'HC8 • HC9 • HC11 • HC4' },
        { label: 'LN Sau thuế 9T', value: fmtBillion(lnst), cls: lnst >= 0 ? 'positive' : 'negative', sub: 'Riêng T09: -251,2 triệu' },
        { label: 'Xe bán 9T/2026', value: `${Number(s9.sl_xe_ban || 0).toLocaleString('vi-VN')} xe`, sub: 'Bán lẻ & Bán sỉ' },
        { label: 'Ròng phải thu TMHC', value: fmtBillion(ic.oto_rong_phai_thu_t10), sub: 'Đối chiếu T10/2026' }
      ];
    } else {
      const k10 = kb.tmdv_data?.kqkd_thang_10_2026?.key_metrics || {};
      const vf = kb.tmdv_data?.cong_no_phai_thu_vf?.summary || {};
      const dt10 = k10.tong_doanh_thu?.TOTAL ?? k10.tong_doanh_thu;
      const lnst = k10.loi_nhuan_sau_thue?.TOTAL ?? k10.loi_nhuan_sau_thue ?? 0;
      const sl10 = k10.tong_so_luong_xe_ban?.TOTAL ?? k10.tong_sl_xe_ban ?? 0;
      const dv10 = k10.tong_luot_xe_vao_dich_vu?.TOTAL ?? k10.tong_luot_dich_vu ?? 0;
      const vfConLai = vf.con_lai_phai_thu_tu_vf ?? vf.con_lai_tong ?? vf.con_lai_phai_thu;
      cards = [
        { label: 'Doanh thu TMDV T10', value: fmtBillion(dt10), sub: 'TMDV & Xanh 365' },
        { label: 'LN Sau thuế T10', value: fmtBillion(lnst), cls: lnst >= 0 ? 'positive' : 'negative', sub: 'Xanh 365 lãi • HC2/HC6 lỗ' },
        { label: 'Xe bán T10/2026', value: `${Number(sl10).toLocaleString('vi-VN')} xe`, sub: `${Number(dv10).toLocaleString('vi-VN')} lượt DV` },
        { label: 'Claim VF còn phải thu', value: fmtBillion(vfConLai), sub: 'Bù tồn: 845 VIN' }
      ];
    }
    el.kpiStrip.innerHTML = cards.map((c) => `
      <div class="kpi-card">
        <span class="kpi-label">${escapeHtml(c.label)}</span>
        <span class="kpi-value ${c.cls || ''}">${escapeHtml(c.value)}</span>
        <span class="kpi-sub">${escapeHtml(c.sub)}</span>
      </div>
    `).join('');
  }

  function switchCompany(comp) {
    activeCompany = comp;
    document.body.setAttribute('data-company', comp);
    if (el.brandLogo) {
      el.brandLogo.textContent = comp === 'oto_hoang_cau' ? '🏍️' : (comp === 'vinatrade' ? '🚢' : '🏢');
    }
    if (el.companySwitcher) {
      el.companySwitcher.querySelectorAll('.company-card').forEach((btn) => {
        btn.classList.toggle('active', btn.dataset.company === comp);
      });
    }
    if (el.userInput) {
      el.userInput.placeholder =
        comp === 'oto_hoang_cau'
          ? 'Hỏi dữ liệu Ô Tô Hoàng Cầu (vd: KQKD 9 tháng, Tháng 09, HC8, HC11, Lãi vay, Chi phí, Công nợ TMHC...)'
          : comp === 'vinatrade'
            ? 'Hỏi dữ liệu Vinatrade (vd: Tổng quan, Hoàn thuế 10827, Tài khoản ngân hàng, Căn cứ pháp lý, Dữ liệu chưa có...)'
            : 'Hỏi dữ liệu CTY TMDV Hoàng Cầu (vd: KQKD tháng 10, HC2, Xanh Linh Xuân, TK 641, Bù tồn VinFast, TK 511...)';
    }
    switchModule(comp === 'oto_hoang_cau' ? 'oto' : (comp === 'vinatrade' ? 'vinatrade' : 'tmdv'));
  }

  function switchModule(mod) {
    activeModule = mod;
    activeAgentId = activeCompany;
    renderHeader();
    renderQuickPrompts();
    renderMessages();
    renderKpiStrip();
  }

  function renderAgents() {
    if (!el.agentList) return;
    el.agentList.innerHTML = '';
  }

  function renderHeader() {
    const agent = getActiveAgent();
    if (!agent) return;
    el.activeAgentTitle.textContent = agent.role_title;
    const modLabel =
      activeModule === 'oto'
        ? 'Nguồn: Thư mục QUẢN LÝ CONG TY OTO HOÀNG CẦU (9T/2026)'
        : activeModule === 'vinatrade'
          ? 'Nguồn: QUẢN LÝ CTY VINATRADE (BCTC 2025 QT/TC/NB • Cont 1–30 • QĐ 10827)'
          : 'Nguồn: Thư mục QUẢN LÝ CTY TMDV HOÀNG CẦU (Bao gồm Xanh 365 • T9–T10/2026)';
    el.activeAgentMeta.textContent = modLabel;
  }

  function renderQuickPrompts() {
    const list = COMPANY_QUICK_PROMPTS[activeCompany] || COMPANY_QUICK_PROMPTS.tmdv_xanh365;
    el.quickPrompts.innerHTML = '';
    for (const q of list) {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'quick-btn';
      btn.textContent = q;
      btn.addEventListener('click', () => {
        el.userInput.value = q;
        closeSidebarMobile();
        handleSubmit();
      });
      el.quickPrompts.appendChild(btn);
    }
  }

  function renderMessages() {
    const list = histories[activeAgentId] || [];
    el.chatMessages.innerHTML = '';
    if (list.length === 0) {
      const agent = getActiveAgent();
      const bullets = agent.responsibilities ? agent.responsibilities.map((r) => `- ${r}`) : (agent.description ? [`- ${agent.description}`] : []);
      const welcome = [
        `Xin chào! Tôi là **${agent.role_title}** (\`${agent.agent_id}\`).`,
        '',
        '**Phạm vi phụ trách:**',
        ...bullets,
        '',
        'Hãy chọn một **Gợi ý câu hỏi nhanh** bên trái hoặc nhập câu hỏi của bạn bên dưới.'
      ].join('\n');
      appendMessageDom('bot', agent.role_title, welcome);
      return;
    }
    for (const m of list) {
      appendMessageDom(m.role, m.sender, m.text);
    }
  }

  function appendMessageDom(role, sender, text) {
    const div = document.createElement('div');
    div.className = `msg ${role === 'user' ? 'user' : 'bot'}`;
    const body = role === 'user' ? `<p>${escapeHtml(text).replace(/\n/g, '<br>')}</p>` : renderMarkdown(text);
    div.innerHTML = `<div class="msg-sender"><span>${escapeHtml(sender)}</span></div><div class="msg-content">${body}</div>`;
    el.chatMessages.appendChild(div);
    el.chatMessages.scrollTop = el.chatMessages.scrollHeight;
  }

  // =========================================================================
  // OFFLINE ZERO-ASSUMPTION DATA ENGINE
  // =========================================================================
  function normalize(str) {
    return String(str || '')
      .toLowerCase()
      .normalize('NFD')
      .replace(/[\u0300-\u036f]/g, '')
      .replace(/đ/g, 'd');
  }

  function formatSalesReport(data) {
    const s = data.sales_records;
    const sum = s.summary;
    const rows = (s.showroom_breakdown || [])
      .map(
        (r) =>
          `| ${r.showroom_id} | ${r.target_units} | ${r.system_units} | ${r.verified_units} | ${r.ice_units} | ${r.ev_units} | ${fmtVnd(r.revenue)} | ${r.conversion_rate_percent}% |`
      )
      .join('\n');

    return [
      `### Báo cáo Doanh số Bán lẻ (Kỳ: ${s.period})`,
      `- **Mục tiêu toàn chuỗi:** ${sum.total_target_units} xe`,
      `- **Ghi nhận trên hệ thống (DMS):** ${sum.system_recorded_units} xe`,
      `- **Thực bán đã xác thực:** **${sum.verified_actual_units} xe** (Chênh lệch chưa xác thực/chờ hủy: ${sum.unverified_or_pending_cancellation} xe)`,
      `- **Doanh thu xác thực:** **${fmtVnd(sum.total_verified_revenue)}**`,
      `- **Cơ cấu:** Xe xăng ${sum.ice_sales_units} xe | Xe điện ${sum.ev_sales_units} xe (**${sum.ev_ratio_percent}%** EV)`,
      '',
      '| Showroom | Mục tiêu | Hệ thống | Thực bán | Xe xăng | Xe điện | Doanh thu | Tỷ lệ chốt |',
      '|---|---:|---:|---:|---:|---:|---:|---:|',
      rows,
      '',
      `*Nguồn dữ liệu: \`data/sales_records.json\` (kỳ ${s.period}).*`
    ].join('\n');
  }

  function formatShowrooms(data) {
    const rows = (data.showrooms || [])
      .map((s) => `| ${s.showroom_id} | ${s.name} | ${s.manager} | ${s.service_center ? 'Có' : 'Không'} | ${s.address} |`)
      .join('\n');
    return [
      '### Danh sách Showroom Hệ thống Hoàng Cầu & Xe Điện Xanh 365',
      '| Mã SR | Tên Showroom | Quản lý | Trạm DV | Địa chỉ |',
      '|---|---|---|---|---|',
      rows,
      '',
      '*Nguồn dữ liệu: `data/showrooms.json`.*'
    ].join('\n');
  }

  function formatInventoryGeneral(data) {
    const inv = data.inventory_records;
    const sum = inv.summary;
    const bat = sum.battery_health_status || {};
    return [
      `### Báo cáo Kiểm kê Kho & Sức khỏe Pin (Ngày kiểm kê: ${inv.audit_date})`,
      `- **Kiểm đếm vật lý:** ${sum.total_physical_count} xe | **WMS hệ thống:** ${sum.wms_system_count} xe (Chênh lệch: ${sum.system_discrepancy} xe)`,
      `- **Giải trình lệch kho:** ${sum.discrepancy_explanation}`,
      `- **Tổng vốn tồn kho:** ${fmtVnd(sum.total_frozen_capital_vnd)}`,
      `- **Hàng tồn > 45 ngày:** ${sum.aging_over_45_days_units} xe (${fmtVnd(sum.aging_over_45_days_value_vnd)})`,
      '',
      '**Tình trạng Pin xe điện lưu kho:**',
      `- Tổng xe điện trong kho: ${bat.total_ev_inventory} xe`,
      `- Pin tốt (>50% SOC): ${bat.soc_good_above_50pct} xe`,
      `- Pin cảnh báo (<30% SOC): ${bat.soc_warning_below_30pct} xe`,
      `- Pin nguy cấp (<15% SOC): **${bat.soc_critical_below_15pct} xe** — ${bat.action_taken}`,
      '',
      `*Nguồn dữ liệu: \`data/inventory_records.json\` (ngày ${inv.audit_date}).*`
    ].join('\n');
  }

  function formatVinFastInventory(data, qNorm) {
    const vf = data.vinfast_inventory_20261109;
    const records = vf.all_records || [];

    if (qNorm.includes('het hang') || qNorm.includes('ton = 0') || qNorm.includes('ton 0')) {
      const oos = records.filter((r) => r.stock === 0).slice(0, 25);
      const rows = oos.map((r) => `| ${r.code} | ${r.color} | ${r.stock} | ${r.retail_60d} | ${r.orders} |`).join('\n');
      return [
        `### Danh sách SKU VinFast Hết Hàng (tồn = 0) — Hiển thị ${oos.length}/${vf.out_of_stock_skus} SKU`,
        '| Dòng xe | Màu xe | Tồn | Bán lẻ 60d | Đặt hàng |',
        '|---|---|---:|---:|---:|',
        rows,
        '',
        `*Nguồn dữ liệu: \`data/vinfast_inventory_20261109.json\` (snapshot ${vf.snapshot_date}).*`
      ].join('\n');
    }

    // Check if user asks for a specific model name
    const tokens = qNorm.split(/\s+/).filter((t) => t.length >= 3 && !['ton', 'kho', 'vinfast', 'xe', 'dong', 'kiem', 'tra', 'theo', 'tim', 'gia'].includes(t));
    const matched = records.filter((r) => {
      const hay = normalize(`${r.code} ${r.vehicle_type} ${r.color}`);
      return tokens.some((t) => hay.includes(t));
    });

    if (matched.length > 0 && matched.length < records.length) {
      const slice = matched.slice(0, 25);
      const totalStock = matched.reduce((acc, r) => acc + (r.stock || 0), 0);
      const rows = slice
        .map((r) => `| ${r.code} | ${r.color} | ${r.stock} | ${r.inflows_60d} | ${r.retail_60d} | ${r.avg_days_in_inventory} | ${r.orders} |`)
        .join('\n');
      return [
        `### Tồn kho VinFast khớp truy vấn (${matched.length} SKU, tổng tồn: ${totalStock} xe)`,
        '| Mã xe | Màu | Tồn | Nhập 60d | Bán lẻ 60d | Ngày tồn TB | Đặt hàng |',
        '|---|---|---:|---:|---:|---:|---:|',
        rows,
        '',
        `*Nguồn dữ liệu: \`data/vinfast_inventory_20261109.json\` (snapshot ${vf.snapshot_date}).*`
      ].join('\n');
    }

    const topStock = [...records].sort((a, b) => (b.stock || 0) - (a.stock || 0)).slice(0, 12);
    const rows = topStock.map((r) => `| ${r.code} | ${r.color} | ${r.stock} | ${r.retail_60d} | ${r.orders} |`).join('\n');
    return [
      `### Tổng quan Tồn kho VinFast (Snapshot: ${vf.snapshot_date})`,
      `- **Tổng tồn kho:** **${vf.total_stock_units} xe** (${vf.total_models} dòng xe, ${vf.total_skus} SKU)`,
      `- **SKU còn hàng:** ${vf.in_stock_skus} | **SKU hết hàng:** ${vf.out_of_stock_skus}`,
      `- **Nhập 60 ngày:** ${vf.total_inflows_60d} xe | **Bán lẻ 60 ngày:** ${vf.total_retail_60d} xe`,
      '',
      '**Top 12 SKU tồn kho cao nhất:**',
      '| Mã xe | Màu | Tồn | Bán lẻ 60d | Đặt hàng |',
      '|---|---|---:|---:|---:|',
      rows,
      '',
      `*Nguồn dữ liệu: \`data/vinfast_inventory_20261109.json\` (snapshot ${vf.snapshot_date}).*`
    ].join('\n');
  }

  function formatVinFastPricing(data, qNorm) {
    const pm = data.vinfast_pricing_master;
    const sum = pm.summary_metrics || {};
    const models = Array.isArray(pm.models) ? pm.models : Object.values(pm.models || {});
    const tokens = qNorm.split(/\s+/).filter((t) => t.length >= 3 && !['gia', 'vinfast', 'bang', 'chiet', 'khau', 'nhap', 'dai', 'tra', 'cuu'].includes(t));
    const filtered = tokens.length
      ? models.filter((m) => tokens.some((t) => normalize(m.model_name).includes(t)))
      : [];
    const list = (filtered.length ? filtered : models).slice(0, 15);
    const rows = list
      .map(
        (m) =>
          `| ${m.model_name} | ${fmtVnd(m.listed_price_vnd)} | ${m.discount_percent !== null && m.discount_percent !== undefined ? m.discount_percent + '%' : 'Không công bố'} | ${fmtVnd(m.dealer_import_price_vnd)} |`
      )
      .join('\n');

    return [
      `### Bảng giá & Chiết khấu VinFast Master (Nguồn: ${pm.source_file || 'vinfast_pricing_master.json'})`,
      `- **Tổng dòng xe:** ${sum.total_models} (${sum.total_skus} SKU)`,
      `- **Tổng SL đặt Xanh 365:** ${sum.total_order_qty_xanh365} xe — **Tổng tiền:** ${fmtVnd(sum.total_order_amount_vnd)}`,
      `- **Trạng thái tỷ lệ đặt:** ${sum.order_ratio_status}`,
      '',
      '| Dòng xe | Giá niêm yết | Chiết khấu | Giá nhập đại lý |',
      '|---|---:|---:|---:|',
      rows,
      '',
      '*Nguồn dữ liệu: `data/vinfast_pricing_master.json`. Các mục ghi "Không công bố" là do bảng gốc không có số liệu.*'
    ].join('\n');
  }

  function formatServiceReport(data) {
    const sv = data.service_maintenance;
    const sum = sv.summary;
    const centers = (sv.service_centers || [])
      .map((c) => `| ${c.center_id} | ${c.location} | ${c.ro_count} | ${fmtVnd(c.revenue_vnd)} | ${c.csi_score} | ${c.avg_turnaround_hours}h |`)
      .join('\n');
    const issues = (sv.ev_technical_issues_analyzed || [])
      .map((i) => {
        const title = i.model || i.issue || 'Lỗi kỹ thuật';
        const freq = i.frequency !== undefined ? ` (${i.frequency} ca)` : '';
        const detail = i.description || i.root_cause || (i.solution ? `Giải pháp: ${i.solution}` : '');
        return `- **${title}${freq}:** ${detail || 'Chưa có mô tả chi tiết'}`;
      })
      .join('\n');

    return [
      `### Báo cáo Dịch vụ Kỹ thuật & Bảo hành (Kỳ: ${sv.period})`,
      `- **Tổng lệnh sửa chữa (RO):** ${sum.total_repair_orders} lượt`,
      `- **Tổng doanh thu dịch vụ:** ${fmtVnd(sum.total_service_revenue_vnd)} (Công: ${fmtVnd(sum.labor_revenue_vnd)}, Phụ tùng: ${fmtVnd(sum.spare_parts_revenue_vnd)})`,
      `- **Điểm hài lòng CSI TB:** **${sum.csi_score_average}** | **Sửa đúng ngay lần đầu:** ${sum.first_time_fix_rate_percent}% | **Bảo hành OEM:** ${sum.warranty_claims_oem_count} ca`,
      '',
      '| Mã trạm | Địa điểm | Số RO | Doanh thu | CSI | Thời gian TB |',
      '|---|---|---:|---:|---:|---:|',
      centers,
      issues ? '\n**Phân tích lỗi kỹ thuật xe điện:**\n' + issues : '',
      '',
      `*Nguồn dữ liệu: \`data/service_maintenance.json\` (kỳ ${sv.period}).*`
    ].join('\n');
  }

  function formatMarketingReport(data) {
    const mk = data.marketing_crm;
    const sum = mk.summary;
    const channels = (mk.channel_performance || [])
      .map((c) => `| ${c.channel} | ${fmtVnd(c.spend_vnd)} | ${c.leads} | ${fmtVnd(c.cpl_vnd)} | ${c.test_drives} | ${c.sales_converted} |`)
      .join('\n');

    return [
      `### Báo cáo Marketing & CRM (Kỳ: ${mk.period})`,
      `- **Ngân sách thực chi:** ${fmtVnd(sum.total_ad_spend_actual_vnd)} / ${fmtVnd(sum.total_ad_budget_allocated_vnd)}`,
      `- **Tổng Lead:** ${sum.total_leads_generated} (Chất lượng: ${sum.verified_qualified_leads} — ${sum.lead_qualification_rate_percent}%)`,
      `- **CPL trung bình:** ${fmtVnd(sum.cost_per_lead_vnd)}`,
      `- **Khách lái thử (Test drive):** ${sum.test_drive_participants} người | **Chuyển đổi mua:** ${sum.test_drive_to_sale_conversion_percent}% | **NPS:** ${sum.nps_score}`,
      '',
      '| Kênh | Chi phí | Leads | CPL | Lái thử | Đơn chốt |',
      '|---|---:|---:|---:|---:|---:|',
      channels,
      '',
      `*Nguồn dữ liệu: \`data/marketing_crm.json\` (kỳ ${mk.period}).*`
    ].join('\n');
  }

  function formatWebsiteProducts(data) {
    const wp = data.website_products;
    const rows = (wp.products || [])
      .map((p) => {
        const listed = p.pricing?.listed_price ?? p.pricing?.listed_price_vnd;
        return `| ${p.product_id} | ${p.product_name} | ${p.brand} | ${p.category} | ${fmtVnd(listed)} |`;
      })
      .join('\n');
    return [
      `### Dữ liệu Sản phẩm Website (Đồng bộ: ${wp.last_synced_at})`,
      `- **Trạng thái kiểm định:** ${wp.audit_status}`,
      '',
      '| Mã SP | Tên sản phẩm | Hãng | Phân loại | Giá niêm yết |',
      '|---|---|---|---|---:|',
      rows,
      '',
      `*Nguồn dữ liệu: \`data/website_products.json\`.*`
    ].join('\n');
  }

  function formatMarketResearch(data) {
    const mr = data.market_research_southern_intelligence;
    const sv = data.market_intelligence_survey;
    const comps = (sv.market_comparisons || []).slice(0, 8)
      .map((c) => `- **${c.model || c.segment || 'So sánh'}:** ${c.notes || c.finding || JSON.stringify(c).slice(0, 180)}`)
      .join('\n');

    return [
      `### Nghiên cứu Thị trường Miền Nam & Đối thủ`,
      `- **Thị trường mục tiêu:** ${mr.target_market} (Kỳ: ${mr.period})`,
      `- **Thời điểm kiểm định:** ${mr.audit_timestamp}`,
      `- **Đảm bảo Zero-Assumption:** ${mr.zero_assumption_guarantee}`,
      '',
      '**Dữ liệu khảo sát đối thủ (`market_intelligence_survey.json`):**',
      comps || 'Không có mục so sánh chi tiết.',
      '',
      '*Nguồn dữ liệu: `data/market_research_southern_intelligence.json`, `data/market_intelligence_survey.json`.*'
    ].join('\n');
  }

  function answerTmdvOffline(query, agent) {
    const q = normalize(query);
    const d = kb.tmdv_data || {};
    const k9 = d.kqkd_thang_9_2026;
    const k10 = d.kqkd_thang_10_2026;
    if (!k9 || !k10) return 'Chưa có dữ liệu Cty TMDV Hoàng Cầu trong `chatbot_kb.json`.';

    const fmtN = (v) => (v === null || v === undefined ? '—' : Number(v).toLocaleString('vi-VN', { maximumFractionDigits: 0 }));

    if (q.includes('641') || q.includes('chi phi ban hang')) {
      const tk = d.chi_phi_ban_hang_tk641;
      let out = `### ${tk.title}\n\n| Danh mục | HC2 | HC6 | Xanh Dĩ An | Xanh BC | Xanh LX | TOTAL |\n|---|---:|---:|---:|---:|---:|---:|\n`;
      for (const r of tk.rows) {
        const v = r.values;
        const isSL = r.danh_muc.toLowerCase().includes('số lượng xe');
        const f = (x) => (isSL ? fmtN(x) : fmtVnd(x));
        out += `| ${r.danh_muc} | ${f(v.HC2)} | ${f(v.HC6)} | ${f(v['Xanh 365 Dĩ An'])} | ${f(v['Xanh 365 Bình Chiểu'])} | ${f(v['Xanh 365 Linh Xuân'])} | **${f(v.TOTAL)}** |\n`;
      }
      return out + `\n*Nguồn: Sheet \`TK641\` (${kb.tmdv_meta?.source_file}).*`;
    }

    if (q.includes('642') || q.includes('chi phi quan ly')) {
      const tk = d.chi_phi_quan_ly_tk642;
      let out = `### ${tk.title}\n\n| Diễn giải | Thuyết minh | Văn phòng |\n|---|---|---:|\n`;
      for (const r of tk.rows) {
        if (!r.dien_giai && r.so_tien == null) continue;
        out += `| ${r.dien_giai || '—'} | ${r.thuyet_minh || '—'} | ${fmtVnd(r.so_tien)} |\n`;
      }
      return out + `\n*Nguồn: Sheet \`TK642\`.*`;
    }

    if (q.includes('thu nhap khac') || q.includes('o2o') || q.includes('pt 51') || q.includes('pt51') || q.includes('thuong chi tieu')) {
      const rows = k10.rows.filter((r) => r.section === 'TỔNG THU NHẬP KHÁC' && r.has_numeric);
      let out = `### Chi tiết Thu nhập khác — Tháng 10/2026\n\n| Khoản mục | Dĩ An | Bình Chiểu | Linh Xuân | HC6 | HC2 | TOTAL |\n|---|---:|---:|---:|---:|---:|---:|\n`;
      for (const r of rows) {
        const v = r.values;
        if ((v.TOTAL || 0) === 0 && r.chi_tieu !== 'TỔNG THU NHẬP KHÁC') continue;
        out += `| ${r.chi_tieu} | ${fmtVnd(v['Xanh 365 - Dĩ An'])} | ${fmtVnd(v['Xanh Bình Chiểu'])} | ${fmtVnd(v['Xanh Linh Xuân'])} | ${fmtVnd(v.HC6)} | ${fmtVnd(v.HC2)} | **${fmtVnd(v.TOTAL)}** |\n`;
      }
      return out + `\n*Nguồn: Sheet \`KQKD \`.*`;
    }

    if (q.includes('claim') || q.includes('phai thu')) {
      const s = d.cong_no_phai_thu_vf.summary;
      return [
        `### ${d.cong_no_phai_thu_vf.title}`,
        `- **Tổng cộng Claim được trừ:** **${fmtVnd(s.tong_cong_duoc_tru)}**`,
        `- **Đã cấn trừ T10 + T1/2026:** ${fmtVnd(s.da_can_tru_t10_t1_2026)}`,
        `- **Còn lại phải thu từ VinFast:** **${fmtVnd(s.con_lai_phai_thu_tu_vf)}**`,
        `*Nguồn: Sheet \`BC CÔNG NỢ PHẢI THU VF \`.*`
      ].join('\n');
    }

    if (q.includes('bu ton')) {
      const bt = d.bu_ton_vinfast_2026;
      let out = `### ${bt.title}\n- **Tổng số xe (VIN):** ${fmtN(bt.total_vins)} xe\n- **Tổng giá trị bù tồn (tính từ chi tiết):** **${fmtVnd(bt.calculated_total_bu_ton)}** (Dòng tổng trên sheet: ${fmtVnd(bt.sheet_reported_total)})\n\n| Dòng xe | Số lượng VIN | Giá trị bù tồn |\n|---|---:|---:|\n`;
      Object.entries(bt.by_model).forEach(([m, info]) => {
        out += `| ${m} | ${fmtN(info.count)} | ${fmtVnd(info.amount)} |\n`;
      });
      return out + `\n*Nguồn: Sheet \`bu ton2026\`.*`;
    }

    if (q.includes('511') || q.includes('tra gop') || q.includes('ngan hang') || q.includes('nhan vien')) {
      const s511 = d.doanh_thu_chi_tiet_511;
      const t = s511.totals_vnd;
      let out = `### ${s511.title}\n- **Tổng giao dịch:** ${fmtN(s511.total_transactions)} | **Tiền xe:** ${fmtVnd(t.so_tien_xe)} | **Đăng ký:** ${fmtVnd(t.so_tien_dang_ky)} | **Trả góp NH:** ${fmtVnd(t.tien_tra_gop)} | **Phụ kiện:** ${fmtVnd(t.tien_phu_kien)}\n\n`;
      out += `| Chi nhánh | Số GD | Tiền xe | Tiền trả góp |\n|---|---:|---:|---:|\n`;
      Object.entries(s511.by_store).forEach(([st, info]) => {
        out += `| ${st} | ${fmtN(info.count)} | ${fmtVnd(info.tien_xe)} | ${fmtVnd(info.tien_tra_gop)} |\n`;
      });
      out += `\n| Ngân hàng / Hình thức | Số GD | Tiền trả góp |\n|---|---:|---:|\n`;
      Object.entries(s511.by_bank).forEach(([bk, info]) => {
        out += `| ${bk} | ${fmtN(info.count)} | ${fmtVnd(info.tien_tra_gop)} |\n`;
      });
      return out + `\n*Nguồn: Sheet \`511\`.*`;
    }

    if (q.includes('tai san') || q.includes('nguon von') || q.includes('ton kho') || q.includes('10 thang')) {
      const tk = d.ton_kho_cong_no_tai_san_2026;
      let out = `### ${tk.title}\n\n| Chỉ tiêu | Tháng 10 | Tháng 9 | Tháng 8 | Tháng 1 |\n|---|---:|---:|---:|---:|\n`;
      tk.rows.slice(0, 20).forEach((r) => {
        out += `| ${r.chi_tieu} | ${fmtVnd(r.monthly['Tháng 10'])} | ${fmtVnd(r.monthly['Tháng 9'])} | ${fmtVnd(r.monthly['Tháng 8'])} | ${fmtVnd(r.monthly['Tháng 1'])} |\n`;
      });
      return out + `\n*Nguồn: Sheet \`TỒN KHO -CN\`.*`;
    }

    if (q.includes('tien mat') || q.includes('111') || q.includes('thu chi')) {
      const cash = d.thu_chi_tien_mat;
      let out = `### Nhật ký Thu - Chi Tiền mặt (TK 111)\n\n`;
      for (const k of ['thang_09_2026', 'thang_02_2026', 'thang_10_2025']) {
        const c = cash[k];
        if (c) out += `- **${c.label}:** Tồn đầu ${fmtVnd(c.opening_balance)} | Thu ${fmtVnd(c.total_thu)} | Chi ${fmtVnd(c.total_chi)} | Tồn cuối **${fmtVnd(c.closing_balance)}**\n`;
      }
      return out + `\n*Nguồn: Sheets \`Sheet7\`, \`111\`, \`Sheet1\`.*`;
    }

    if (q.includes('chi nhanh') || q.includes('lai') || q.includes('lo') || q.includes('linh xuan') || q.includes('di an') || q.includes('binh chieu') || q.includes('hc2') || q.includes('hc6')) {
      const m9 = k9.key_metrics;
      const m10 = k10.key_metrics;
      let out = `### Phân tích Lãi/Lỗ theo Chi nhánh — Tháng 10/2026\n\n| Chi nhánh | SL Xe (T10) | Doanh thu (T10) | Chi phí 641+642 | Thu nhập khác | LNST T10/2026 | LNST T09/2026 |\n|---|---:|---:|---:|---:|---:|---:|\n`;
      for (const b of k10.branches) {
        out += `| **${b}** | ${fmtN(m10.tong_so_luong_xe_ban?.[b])} | ${fmtVnd(m10.tong_doanh_thu?.[b])} | ${fmtVnd(m10.tong_chi_phi?.[b])} | ${fmtVnd(m10.tong_thu_nhap_khac?.[b])} | **${fmtVnd(m10.loi_nhuan_sau_thue?.[b])}** | ${fmtVnd(m9.loi_nhuan_sau_thue?.[b])} |\n`;
      }
      return out + `\n*Nguồn: Sheet \`KQKD\` & \`KQKD \`.*`;
    }

    // Default TMDV summary: T9 vs T10
    const m9 = k9.key_metrics;
    const m10 = k10.key_metrics;
    const rows = [
      ['Tổng số lượng xe bán (chiếc)', 'tong_so_luong_xe_ban', false],
      ['Tổng lượt xe vào dịch vụ', 'tong_luot_xe_vao_dich_vu', false],
      ['Tổng doanh thu', 'tong_doanh_thu', true],
      ['Tổng giá vốn', 'tong_gia_von', true],
      ['Tổng chi phí (TK641 + TK642)', 'tong_chi_phi', true],
      ['Tổng thu nhập khác', 'tong_thu_nhap_khac', true],
      ['Lợi nhuận sau thuế', 'loi_nhuan_sau_thue', true]
    ];
    let out = `### Kết quả Kinh doanh TMDV Hoàng Cầu — T09 vs T10/2026\n\n| Chỉ tiêu | Tháng 09/2026 | Tháng 10/2026 |\n|---|---:|---:|\n`;
    for (const [label, key, isVnd] of rows) {
      out += `| ${label} | ${isVnd ? fmtVnd(m9[key]?.TOTAL) : fmtN(m9[key]?.TOTAL)} | ${isVnd ? fmtVnd(m10[key]?.TOTAL) : fmtN(m10[key]?.TOTAL)} |\n`;
    }
    return out + `\n*Nguồn: ${kb.tmdv_meta?.source_file}.*`;
  }

  function answerAuditOffline(query) {
    const q = normalize(query);
    const fa = kb.data.financial_audit_2026_9m;
    const vc = kb.data.vinfast_dealer_contracts_master;

    if (q.includes('hop dong') || q.includes('2025') || q.includes('2026') || q.includes('phat') || q.includes('bao lanh')) {
      if (!vc) return 'Chưa có dữ liệu đối chiếu Hợp đồng VinFast.';
      const c25 = vc.contracts?.['2025'] || {};
      const c26 = vc.contracts?.['2026'] || {};
      return [
        `### Đối chiếu Hợp đồng ĐLPP VinFast 2025 vs 2026`,
        `- **HĐ 2025:** ${c25.title || 'HĐ ĐLPP 2025'} (${c25.effective_date || 'Không công bố'})`,
        `- **HĐ 2026:** ${c26.title || 'HĐ ĐLPP 2026'} (${c26.effective_date || 'Không công bố'})`,
        `- **Số điểm khác biệt trọng yếu đã ghi nhận:** ${(vc.key_differences || []).length} mục`,
        '',
        ...(vc.key_differences || []).slice(0, 8).map((d) => `- **${d.topic || d.clause || 'Điều khoản'}:** ${d.summary || d.change || JSON.stringify(d)}`),
        '',
        `*Nguồn: \`data/vinfast_dealer_contracts_master.json\`.*`
      ].join('\n');
    }

    if (!fa) return 'Chưa có dữ liệu Thẩm định KQKD 9 tháng 2026.';
    if (q.includes('bat thuong') || q.includes('tiep khach') || q.includes('hc8')) {
      return [
        `### Các điểm bất thường trọng yếu — Thẩm định KQKD 9T/2026`,
        ...(fa.critical_anomalies || []).map((a) => `- **[${a.id}] ${a.title}:** ${fmtVnd(a.amount_vnd)} — ${a.risk || a.detail || ''}`),
        '',
        `*Nguồn: \`data/financial_audit_2026_9m.json\`.*`
      ].join('\n');
    }

    const pnl = fa.store_pnl_9m_vnd || {};
    const units = fa.units_sold_9m?.by_store || {};
    let out = `### Thẩm định KQKD 9 Tháng 2026 — ${fa.metadata?.company || ''}\n- **Tổng xe bán 9 tháng:** ${fa.units_sold_9m?.total_company || 0} xe\n\n| Chi nhánh | SL Xe | Doanh thu | Lãi gộp | Chi phí | Lãi vay | LNST |\n|---|---:|---:|---:|---:|---:|---:|\n`;
    for (const [st, v] of Object.entries(pnl)) {
      out += `| **${st}** | ${units[st] || '—'} | ${fmtVnd(v.revenue)} | ${fmtVnd(v.gross_profit)} | ${fmtVnd(v.opex)} | ${fmtVnd(v.interest_expense)} | **${fmtVnd(v.eat)}** |\n`;
    }
    return out + `\n*Nguồn: \`data/financial_audit_2026_9m.json\`.*`;
  }

  function answerOtoOffline(query) {
    const q = normalize(query);
    const d = kb.oto_data;
    if (!d || !d.bcqt_2026) return 'Chưa có dữ liệu Công ty Ô Tô Hoàng Cầu trong chatbot_kb.json.';
    const bcqt = d.bcqt_2026;
    const s9 = bcqt.summary_9m;

    const branchMatch = q.match(/\b(hc\s?8|hc\s?9|hc\s?11|hc\s?4|hc\s?10)\b/);
    if (branchMatch && !q.includes('so sanh') && !q.includes('tat ca') && !q.includes('lai vay') && !q.includes('4 chi nhanh')) {
      const bKey = branchMatch[1].replace(/\s+/g, '').toUpperCase();
      const bInfo = bcqt.branch_9m_summary[bKey];
      if (bInfo) {
        let out = `### Báo cáo Chi nhánh ${bKey} — Lũy kế 9 Tháng 2026\n\n`;
        out += `| Chỉ tiêu | Giá trị 9T/2026 |\n|---|---:|\n`;
        out += `| Tổng SL xe bán | ${Number(bInfo.sl_xe_ban || 0).toLocaleString('vi-VN')} xe (Lẻ: ${Number(bInfo.sl_ban_le || 0).toLocaleString('vi-VN')} • Sỉ: ${Number(bInfo.sl_ban_si || 0).toLocaleString('vi-VN')}) |\n`;
        out += `| Tổng Doanh thu | ${fmtVnd(bInfo.tong_doanh_thu)} |\n`;
        out += `| Tổng Giá vốn | ${fmtVnd(bInfo.tong_gia_von)} |\n`;
        out += `| Lợi nhuận gộp | ${fmtVnd(bInfo.tong_loi_nhuan_gop)} |\n`;
        out += `| Lãi vay phân bổ | ${fmtVnd(bInfo.lai_vay)} |\n`;
        out += `| Tổng Chi phí | ${fmtVnd(bInfo.tong_chi_phi)} |\n`;
        out += `| Thu nhập khác | ${fmtVnd(bInfo.tong_thu_nhap_khac)} |\n`;
        out += `| **LN Sau thuế** | **${fmtVnd(bInfo.loi_nhuan_sau_thue)}** |\n\n`;
        out += `| Tháng | SL Xe | Doanh thu | Chi phí | Thu nhập khác | LN Sau thuế |\n|---|---:|---:|---:|---:|---:|\n`;
        bcqt.active_months.forEach((m) => {
          const bm = bcqt.monthly_summary[m].by_branch[bKey];
          if (bm) {
            out += `| T${m} | ${bm.sl_xe} | ${fmtVnd(bm.doanh_thu)} | ${fmtVnd(bm.tong_chi_phi)} | ${fmtVnd(bm.thu_nhap_khac)} | **${fmtVnd(bm.loi_nhuan_sau_thue)}** |\n`;
          }
        });
        return out;
      }
    }

    const monthMatch = q.match(/(?:thang|t)\s*0?(\d{1,2})\b/);
    if (monthMatch && !q.includes('9 thang') && !q.includes('tu t01') && !q.includes('10 thang') && !q.includes('cong no') && !q.includes('lai vay')) {
      const mNum = parseInt(monthMatch[1], 10);
      if (mNum >= 10 && mNum <= 12) {
        return `### KQKD Tháng ${String(mNum).padStart(2, '0')}/2026 — Ô Tô Hoàng Cầu\n\n- **Trạng thái:** **Chưa có số liệu thực tế** trong \`KQKD QT HC8, HC9, HC11 NĂM 2026.xlsx\` (cột Tháng ${String(mNum).padStart(2, '0')} đang để \`0\` / \`#VALUE!\`).`;
      }
      if (mNum >= 1 && mNum <= 9) {
        const mKey = String(mNum).padStart(2, '0');
        const ms = bcqt.monthly_summary[mKey];
        let out = `### KQKD Quản trị Tháng ${mKey}/2026 — Ô Tô Hoàng Cầu\n\n`;
        out += `- **SL xe bán:** ${ms.sl_xe_ban} xe | **Doanh thu:** ${fmtVnd(ms.tong_doanh_thu)} | **LN gộp:** ${fmtVnd(ms.tong_loi_nhuan_gop)}\n`;
        out += `- **Chi phí:** ${fmtVnd(ms.tong_chi_phi)} (Lãi vay: ${fmtVnd(ms.lai_vay)}) | **Thu nhập khác:** ${fmtVnd(ms.tong_thu_nhap_khac)} | **LNST:** **${fmtVnd(ms.loi_nhuan_sau_thue)}**\n\n`;
        out += `| Chi nhánh | SL Xe | Doanh thu | Chi phí | Thu nhập khác | LN Sau thuế |\n|---|---:|---:|---:|---:|---:|\n`;
        Object.entries(ms.by_branch).forEach(([b, info]) => {
          out += `| **${b}** | ${info.sl_xe} | ${fmtVnd(info.doanh_thu)} | ${fmtVnd(info.tong_chi_phi)} | ${fmtVnd(info.thu_nhap_khac)} | **${fmtVnd(info.loi_nhuan_sau_thue)}** |\n`;
        });
        return out;
      }
    }

    if (q.includes('lai vay') || q.includes('ton kho')) {
      let out = `### Bảng Phân bổ Lãi vay theo Tồn kho (T01 – T09/2026)\n\n`;
      out += `| Tháng | Tổng Tồn kho | Tổng Lãi vay | HC8 | HC9 | HC11 | HC4 |\n|---|---:|---:|---:|---:|---:|---:|\n`;
      d.phan_bo_lai_vay_2026.forEach((row) => {
        out += `| **T${row.month}.26** | ${fmtVnd(row.tong_ton_kho)} | **${fmtVnd(row.tong_lai_vay)}** | ${fmtVnd(row.branches.HC8?.lai_vay)} | ${fmtVnd(row.branches.HC9?.lai_vay)} | ${fmtVnd(row.branches.HC11?.lai_vay)} | ${fmtVnd(row.branches.HC4?.lai_vay)} |\n`;
      });
      return out;
    }

    if (q.includes('chi phi') || q.includes('luong') || q.includes('quang cao')) {
      let out = `### Top Khoản mục Chi phí Hoạt động 9T/2026 (Tổng: ${fmtVnd(s9.tong_chi_phi)})\n\n`;
      out += `| Khoản mục | Lũy kế 9T | HC8 | HC9 | HC11 | HC4 |\n|---|---:|---:|---:|---:|---:|\n`;
      bcqt.expenses_9m.filter((e) => e.total_9m > 0).slice(0, 15).forEach((e) => {
        out += `| ${e.chi_tieu} | **${fmtVnd(e.total_9m)}** | ${fmtVnd(e.by_branch_9m.HC8)} | ${fmtVnd(e.by_branch_9m.HC9)} | ${fmtVnd(e.by_branch_9m.HC11)} | ${fmtVnd(e.by_branch_9m.HC4)} |\n`;
      });
      return out;
    }

    if (q.includes('hoa hong') || q.includes('tra gop') || q.includes('thu nhap khac') || q.includes('ban linh') || q.includes('ctkm')) {
      let out = `### Thu nhập khác & Hoa hồng Trả góp 9T/2026 (Tổng: ${fmtVnd(s9.tong_thu_nhap_khac)})\n\n`;
      out += `| Khoản mục | Lũy kế 9T/2026 |\n|---|---:|\n`;
      bcqt.other_income_9m.forEach((it) => { out += `| ${it.chi_tieu} | ${fmtVnd(it.total_9m)} |\n`; });
      const ctkm = d.ctkm_ban_linh_exciter;
      out += `\n### CTKM "${ctkm.ten_chuong_trinh}" (${ctkm.so_phieu} phiếu — ${fmtVnd(ctkm.tong_tien_chi)})\n\n`;
      out += `| Ngày | Chứng từ | Khách hàng | Số tiền |\n|---|---|---|---:|\n`;
      ctkm.vouchers.forEach((v) => { out += `| ${v.ngay_chung_tu} | ${v.so_chung_tu} | ${v.khach_hang} | ${fmtVnd(v.so_tien)} |\n`; });
      return out;
    }

    if (q.includes('cong no') || q.includes('tmhc') || q.includes('noi bo')) {
      const ic = d.cong_no_noi_bo_tmhc;
      let out = `### Công nợ Nội bộ: Ô Tô Hoàng Cầu ↔ TM DV Hoàng Cầu (T10/2026)\n\n`;
      out += `- **Ô Tô phải thu từ TMHC:** **${fmtVnd(ic.oto_phai_thu_tu_tmhc_t10)}**\n`;
      out += `- **Ô Tô phải trả cho TMHC:** **${fmtVnd(ic.oto_phai_tra_cho_tmhc_t10)}**\n`;
      out += `- **Ròng Ô Tô còn phải thu TMHC:** **${fmtVnd(ic.oto_rong_phai_thu_t10)}**\n\n`;
      out += `| Khoản mục | T08/2026 | T09/2026 | T10/2026 |\n|---|---:|---:|---:|\n`;
      ic.items.forEach((it) => { out += `| ${it.mo_ta} | ${fmtVnd(it.by_month['08'])} | ${fmtVnd(it.by_month['09'])} | **${fmtVnd(it.thang_10_2026)}** |\n`; });
      return out;
    }

    if (q.includes('mat bang') || q.includes('thue nha') || q.includes('gtgt') || q.includes('tncn')) {
      let out = `### Lịch Thuê Mặt bằng & Thuế (2026 – 2030)\n\n`;
      out += `| Giai đoạn | Kỳ TT | Giá thuê/tháng | Thuế 5% GTGT | Thuế 5% TNCN | Tổng thuế/kỳ | Ghi chú |\n|---|---|---:|---:|---:|---:|---|\n`;
      d.thue_mat_bang.forEach((p) => {
        out += `| ${p.giai_doan} | ${p.ky_thanh_toan} | ${fmtVnd(p.gia_thue_chua_thue_thang)} | ${fmtVnd(p.thue_gtgt_5pct)} | ${fmtVnd(p.thue_tncn_5pct)} | **${fmtVnd(p.tong_dong_thue_ky)}** | ${p.ghi_chu} |\n`;
      });
      return out;
    }

    if (q.includes('tung thang') || q.includes('tu t01') || q.includes('dien bien')) {
      let out = `### Diễn biến KQKD từng Tháng (T01 – T09/2026)\n\n`;
      out += `| Tháng | SL Xe | Doanh thu | LN Gộp | Chi phí | Thu nhập khác | LN Sau thuế |\n|---|---:|---:|---:|---:|---:|---:|\n`;
      bcqt.active_months.forEach((m) => {
        const ms = bcqt.monthly_summary[m];
        out += `| **T${m}** | ${ms.sl_xe_ban} | ${fmtVnd(ms.tong_doanh_thu)} | ${fmtVnd(ms.tong_loi_nhuan_gop)} | ${fmtVnd(ms.tong_chi_phi)} | ${fmtVnd(ms.tong_thu_nhap_khac)} | **${fmtVnd(ms.loi_nhuan_sau_thue)}** |\n`;
      });
      return out;
    }

    let out = `### Tổng quan KQKD 9 Tháng 2026 — ${kb.oto_meta?.company || 'Cty TNHH Ô Tô Xe Máy Hoàng Cầu'}\n\n`;
    out += `| Chỉ tiêu | Lũy kế 9T/2026 |\n|---|---:|\n`;
    out += `| Tổng SL xe bán | ${Number(s9.sl_xe_ban || 0).toLocaleString('vi-VN')} xe |\n`;
    out += `| Tổng Doanh thu | ${fmtVnd(s9.tong_doanh_thu)} |\n`;
    out += `| Tổng Lợi nhuận gộp | ${fmtVnd(s9.tong_loi_nhuan_gop)} |\n`;
    out += `| Tổng Chi phí (gồm Lãi vay ${fmtVnd(s9.lai_vay)}) | ${fmtVnd(s9.tong_chi_phi)} |\n`;
    out += `| Tổng Thu nhập khác | ${fmtVnd(s9.tong_thu_nhap_khac)} |\n`;
    out += `| **Lợi nhuận sau thuế 9T** | **${fmtVnd(s9.loi_nhuan_sau_thue)}** |\n\n`;
    out += `| Chi nhánh | SL Xe | Doanh thu | Chi phí | Thu nhập khác | LN Sau thuế |\n|---|---:|---:|---:|---:|---:|\n`;
    Object.entries(bcqt.branch_9m_summary).forEach(([b, info]) => {
      if (info.sl_xe_ban === 0 && info.tong_doanh_thu === 0) return;
      out += `| **${b}** | ${info.sl_xe_ban} | ${fmtVnd(info.tong_doanh_thu)} | ${fmtVnd(info.tong_chi_phi)} | ${fmtVnd(info.tong_thu_nhap_khac)} | **${fmtVnd(info.loi_nhuan_sau_thue)}** |\n`;
    });
    return out;
  }

  function answerVinatradeOffline(query) {
    const q = normalize(query);
    const d = kb.vinatrade_data;
    if (!d) return 'Chưa có dữ liệu Công ty TNHH Xuất Nhập Khẩu Vinatrade trong `chatbot_kb.json`.';
    const meta = d.metadata;
    const tk = d.tong_hop_kqkd || {};
    const qds = d.hoan_thue_gtgt || [];
    const qd = qds[0];

    // 1. Chi phí Cont, Chi phí chung & Chi phí sửa kho 2026
    if (q.includes('sua kho') || q.includes('chi phi chung') || q.includes('chi phi cont') || (q.includes('chi phi') && q.includes('2026'))) {
      const c26 = d.theo_doi_cont_2026;
      if (!c26) return 'Chưa có dữ liệu TheoDoiCont 2026.';
      let out = `### Cơ cấu Chi phí Năm 2026 (Cont 18 – Cont 30) — ${meta.company}\n\n`;
      out += `- **Tổng Chi phí trực tiếp từng Cont (VII):** **${fmtVnd(c26.summary.tong_chi_phi_cont)}**\n`;
      out += `- **Tổng Chi phí chung (VIII):** **${fmtVnd(c26.summary.tong_chi_phi_chung)}**\n\n`;
      out += `#### Chi phí trực tiếp từng Cont\n| Khoản mục | Số tiền |\n|---|---:|\n`;
      (c26.chi_phi_cont_items || []).forEach((it) => { out += `| ${it.khoan_muc} | ${fmtVnd(it.so_tien)} |\n`; });
      out += `\n#### Chi phí chung năm 2026\n| Khoản mục | Số tiền |\n|---|---:|\n`;
      (c26.chi_phi_chung_items || []).forEach((it) => { out += `| ${it.khoan_muc} | ${fmtVnd(it.so_tien)} |\n`; });
      if (c26.chi_phi_sua_kho) {
        const sk = c26.chi_phi_sua_kho;
        out += `\n#### Chi tiết Chi phí Sửa kho (Tổng: **${fmtVnd(sk.tong_cong)}**)\n`;
        out += `| Hạng mục | Có hóa đơn | Không có hóa đơn |\n|---|---:|---:|\n`;
        sk.chi_tiet.forEach((r) => { out += `| ${r.hang_muc} | ${fmtVnd(r.co_hoa_don)} | ${fmtVnd(r.khong_hoa_don)} |\n`; });
      }
      return out;
    }

    // 2. Chi tiết Cont 2026 (Cont 18 - 30)
    if (q.includes('cont') || q.includes('2026')) {
      const c26 = d.theo_doi_cont_2026;
      if (!c26) return 'Chưa có dữ liệu TheoDoiCont 2026.';
      const s = c26.summary;
      let out = `### KQKD Năm 2026 theo từng Cont (Cont 18 – Cont 30) — ${meta.company}\n\n`;
      out += `- **Nguồn:** \`${c26.source_file}\` (${s.so_cont_phat_sinh} cont đã phát sinh; Cont 31–34 đang bằng 0)\n`;
      out += `- **Tổng Doanh thu:** **${fmtVnd(s.tong_doanh_thu)}** (Xe máy: ${fmtVnd(s.dt_xuat_xe_may)} • Phụ tùng: ${fmtVnd(s.dt_xuat_phu_tung)} • Trong nước: ${fmtVnd(s.dt_ban_trong_nuoc)})\n`;
      out += `- **Giá vốn:** ${fmtVnd(s.tong_gia_von)} • **Lợi nhuận gộp:** **${fmtVnd(s.loi_nhuan_gop)}**\n`;
      out += `- **LN Tài chính:** ${fmtVnd(s.loi_nhuan_tai_chinh)} • **CP từng Cont:** ${fmtVnd(s.tong_chi_phi_cont)} • **CP chung:** ${fmtVnd(s.tong_chi_phi_chung)}\n`;
      out += `- **Lợi nhuận tạm tính 2026:** **${fmtVnd(s.loi_nhuan_tam_tinh)}**\n\n`;
      out += `| Cont | Doanh thu | Giá vốn | LN Gộp | Chi phí Cont | LN Tạm tính |\n|---|---:|---:|---:|---:|---:|\n`;
      c26.conts.filter((c) => c.da_phat_sinh).forEach((c) => {
        out += `| **${c.cont}** | ${fmtVnd(c.doanh_thu)} | ${fmtVnd(c.gia_von)} | ${fmtVnd(c.loi_nhuan_gop)} | ${fmtVnd(c.chi_phi_cont)} | **${fmtVnd(c.loi_nhuan_tam_tinh)}** |\n`;
      });
      return out;
    }

    // 3. Bảng Cân đối kế toán & Lưu chuyển tiền tệ 2025
    if (q.includes('cdkt') || q.includes('can doi') || q.includes('lctt') || q.includes('luu chuyen') || q.includes('tai san') || q.includes('ton kho') || q.includes('cong no')) {
      const qt = d.bctc_2025?.QT?.summary;
      const tc = d.bctc_2025?.TC?.summary;
      const nb = d.bctc_2025?.NB?.summary;
      if (!qt) return 'Chưa có dữ liệu BCTC 2025.';
      let out = `### Bảng Cân đối kế toán & Lưu chuyển tiền tệ tại 31/12/2025 — ${meta.company}\n\n`;
      out += `| Chỉ tiêu | Sổ Quản trị (QT) | Sổ Tài chính (TC) | Sổ Nội bộ (NB) |\n|---|---:|---:|---:|\n`;
      out += `| **Tổng Tài sản** | **${fmtVnd(qt.tong_tai_san)}** | ${fmtVnd(tc?.tong_tai_san)} | ${fmtVnd(nb?.tong_tai_san)} |\n`;
      out += `| Tiền & tương đương tiền | ${fmtVnd(qt.tien_cuoi_ky)} | ${fmtVnd(tc?.tien_cuoi_ky)} | ${fmtVnd(nb?.tien_cuoi_ky)} |\n`;
      out += `| Phải thu ngắn hạn | ${fmtVnd(qt.phai_thu_ngan_han)} | ${fmtVnd(tc?.phai_thu_ngan_han)} | ${fmtVnd(nb?.phai_thu_ngan_han)} |\n`;
      out += `| Hàng tồn kho | ${fmtVnd(qt.hang_ton_kho)} | ${fmtVnd(tc?.hang_ton_kho)} | ${fmtVnd(nb?.hang_ton_kho)} |\n`;
      out += `| Thuế GTGT được khấu trừ | ${fmtVnd(qt.thue_gtgt_duoc_khau_tru)} | ${fmtVnd(tc?.thue_gtgt_duoc_khau_tru)} | ${fmtVnd(nb?.thue_gtgt_duoc_khau_tru)} |\n`;
      out += `| **Nợ phải trả** | **${fmtVnd(qt.no_phai_tra)}** | ${fmtVnd(tc?.no_phai_tra)} | ${fmtVnd(nb?.no_phai_tra)} |\n`;
      out += `| Người mua trả tiền trước | ${fmtVnd(qt.nguoi_mua_tra_tien_truoc)} | ${fmtVnd(tc?.nguoi_mua_tra_tien_truoc)} | ${fmtVnd(nb?.nguoi_mua_tra_tien_truoc)} |\n`;
      out += `| **Vốn chủ sở hữu** | **${fmtVnd(qt.von_chu_so_huu)}** | ${fmtVnd(tc?.von_chu_so_huu)} | ${fmtVnd(nb?.von_chu_so_huu)} |\n`;
      out += `| Vốn góp CSH | ${fmtVnd(qt.von_gop)} | ${fmtVnd(tc?.von_gop)} | ${fmtVnd(nb?.von_gop)} |\n`;
      out += `| LNST chưa phân phối | ${fmtVnd(qt.lnst_chua_phan_phoi)} | ${fmtVnd(tc?.lnst_chua_phan_phoi)} | ${fmtVnd(nb?.lnst_chua_phan_phoi)} |\n`;
      out += `| LCTT thuần HĐKD | ${fmtVnd(qt.lctt_hdkd)} | ${fmtVnd(tc?.lctt_hdkd)} | ${fmtVnd(nb?.lctt_hdkd)} |\n`;
      out += `| LCTT thuần HĐTC | ${fmtVnd(qt.lctt_hdtc)} | ${fmtVnd(tc?.lctt_hdtc)} | ${fmtVnd(nb?.lctt_hdtc)} |\n`;
      return out;
    }

    // 4. Đối chiếu BCTC 2025 (3 sổ QT / TC / NB)
    if (q.includes('2025') || q.includes('bctc') || q.includes('3 so') || q.includes('quan tri') || q.includes('noi bo') || q.includes('tai chinh')) {
      const qt = d.bctc_2025?.QT?.summary;
      const tc = d.bctc_2025?.TC?.summary;
      const nb = d.bctc_2025?.NB?.summary;
      if (!qt) return 'Chưa có dữ liệu BCTC 2025.';
      let out = `### Đối chiếu KQKD Năm 2025 (3 sổ: \`QT\` = \`TC\` + \`NB\`) — ${meta.company}\n\n`;
      out += `| Chỉ tiêu | Sổ Quản trị (QT) | Sổ Tài chính (TC) | Sổ Nội bộ (NB) |\n|---|---:|---:|---:|\n`;
      out += `| **Doanh thu thuần** | **${fmtVnd(qt.doanh_thu_thuan)}** | ${fmtVnd(tc?.doanh_thu_thuan)} | ${fmtVnd(nb?.doanh_thu_thuan)} |\n`;
      out += `| — Doanh thu bán xe | ${fmtVnd(qt.dt_ban_xe)} | ${fmtVnd(tc?.dt_ban_xe)} | ${fmtVnd(nb?.dt_ban_xe)} |\n`;
      out += `| — Doanh thu phụ tùng | ${fmtVnd(qt.dt_ban_phu_tung)} | ${fmtVnd(tc?.dt_ban_phu_tung)} | ${fmtVnd(nb?.dt_ban_phu_tung)} |\n`;
      out += `| Giá vốn hàng bán | ${fmtVnd(qt.gia_von)} | ${fmtVnd(tc?.gia_von)} | ${fmtVnd(nb?.gia_von)} |\n`;
      out += `| **Lợi nhuận gộp** | **${fmtVnd(qt.loi_nhuan_gop)}** | ${fmtVnd(tc?.loi_nhuan_gop)} | ${fmtVnd(nb?.loi_nhuan_gop)} |\n`;
      out += `| Doanh thu tài chính | ${fmtVnd(qt.doanh_thu_tai_chinh)} | ${fmtVnd(tc?.doanh_thu_tai_chinh)} | ${fmtVnd(nb?.doanh_thu_tai_chinh)} |\n`;
      out += `| Chi phí tài chính | ${fmtVnd(qt.chi_phi_tai_chinh)} | ${fmtVnd(tc?.chi_phi_tai_chinh)} | ${fmtVnd(nb?.chi_phi_tai_chinh)} |\n`;
      out += `| Chi phí bán hàng | ${fmtVnd(qt.chi_phi_ban_hang)} | ${fmtVnd(tc?.chi_phi_ban_hang)} | ${fmtVnd(nb?.chi_phi_ban_hang)} |\n`;
      out += `| Chi phí QLDN | ${fmtVnd(qt.chi_phi_qldn)} | ${fmtVnd(tc?.chi_phi_qldn)} | ${fmtVnd(nb?.chi_phi_qldn)} |\n`;
      out += `| Thu nhập khác | ${fmtVnd(qt.thu_nhap_khac)} | ${fmtVnd(tc?.thu_nhap_khac)} | ${fmtVnd(nb?.thu_nhap_khac)} |\n`;
      out += `| **Lợi nhuận sau thuế** | **${fmtVnd(qt.loi_nhuan_sau_thue)}** | **${fmtVnd(tc?.loi_nhuan_sau_thue)}** | **${fmtVnd(nb?.loi_nhuan_sau_thue)}** |\n`;
      return out;
    }

    // 5. Các dữ liệu chưa có
    if (q.includes('chua co') || q.includes('thieu')) {
      let out = `### Trạng thái Dữ liệu chưa có — ${meta.company}\n\n`;
      out += `| Hạng mục | Trạng thái | Ghi chú |\n|---|---|---|\n`;
      (d.data_gaps || []).forEach((g) => {
        out += `| ${g.hang_muc} | **${g.trang_thai}** | ${g.ghi_chu} |\n`;
      });
      return out;
    }

    // 6. Danh mục tệp nguồn
    if (q.includes('danh muc') || q.includes('tep') || q.includes('file') || q.includes('data/')) {
      const inv = d.data_inventory;
      let out = `### Danh mục Tệp nguồn Vinatrade (${inv.total_source_files} tệp)\n\n`;
      out += `| STT | Đường dẫn tệp | Định dạng | Dung lượng (bytes) |\n|:---:|---|---:|---:|\n`;
      inv.files.forEach((f, idx) => {
        out += `| ${idx + 1} | \`${f.relative_path}\` | \`${f.extension}\` | ${Number(f.size_bytes).toLocaleString('vi-VN')} |\n`;
      });
      return out;
    }

    // 7. Tài khoản ngân hàng
    if (q.includes('ngan hang') || q.includes('tai khoan') || q.includes('stk') || q.includes('techcombank') || q.includes('chuyen khoan')) {
      const bank = meta.bank_account;
      let out = `### Thông tin Tài khoản Ngân hàng nhận Hoàn thuế — ${meta.company}\n\n`;
      out += `| Hạng mục | Thông tin xác thực |\n|---|---|\n`;
      out += `| Chủ tài khoản | **${bank.account_holder}** |\n`;
      out += `| Số tài khoản | \`${bank.account_number}\` |\n`;
      out += `| Ngân hàng (KBNN) | ${bank.bank_name} |\n`;
      out += `| Hình thức hoàn trả | Chuyển khoản (Theo QĐ \`10827/QĐ-TCS26-KDT\`) |\n`;
      return out;
    }

    // 8. Chi tiết hoàn thuế GTGT
    if (q.includes('hoan thue') || q.includes('10827') || q.includes('tieu muc') || q.includes('ky hoan') || q.includes('gtgt') || q.includes('ho so') || q.includes('can cu') || q.includes('phap ly')) {
      if (!qd) return 'Chưa có dữ liệu Quyết định hoàn thuế trong `DATA/`.';
      const d1 = qd.dieu_1_chi_tiet;
      const hs = qd.ho_so_hoan_thue;
      const ht = qd.hinh_thuc_hoan_tra;
      let out = `### Chi tiết Quyết định Hoàn thuế GTGT số \`${qd.so_quyet_dinh}\`\n\n`;
      out += `| Hạng mục | Nội dung trích xuất gốc |\n|---|---|\n`;
      out += `| Cơ quan ban hành | ${qd.co_quan_ban_hanh} |\n`;
      out += `| Ngày ban hành | ${qd.ngay_ban_hanh_text} |\n`;
      out += `| Mã hồ sơ khai thuế | \`${hs.ma_ho_so}\` |\n`;
      out += `| Số giấy đề nghị hoàn trả | \`${hs.so_giay_de_nghi}\` (${hs.ngay_giay_de_nghi_text}) |\n`;
      out += `| Người nộp thuế | **${d1.nguoi_nop_thue}** (MST: \`${d1.ma_so_thue}\`) |\n`;
      out += `| **Tổng tiền được hoàn** | **${fmtVnd(d1.tong_tien_hoan_vnd)}** |\n`;
      out += `| Bằng chữ | *${d1.tong_tien_hoan_bang_chu}* |\n`;
      out += `| Hình thức hoàn trả | ${ht.phuong_thuc} — STK \`${ht.so_tai_khoan}\` (${ht.ngan_hang}) |\n\n`;
      out += `| STT | Tiểu mục | Kỳ hoàn | Số tiền thuế được hoàn | Trường hợp hoàn thuế |\n|:---:|:---:|:---:|---:|---|\n`;
      d1.chi_tiet_bang.forEach((r) => {
        out += `| ${r.stt} | \`${r.tieu_muc}\` | \`${r.ky_hoan}\` | **${fmtVnd(r.so_tien_hoan_vnd)}** | ${r.truong_hop_hoan_thue} |\n`;
      });
      return out;
    }

    // 9. Default: Tổng hợp KQKD Lũy kế 2025 - 2026 + Hoàn thuế
    const qt = d.bctc_2025?.QT?.summary || {};
    const c26 = d.theo_doi_cont_2026?.summary || {};
    const tongHt = d.tong_hop_hoan_thue || {};
    let out = `### Tổng hợp Kết quả Kinh doanh — ${meta.company}\n\n`;
    out += `| Kỳ báo cáo | Số Cont | Doanh thu thuần | Lợi nhuận (QT / Tạm tính) |\n|---|:---:|---:|---:|\n`;
    out += `| **Năm 2025 (BCTC QT & Cont 1–17)** | ${tk.so_cont_2025 || 0} | ${fmtVnd(tk.doanh_thu_2025_qt)} | **${fmtVnd(tk.loi_nhuan_2025_qt)}** |\n`;
    out += `| **Năm 2026 (Cont 18–30)** | ${tk.so_cont_2026 || 0} | ${fmtVnd(tk.doanh_thu_2026_den_cont_30)} | **${fmtVnd(tk.loi_nhuan_tam_tinh_2026)}** |\n`;
    out += `| **Tổng lũy kế (2025 + 2026)** | **${tk.tong_so_cont || 0}** | **${fmtVnd(tk.tong_doanh_thu_luy_ke)}** | **${fmtVnd(tk.tong_loi_nhuan_luy_ke)}** |\n\n`;
    out += `- **BCTC 2025 (3 sổ):** QT lãi **${fmtVnd(qt.loi_nhuan_sau_thue)}** | TC lãi **${fmtVnd(d.bctc_2025?.TC?.summary?.loi_nhuan_sau_thue)}** | NB lỗ **${fmtVnd(d.bctc_2025?.NB?.summary?.loi_nhuan_sau_thue)}**\n`;
    out += `- **Năm 2026 (đến Cont 30):** LN gộp **${fmtVnd(c26.loi_nhuan_gop)}** | CP Cont **${fmtVnd(c26.tong_chi_phi_cont)}** | CP chung **${fmtVnd(c26.tong_chi_phi_chung)}** | LN tạm tính **${fmtVnd(c26.loi_nhuan_tam_tinh)}**\n`;
    out += `- **Hoàn thuế GTGT (`QĐ 10827/QĐ-TCS26-KDT`):** **${fmtVnd(tongHt.tong_tien_duoc_hoan_vnd)}** (Kỳ \`Q2/2025-Q3/2026\`, STK \`${meta.bank_account.account_number}\` Techcombank CN Chợ Lớn).`;
    return out;
  }

  function answerOffline(query, agent) {
    if (activeModule === 'oto') return answerOtoOffline(query);
    if (activeModule === 'vinatrade') return answerVinatradeOffline(query);
    return answerTmdvOffline(query, agent);
  }

  // =========================================================================
  // GEMINI AI MODE (GROUNDED WITH LOCAL KB)
  // =========================================================================
  function buildRagContext() {
    if (activeModule === 'vinatrade') {
      return JSON.stringify(kb.vinatrade_data || {});
    }
    if (activeModule === 'oto') {
      const od = kb.oto_data || {};
      return JSON.stringify({
        company: kb.oto_meta?.company,
        address: kb.oto_meta?.address,
        summary_9m: od.bcqt_2026?.summary_9m,
        branch_9m_summary: od.bcqt_2026?.branch_9m_summary,
        monthly_summary: od.bcqt_2026?.monthly_summary,
        top_expenses_9m: (od.bcqt_2026?.expenses_9m || []).slice(0, 15),
        other_income_9m: od.bcqt_2026?.other_income_9m,
        phan_bo_lai_vay_2026: od.phan_bo_lai_vay_2026,
        thue_mat_bang: od.thue_mat_bang,
        ctkm_ban_linh_exciter: od.ctkm_ban_linh_exciter,
        cong_no_noi_bo_tmhc: od.cong_no_noi_bo_tmhc
      });
    }
    return JSON.stringify({
      company: kb.tmdv_meta?.company,
      msdn: kb.tmdv_meta?.msdn,
      address: kb.tmdv_meta?.address,
      kqkd_9_key: kb.tmdv_data?.kqkd_thang_9_2026?.key_metrics,
      kqkd_10_key: kb.tmdv_data?.kqkd_thang_10_2026?.key_metrics,
      tk641: kb.tmdv_data?.chi_phi_ban_hang_tk641,
      tk642: kb.tmdv_data?.chi_phi_quan_ly_tk642,
      vf_claims: kb.tmdv_data?.cong_no_phai_thu_vf?.summary,
      bu_ton_2026: kb.tmdv_data?.bu_ton_vinfast_2026,
      tk511: kb.tmdv_data?.doanh_thu_chi_tiet_511
    });
  }

  async function callGeminiEndpoint(model, systemText, query, apiKey) {
    const url = `https://generativelanguage.googleapis.com/v1beta/models/${encodeURIComponent(model)}:generateContent?key=${encodeURIComponent(apiKey)}`;
    return fetch(url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        system_instruction: { parts: [{ text: systemText }] },
        contents: [{ role: 'user', parts: [{ text: query }] }],
        generationConfig: { temperature: 0.2 }
      })
    });
  }

  async function answerWithGemini(query, agent, apiKey) {
    let model = el.modelSelect.value || 'gemini-3.5-flash-lite';
    const contextJson = buildRagContext(query);
    const systemText = [
      agent.system_prompt,
      '',
      '=== NGUYÊN TẮC BẮT BUỘC ===',
      kb.zero_assumption_rule,
      'Chỉ sử dụng số liệu trong DỮ LIỆU HỆ THỐNG dưới đây. Luôn trích dẫn tên tệp nguồn (ví dụ: data/sales_records.json). Nếu không có số liệu, trả lời rõ "Không công bố / Chưa có số liệu thực tế".',
      '',
      '=== DỮ LIỆU HỆ THỐNG (JSON) ===',
      contextJson
    ].join('\n');

    let resp = await callGeminiEndpoint(model, systemText, query, apiKey);
    if (resp.status === 404 && model !== 'gemini-3.5-flash-lite') {
      model = 'gemini-3.5-flash-lite';
      el.modelSelect.value = model;
      localStorage.setItem(STORAGE_KEY_MODEL, model);
      updateModeBadge();
      resp = await callGeminiEndpoint(model, systemText, query, apiKey);
    }

    if (!resp.ok) {
      const errText = await resp.text();
      throw new Error(`Gemini API lỗi (${resp.status}): ${errText.slice(0, 200)}`);
    }
    const json = await resp.json();
    const text = json?.candidates?.[0]?.content?.parts?.map((p) => p.text).join('') || '';
    if (!text) {
      throw new Error('Gemini API không trả về nội dung.');
    }
    return text;
  }

  async function handleSubmit(e) {
    if (e) e.preventDefault();
    const query = el.userInput.value.trim();
    if (!query || !kb) return;

    const agent = getActiveAgent();
    histories[activeAgentId] = histories[activeAgentId] || [];
    histories[activeAgentId].push({ role: 'user', sender: 'Chủ tịch / Người dùng', text: query });
    appendMessageDom('user', 'Chủ tịch / Người dùng', query);

    el.userInput.value = '';
    el.userInput.style.height = 'auto';
    el.sendBtn.disabled = true;

    try {
      const apiKey = (localStorage.getItem(STORAGE_KEY_API) || '').trim();
      let reply;
      if (apiKey) {
        reply = await answerWithGemini(query, agent, apiKey);
      } else {
        reply = answerOffline(query, agent);
      }
      histories[activeAgentId].push({ role: 'bot', sender: agent.role_title, text: reply });
      appendMessageDom('bot', agent.role_title, reply);
    } catch (err) {
      const fallback = `**Lỗi kết nối AI:** ${err.message}\n\n---\n**Kết quả tra cứu nội bộ dự phòng:**\n\n${answerOffline(query, agent)}`;
      histories[activeAgentId].push({ role: 'bot', sender: agent.role_title, text: fallback });
      appendMessageDom('bot', agent.role_title, fallback);
    } finally {
      el.sendBtn.disabled = false;
      el.userInput.focus();
    }
  }

  function openSidebarMobile() {
    el.sidebar.classList.add('open');
    el.backdrop.hidden = false;
  }

  function closeSidebarMobile() {
    el.sidebar.classList.remove('open');
    el.backdrop.hidden = true;
  }

  async function init() {
    const savedKey = localStorage.getItem(STORAGE_KEY_API) || '';
    let savedModel = localStorage.getItem(STORAGE_KEY_MODEL) || 'gemini-3.5-flash-lite';
    if (savedModel === 'gemini-2.5-flash' || savedModel === 'gemini-2.0-flash' || savedModel === 'gemini-2.5-pro') {
      savedModel = 'gemini-3.5-flash-lite';
      localStorage.setItem(STORAGE_KEY_MODEL, savedModel);
    }
    el.apiKeyInput.value = savedKey;
    el.modelSelect.value = savedModel;
    updateModeBadge();

    el.saveKeyBtn.addEventListener('click', () => {
      const val = el.apiKeyInput.value.trim();
      if (val) {
        localStorage.setItem(STORAGE_KEY_API, val);
      } else {
        localStorage.removeItem(STORAGE_KEY_API);
      }
      updateModeBadge();
    });

    el.modelSelect.addEventListener('change', () => {
      localStorage.setItem(STORAGE_KEY_MODEL, el.modelSelect.value);
      updateModeBadge();
    });

    el.clearChatBtn.addEventListener('click', () => {
      histories[activeAgentId] = [];
      renderMessages();
    });

    el.chatForm.addEventListener('submit', handleSubmit);
    el.userInput.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        handleSubmit();
      }
    });
    el.userInput.addEventListener('input', () => {
      el.userInput.style.height = 'auto';
      el.userInput.style.height = Math.min(el.userInput.scrollHeight, 140) + 'px';
    });

    el.openSidebarBtn.addEventListener('click', openSidebarMobile);
    el.closeSidebarBtn.addEventListener('click', closeSidebarMobile);
    el.backdrop.addEventListener('click', closeSidebarMobile);

    if (el.companySwitcher) {
      el.companySwitcher.querySelectorAll('.company-card').forEach((btn) => {
        btn.addEventListener('click', () => {
          switchCompany(btn.dataset.company);
        });
      });
    }

    if (el.moduleSwitcher) {
      el.moduleSwitcher.querySelectorAll('.module-tab').forEach((btn) => {
        btn.addEventListener('click', () => {
          switchModule(btn.dataset.module);
        });
      });
    }

    try {
      const res = await fetch('./chatbot_kb.json?v=20261216_7');
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      kb = await res.json();
      switchCompany('tmdv_xanh365');
    } catch (err) {
      el.activeAgentTitle.textContent = 'Lỗi tải dữ liệu';
      el.activeAgentMeta.textContent = err.message;
      appendMessageDom(
        'bot',
        'Hệ thống',
        `Không thể tải \`chatbot_kb.json\` (${err.message}). Nếu bạn mở trực tiếp file HTML bằng \`file://\`, hãy chạy server local: \`python3 -m http.server 8080\` hoặc triển khai lên GitHub Pages.`
      );
    }
  }

  init();
})();
