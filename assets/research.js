(() => {
  "use strict";
  const data = window.RESEARCH_DATA;
  const code = document.querySelector("#code-select");
  const rate = document.querySelector("#rate-select");
  const output = document.querySelector("#explorer-output");
  if (!Array.isArray(data) || !code || !rate || !output) return;
  const labels = {color:"Color [[7,1,3]]",bb18:"BB [[18,4,4]]",hgp3:"HGP [[18,8,2]]",bb72:"BB [[72,12,6]]",bb90:"BB [[90,8,10]]",bb108:"BB [[108,8,10]]",gb126:"GB [[126,12,10]]",bb144:"Gross [[144,12,12]]",gb154:"GB [[154,6,16]]",gb254:"GB [[254,28,14–20]]",bb288:"BB [[288,12,18]]",hgp450:"HGP [[450,32,8]]"};
  for (const [value, label] of Object.entries(labels)) {
    const option = document.createElement("option");
    option.value = value; option.textContent = label; code.append(option);
  }
  code.value = "bb72";
  const pct = (count, total) => (100 * count / total).toFixed(2) + "%";
  const render = () => {
    const r = data.find(item => item.code === code.value && item.p === Number(rate.value));
    if (!r) { output.textContent = "No observations are available for this selection."; return; }
    const stress = r.invalid + r.wrong;
    const rows = Object.entries(r.rescue).map(([name, v]) => `<tr><td>${name}</td><td>${v.correct}</td><td>${v.wrong}</td><td>${v.invalid}</td></tr>`).join("");
    output.innerHTML = `<div class="out-stats"><div><span>Baseline logical failures</span><strong>${pct(stress,r.draws)}</strong><small>${stress} / ${r.draws} draws</small></div><div><span>Routed to rescue</span><strong>${r.invalid}</strong><small>invalid syndrome</small></div><div><span>Terminal logical errors</span><strong>${r.wrong}</strong><small>valid, wrong class</small></div><div><span>Mean baseline sweeps</span><strong>${r.sweeps.toFixed(2)}</strong><small>cap ${r.cap} · α ${r.normalization} · damping ${r.damping}</small></div></div><div class="table-wrap"><table><thead><tr><th scope="col">Rescue method</th><th scope="col">New correct</th><th scope="col">New wrong class</th><th scope="col">Still invalid</th></tr></thead><tbody>${rows}</tbody></table></div><p class="explainer">Each method is applied independently to the same ${r.invalid} routed draws. Counts are raw outcomes under the recorded budget. A valid baseline correction is returned immediately.</p>`;
  };
  code.addEventListener("change", render);
  rate.addEventListener("change", render);
  render();
})();
