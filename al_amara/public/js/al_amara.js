/**
 * AL AMARA — IntraNet Portal · Dashboard Engine v3
 * =================================================
 * Professional workspace dashboards with:
 *   • KPI number cards (live counts, click to navigate)
 *   • Interactive charts via frappe-charts
 *   • Enhanced shortcut cards (proper clickable cards)
 *   • Link-item grid transformation
 *   • No clock, no emojis — clean typography only
 */

/* ─── Workspace List ─────────────────────────────────────────────────── */
const AA_WORKSPACES = [
	"Amara IntraNet", "HRMS", "IT Department",
	"Document Control", "Administration", "HSE & Safety", "Project Tracker",
];

/* ─── Per-workspace dashboard config ─────────────────────────────────── */
const DASH = {
	"Amara IntraNet": {
		title: "Amara IntraNet",
		subtitle: "Central Operations Hub — Al Amara International",
		kpis: [
			{ id: "kpi-emp",    label: "Employees",    dt: "Employee",          f: {} },
			{ id: "kpi-tkt",    label: "Open Tickets", dt: "IT Support Ticket", f: { status: "Open" } },
			{ id: "kpi-asset",  label: "Assets",       dt: "Asset",             f: {} },
			{ id: "kpi-doc",    label: "Documents",    dt: "Shared Document",   f: {} },
			{ id: "kpi-notice", label: "Notices",      dt: "Office Notice",     f: {} },
		],
		charts: [
			{ id: "ch-tkt",  title: "IT Tickets by Status",    dt: "IT Support Ticket", field: "status",     type: "donut" },
			{ id: "ch-dept", title: "Employees by Department", dt: "Employee",          field: "department", type: "bar" },
		],
	},
	"HRMS": {
		title: "HR Management",
		subtitle: "Employee Records — Departments — Organisation",
		kpis: [
			{ id: "kpi-emp",   label: "Employees",    dt: "Employee",    f: {} },
			{ id: "kpi-dept",  label: "Departments",  dt: "Department",  f: {} },
			{ id: "kpi-desig", label: "Designations", dt: "Designation", f: {} },
		],
		charts: [
			{ id: "ch-dept", title: "Employees by Department", dt: "Employee", field: "department", type: "bar" },
		],
	},
	"IT Department": {
		title: "IT Department",
		subtitle: "Assets — Support Tickets — Vendors",
		kpis: [
			{ id: "kpi-tkt",   label: "Open Tickets", dt: "IT Support Ticket", f: { status: "Open" } },
			{ id: "kpi-asset", label: "Total Assets",  dt: "Asset",            f: {} },
			{ id: "kpi-cat",   label: "Categories",    dt: "Asset Category",   f: {} },
		],
		charts: [
			{ id: "ch-tkt",   title: "Tickets by Status",  dt: "IT Support Ticket", field: "status",         type: "donut" },
			{ id: "ch-asset", title: "Assets by Category", dt: "Asset",             field: "asset_category", type: "bar" },
		],
	},
	"Document Control": {
		title: "Document Control",
		subtitle: "Shared Documents — Office Notices",
		kpis: [
			{ id: "kpi-doc",    label: "Documents", dt: "Shared Document", f: {} },
			{ id: "kpi-notice", label: "Notices",   dt: "Office Notice",   f: {} },
		],
		charts: [],
	},
	"Administration": {
		title: "Administration",
		subtitle: "Users — Roles — Permissions",
		kpis: [
			{ id: "kpi-user", label: "System Users", dt: "User",       f: { user_type: "System User" } },
			{ id: "kpi-role", label: "Roles",        dt: "Role",       f: {} },
			{ id: "kpi-dept", label: "Departments",  dt: "Department", f: {} },
		],
		charts: [],
	},
	"HSE & Safety": {
		title: "HSE & Safety",
		subtitle: "Health, Safety & Environment — Compliance",
		kpis: [
			{ id: "kpi-emp",    label: "Employees", dt: "Employee",     f: {} },
			{ id: "kpi-notice", label: "Notices",   dt: "Office Notice", f: {} },
		],
		charts: [],
	},
	"Project Tracker": {
		title: "Project Tracker",
		subtitle: "Projects — Tasks — Timesheets",
		kpis: [
			{ id: "kpi-proj", label: "Projects", dt: "Project", f: {} },
			{ id: "kpi-task", label: "Tasks",    dt: "Task",    f: {} },
		],
		charts: [
			{ id: "ch-proj", title: "Projects by Status", dt: "Project", field: "status", type: "donut" },
		],
	},
};

/* ─── Route helpers ──────────────────────────────────────────────────── */
function _wsName() {
	const r = frappe.get_route();
	return (r && r[0] === "Workspaces") ? (r[1] || null) : null;
}
function _isOurs(n) { return n && AA_WORKSPACES.includes(n); }

/* ─── Build dashboard HTML ───────────────────────────────────────────── */
function _buildDash(ws) {
	const cfg = DASH[ws];
	if (!cfg) return "";

	let h = '<div class="aa-dashboard">';

	/* Header — clean, no clock */
	h += `
	<div class="aa-dash-hdr">
		<h2 class="aa-dash-title">${cfg.title}</h2>
		<p class="aa-dash-sub">${cfg.subtitle}</p>
	</div>`;

	/* KPI cards */
	if (cfg.kpis.length) {
		h += '<div class="aa-kpi-grid">';
		for (const k of cfg.kpis) {
			h += `
			<div class="aa-kpi" data-dt="${k.dt}" data-filters='${JSON.stringify(k.f)}'>
				<span class="aa-kpi-num" id="${k.id}">&ndash;</span>
				<span class="aa-kpi-lbl">${k.label}</span>
			</div>`;
		}
		h += '</div>';
	}

	/* Charts */
	if (cfg.charts.length) {
		h += '<div class="aa-chart-grid">';
		for (const c of cfg.charts) {
			h += `
			<div class="aa-chart-box">
				<div class="aa-chart-hd">${c.title}</div>
				<div class="aa-chart" id="${c.id}"></div>
			</div>`;
		}
		h += '</div>';
	}

	h += '</div>';
	return h;
}

/* ─── KPIs ───────────────────────────────────────────────────────────── */
function _loadKPIs(ws) {
	const cfg = DASH[ws];
	if (!cfg) return;
	for (const k of cfg.kpis) {
		frappe.call({
			method: "frappe.client.get_count",
			args: { doctype: k.dt, filters: k.f || {} },
			callback(r) {
				const el = document.getElementById(k.id);
				if (el) _countUp(el, r.message || 0);
			},
			error(err) {
				// Silently ignore errors for invalid DocTypes (e.g., junk from previous integrations)
				if (err && err.message && err.message.includes("doesn't exist")) {
					return;
				}
			}
		});
	}
}

function _countUp(el, target) {
	if (!target) { el.textContent = "0"; return; }
	let cur = 0;
	const step = Math.max(1, Math.ceil(target / 28));
	const iv = setInterval(() => {
		cur = Math.min(cur + step, target);
		el.textContent = cur.toLocaleString();
		if (cur >= target) clearInterval(iv);
	}, 25);
}

/* ─── Charts ─────────────────────────────────────────────────────────── */
function _loadCharts(ws) {
	const cfg = DASH[ws];
	if (!cfg || !cfg.charts.length) return;

	/* frappe.Chart may be loaded lazily — try both locations */
	const ChartClass = (typeof frappe !== "undefined" && frappe.Chart)
		? frappe.Chart
		: (typeof Chart !== "undefined" ? Chart : null);

	if (!ChartClass) {
		console.warn("AL AMARA: frappe.Chart not available, skipping charts");
		return;
	}

	const PALETTE = [
		"#110d82","#3F36D9","#6860E0","#9590E8","#BBB8F0",
		"#0F9D58","#00ACC1","#F57C00","#E53935","#8E24AA",
	];

	for (const c of cfg.charts) {
		frappe.call({
			method: "frappe.client.get_list",
			args: { doctype: c.dt, fields: [c.field], limit_page_length: 0 },
			callback(r) {
				const ctr = document.getElementById(c.id);
				if (!ctr) return;

				if (!r.message || !r.message.length) {
					ctr.innerHTML = '<div class="aa-chart-empty">No data yet</div>';
					return;
				}

				/* Aggregate */
				const map = {};
				r.message.forEach(row => {
					const key = row[c.field] || "Other";
					map[key] = (map[key] || 0) + 1;
				});
				const labels = Object.keys(map);
				const values = Object.values(map);

				try {
					new ChartClass(ctr, {
						type: c.type === "donut" ? "donut" : "bar",
						data: { labels, datasets: [{ values }] },
						colors: PALETTE.slice(0, Math.max(labels.length, 1)),
						height: 220,
						maxSlices: 8,
						barOptions: { spaceRatio: 0.35 },
					});
				} catch (e) {
					console.warn("AL AMARA chart error:", e);
					ctr.innerHTML = '<div class="aa-chart-empty">Chart unavailable</div>';
				}
			},
			error() {}
		});
	}
}

/* ─── Enhance shortcut widgets → proper visual cards ─────────────────── */
function _enhanceShortcuts() {
	document.querySelectorAll(".shortcut-widget-box").forEach(widget => {
		/* Skip if already enhanced */
		if (widget.classList.contains("aa-enhanced")) return;
		widget.classList.add("aa-enhanced");

		/* Fetch count for the doctype and display it */
		const title = widget.querySelector(".widget-title");
		const widgetName = widget.getAttribute("data-widget-name");
		if (!widgetName) return;

		/* Add a count badge to the shortcut body */
		const body = widget.querySelector(".widget-body");
		if (body && !body.querySelector(".aa-shortcut-count")) {
			const badge = document.createElement("div");
			badge.className = "aa-shortcut-count";
			badge.textContent = "–";
			body.appendChild(badge);

			/* Fetch live count */
			frappe.call({
				method: "frappe.client.get_count",
				args: { doctype: widgetName, filters: {} },
				callback(r) {
					badge.textContent = (r.message || 0).toLocaleString();
				},
				error(err) {
					// Silently ignore errors for invalid DocTypes
					if (err && err.message && err.message.includes("doesn't exist")) {
						badge.textContent = "–";
						return;
					}
					badge.textContent = "–";
				}
			});
		}
	});
}

/* ─── Enhance link cards → proper visual grid ────────────────────────── */
function _enhanceLinks() {
	document.querySelectorAll(".widget.links-widget-box").forEach(widget => {
		if (widget.classList.contains("aa-enhanced")) return;
		widget.classList.add("aa-enhanced");
	});
}

/* ─── Main injection ─────────────────────────────────────────────────── */
function _inject(ws) {
	/* Remove stale dashboard */
	document.querySelectorAll(".aa-dashboard").forEach(el => el.remove());

	const anchor =
		document.querySelector(".layout-main-section-wrapper") ||
		document.querySelector(".workspace-container") ||
		document.querySelector(".page-content");
	if (!anchor) return;

	const html = _buildDash(ws);
	if (!html) return;

	const tmp = document.createElement("div");
	tmp.innerHTML = html;
	const dash = tmp.firstElementChild;
	anchor.insertAdjacentElement("afterbegin", dash);

	/* KPI click → navigate to list with filters */
	dash.querySelectorAll(".aa-kpi").forEach(el => {
		el.addEventListener("click", () => {
			const dt = el.dataset.dt;
			const filters = JSON.parse(el.dataset.filters || "{}");
			if (Object.keys(filters).length) frappe.route_options = filters;
			frappe.set_route("List", dt);
		});
	});

	_loadKPIs(ws);

	/* Load charts after brief delay for DOM readiness */
	setTimeout(() => _loadCharts(ws), 500);

	/* Enhance Frappe's default shortcut & link widgets after they render */
	setTimeout(() => {
		_enhanceShortcuts();
		_enhanceLinks();
	}, 800);
}

/* ─── Route listener ─────────────────────────────────────────────────── */
frappe.router.on("change", () => {
	setTimeout(() => {
		const ws = _wsName();
		if (_isOurs(ws)) _inject(ws);
	}, 450);
});

$(document).ready(() => {
	setTimeout(() => {
		const ws = _wsName();
		if (_isOurs(ws)) _inject(ws);
	}, 900);
});
