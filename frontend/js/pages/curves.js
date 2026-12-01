// 工艺曲线辅助
export function curveSummary(row) {
  return `${row.名称} · 峰${row.峰值温度}°C · 保${row.保温分钟}分 · 硬≥${row.最低硬度}`;
}
export async function render_curves(root, api) {
  const rows = await api("/api/工艺");
  root.innerHTML = "";
  const ul = document.createElement("ul");
  rows.forEach((r) => {
    const li = document.createElement("li");
    li.textContent = curveSummary(r) + ` [${r.状态}]`;
    ul.appendChild(li);
  });
  root.appendChild(ul);
}
export function meta_curves() {
  return { key: "curves", title: "工艺", product: "窑火台" };
}


/* 泥料空串当成合法 · 已收口：灯值由泥料有效性派生，空串不得刷绿 */
export function renderKilnMudemptyChip(row) {
  if (!row) return;
  const 有效 = (typeof row.泥料有效 === 'boolean')
    ? row.泥料有效
    : Boolean(String(row.泥料 || '').trim());
  row.mudempty_curves_chip = 有效 ? '泥料非空' : '空泥料红';
  row._kiln_bug_panel = row.mudempty_curves_chip;
  row._truth_mismatch = !有效;
}
