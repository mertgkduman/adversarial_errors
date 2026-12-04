(() => {
  "use strict";

  const data = window.TANNER_DATA;
  const byId = id => document.getElementById(id);
  const explorer = byId("tanner-explorer");
  if (!explorer) return;
  if (!data) {
    byId("tanner-load-error").hidden = false;
    return;
  }

  const codeSelect = byId("tanner-code");
  const sectorSelect = byId("tanner-sector");
  const caseSelect = byId("tanner-case");
  const sweep = byId("tanner-sweep");
  const streamSelect = byId("tanner-stream");
  const cellSelect = byId("tanner-cell");
  const featureSelect = byId("tanner-feature");
  const format = new Intl.NumberFormat("en-US");
  const number = value => format.format(value);
  const percent = (count, total) => 100 * count / total;
  const decoders = [
    {key: "binary_spa", label: "Binary SPA", color: "#10776c", dash: []},
    {key: "bp4_spa", label: "BP4", color: "#aa4b37", dash: [6, 4]},
  ];
  const families = {
    absorbing: "Absorbing",
    matched_nonabsorbing: "Matched nonabsorbing",
    generator_half: "Generator half",
    published_3_3_support: "Published absorbing support",
    published_stabilizer_half: "Published stabilizer half",
  };
  const outcomes = {
    exact: "Exact recovery",
    stabilizer_equivalent: "Stabilizer-equivalent recovery",
    valid_wrong_logical: "Wrong logical class",
    syndrome_invalid: "Syndrome invalid",
  };

  function options(select, pairs, selected) {
    select.replaceChildren(...pairs.map(([value, label]) => new Option(label, value)));
    if (pairs.some(([value]) => value === selected)) select.value = selected;
  }

  function track(coverage, style = "") {
    return '<div class="tanner-track" aria-hidden="true"><span class="' + style +
      '" style="--coverage:' + coverage + '%"></span></div>';
  }

  function renderCatalogue(cell) {
    const output = byId("tanner-catalogue");
    if (!cell.absorbing) {
      output.textContent = "The B1 literature check contributes targeted X-sector trajectories.";
      return;
    }
    const maximum = Math.max(...cell.absorbing.map(row => row.count), 1);
    const bars = cell.absorbing.map(({a, b, count}) =>
      '<div class="tanner-catalogue-row"><span>(' + a + ', ' + b + ')</span>' +
      track(percent(count, maximum), b === 0 ? "zero" : "") +
      '<strong class="tanner-value">' + number(count) + '</strong></div>').join("");
    const {connected, fullyAbsorbing, splits, competition} = cell;
    let insight = "";
    if (competition) {
      const candidates = competition.competitors === 1 ? "one weight-three candidate" :
        number(competition.competitors) + " weight-three candidates across " +
        number(competition.classes) + " logical classes";
      const symmetry = competition.translations > 1 ?
        " The three syndrome-fixing translations permute the candidates." : "";
      insight = '<p class="tanner-insight"><strong>Weight-three ambiguity.</strong> ' +
        number(competition.motifs) + ' elementary (3, 3) supports yield ' +
        number(competition.syndromes) + ' syndromes, each with ' + candidates + '.' + symmetry + '</p>';
    }

    output.innerHTML = '<div class="tanner-results"><span><b>' + number(connected) +
      '</b> connected supports</span><span><b>' + number(fullyAbsorbing) +
      '</b> fully absorbing</span><span><b>' + number(splits.symmetric) + ' / ' +
      number(splits.total) + '</b> symmetric generator splits</span><span><b>' +
      number(splits.bothAbsorbing) + '</b> splits with two absorbing halves</span></div>' +
      '<p class="tanner-unit"><strong>Absorbing supports by (variables, odd checks)</strong> · linear scale to ' +
      number(maximum) + '</p><div class="tanner-catalogue-bars">' + bars + '</div>' + insight;
  }

  function plot(canvas, panel, metric, selected) {
    const ctx = canvas.getContext("2d");
    if (!ctx) return;
    const {width, height} = canvas.getBoundingClientRect();
    if (!width || !height) return;
    const scale = window.devicePixelRatio || 1;
    canvas.width = Math.round(width * scale);
    canvas.height = Math.round(height * scale);
    ctx.setTransform(scale, 0, 0, scale, 0, 0);
    const series = decoders.map(decoder => panel.decoders[decoder.key][metric]);
    const horizon = series[0].length;
    const maxValue = Math.max(1, ...series.flat());
    const step = Math.max(1, Math.ceil(maxValue / 4));
    const maxTick = step * Math.ceil(maxValue / step);
    const x0 = 32;
    const xEnd = width - 13;
    const y0 = 12;
    const yEnd = height - 38;
    const x = iteration => x0 + (xEnd - x0) * (iteration - 1) / Math.max(1, horizon - 1);
    const y = count => yEnd - (yEnd - y0) * count / maxTick;

    ctx.font = "11px system-ui, sans-serif";
    ctx.fillStyle = "#46626c";
    ctx.textBaseline = "middle";
    ctx.textAlign = "right";
    ctx.lineWidth = 1;
    for (let tick = 0; tick <= maxTick; tick += step) {
      ctx.strokeStyle = tick === 0 ? "#9eb3b3" : "#dee7e4";
      ctx.beginPath();
      ctx.moveTo(x0, y(tick));
      ctx.lineTo(xEnd, y(tick));
      ctx.stroke();
      ctx.fillText(tick, x0 - 6, y(tick));
    }
    ctx.textAlign = "center";
    for (const it of new Set([1, Math.round(horizon / 3), Math.round(2 * horizon / 3), horizon])) {
      ctx.fillText(it, x(it), yEnd + 11);
    }
    ctx.fillText("Sweep", (x0 + xEnd) / 2, height - 9);
    ctx.strokeStyle = "#8c9e9f";
    ctx.setLineDash([3, 3]);
    ctx.beginPath();
    ctx.moveTo(x(selected), y0);
    ctx.lineTo(x(selected), yEnd);
    ctx.stroke();

    decoders.forEach((decoder, i) => {
      ctx.strokeStyle = decoder.color;
      ctx.lineWidth = i === 0 ? 3.5 : 2;
      ctx.setLineDash(decoder.dash);
      ctx.beginPath();
      series[i].forEach((count, j) => {
        if (j === 0) ctx.moveTo(x(j + 1), y(count));
        else ctx.lineTo(x(j + 1), y(count));
      });
      ctx.stroke();
      ctx.setLineDash([]);
      ctx.beginPath();
      ctx.arc(x(selected), y(series[i][selected - 1]), i === 0 ? 4 : 2.2, 0, 2 * Math.PI);
      ctx.fillStyle = decoder.color;
      ctx.fill();
    });
  }

  function renderSweep(panel) {
    const selected = Number(sweep.value);
    byId("tanner-sweep-number").value = selected;
    plot(byId("tanner-residual"), panel, "residualChecks", selected);
    plot(byId("tanner-weight"), panel, "correctionWeight", selected);
    byId("tanner-sweep-detail").textContent = decoders.map(({key, label}) => {
      const trace = panel.decoders[key];
      return label + " — " + trace.residualChecks[selected - 1] + " residual checks, correction weight " +
        trace.correctionWeight[selected - 1];
    }).join(" · ");
    sweep.setAttribute("aria-valuetext", "Sweep " + selected + ". " + byId("tanner-sweep-detail").textContent);
  }

  function renderCase() {
    const panel = selectedCell().panels[Number(caseSelect.value)];
    const horizon = panel.decoders.binary_spa.residualChecks.length;
    sweep.max = horizon;
    sweep.value = panel.decoders.binary_spa.firstMatch || horizon;
    const support = panel.support.join(", ");
    let detail = '<p class="tanner-case-meta"><b>Injected qubits</b> ' + support +
      ' · <b>Support (a, b)</b> (' + panel.a + ', ' + panel.b + ')</p>';
    if (panel.competitors && panel.competitors.length > 1) {
      detail += '<p class="tanner-unit"><strong>Weight-three candidates for this syndrome</strong> · each candidate occupies a distinct logical class</p>' +
        '<div class="tanner-competitors">' + panel.competitors.map(({support: sites, logicalLabel}, i) => {
          const injected = sites.join(", ") === support;
          return '<div title="Logical label ' + logicalLabel + '" class="tanner-competitor' +
            (injected ? ' injected' : '') + '">Class ' +
            (i + 1) + '<strong>' + sites.join(", ") + '</strong>' + (injected ? ' · injected' : '') + '</div>';
        }).join("") + '</div>';
    }
    const rows = decoders.map(({key, label}) => {
      const item = panel.decoders[key];
      const first = item.firstMatch ? "Sweep " + item.firstMatch + " · " + outcomes[item.firstValid] : "No match";
      return '<tr><th scope="row">' + label + '</th><td>' + first +
        '</td><td>' + outcomes[item.final] + '</td></tr>';
    }).join("");
    byId("tanner-case-detail").innerHTML = detail +
      '<div class="table-wrap"><table aria-label="Selected error outcomes"><thead><tr><th scope="col">Decoder</th>' +
      '<th scope="col">First syndrome match</th><th scope="col">Final outcome</th></tr></thead><tbody>' +
      rows + '</tbody></table></div>';
    const diagnostics = decoders.map(({key, label}) => {
      const item = panel.decoders[key];
      const period = item.period == null ? "—" : item.period;
      const critical = item.critical == null ? "—" : item.critical;
      return '<tr><th scope="row">' + label + '</th><td>' + period + '</td><td>' +
        (item.localized ? "Yes" : "No") + '</td><td>' + critical + '</td></tr>';
    }).join("");
    byId("tanner-diagnostics").innerHTML =
      '<table aria-label="Decoder localization results"><thead><tr><th scope="col">Decoder</th>' +
      '<th scope="col">Tail period</th><th scope="col">Localized failure</th>' +
      '<th scope="col">Min. witness weight</th></tr></thead><tbody>' + diagnostics + '</tbody></table>' +
      '<p class="explainer">A localized failure misses the syndrome in every sweep and stays within the candidate in the tail. ' +
      'For a generator half, the localization boundary is the full stabilizer. The minimum witness weight is taken over ' +
      'tested nonempty subsets of the injected support.</p>';
    byId("tanner-case-status").textContent = "Injected qubits " + support + ". " +
      decoders.map(({key, label}) => {
        const trace = panel.decoders[key];
        return label + (trace.firstMatch ? " first matched the syndrome at sweep " + trace.firstMatch : " had no syndrome match") +
          ". Final outcome is " + outcomes[trace.final].toLowerCase() + ".";
      }).join(" ");

    const a = panel.decoders.binary_spa;
    const b = panel.decoders.bp4_spa;
    const sweepRows = a.residualChecks.map((_, i) => '<tr><th scope="row">' + (i + 1) +
      '</th><td>' + a.residualChecks[i] + '</td><td>' + b.residualChecks[i] +
      '</td><td>' + a.correctionWeight[i] + '</td><td>' + b.correctionWeight[i] + '</td></tr>').join("");
    byId("tanner-trace-table").innerHTML = '<table aria-label="Values plotted in both trajectory charts"><thead><tr><th scope="col">Sweep</th>' +
      '<th scope="col">Binary residual checks</th><th scope="col">BP4 residual checks</th>' +
      '<th scope="col">Binary correction weight</th><th scope="col">BP4 correction weight</th></tr></thead>' +
      '<tbody>' + sweepRows + '</tbody></table>';
    renderSweep(panel);
  }

  function selectedCode() {
    return data.codes.find(code => code.id === codeSelect.value);
  }

  function selectedCell() {
    return selectedCode().sectors[sectorSelect.value];
  }

  function renderSector() {
    const cell = selectedCell();
    renderCatalogue(cell);
    const example = cell.panels.findIndex(panel => panel.a === 3 && panel.b === 3 && panel.family === "absorbing");
    options(caseSelect, cell.panels.map((panel, i) => [
      String(i), families[panel.family] + " (" + panel.a + ", " + panel.b + ") · " + panel.support.join(", "),
    ]), String(Math.max(0, example)));
    renderCase();
  }

  function renderCode() {
    const code = selectedCode();
    const settings = code.settings;
    byId("tanner-settings").textContent = settings.iterations + " flooding sweeps · " +
      percent(settings.p_depolarizing, 1).toFixed(0) + "% depolarizing prior · " +
      settings.tail + "-sweep tail";
    options(sectorSelect, Object.keys(code.sectors).map(sector => [sector, sector.toUpperCase() + " errors"]), sectorSelect.value);
    renderSector();
  }

  function visibleStressCells() {
    return data.stress.filter(cell => cell.stream === streamSelect.value);
  }

  function renderStressOptions() {
    const pairs = visibleStressCells().map((cell, i) => {
      const label = data.codes.find(code => code.id === cell.code).label;
      return [String(i), label + " · " + cell.p + "%"];
    });
    options(cellSelect, [["all", "All cells in cohort"], ...pairs], "all");
    renderStress();
  }

  function renderStress() {
    const available = visibleStressCells();
    const cells = cellSelect.value === "all" ? available : [available[Number(cellSelect.value)]];
    const draws = cells.reduce((total, cell) => total + cell.draws, 0);
    const hard = cells.reduce((total, cell) => total + cell.hard, 0);
    const features = [["whole", "Whole projection"], ["component", "Exact component"], ["contained", "Contained support"]];
    const label = (n, total) => total ? number(n) + '/' + number(total) + ' · ' + percent(n, total).toFixed(1) + '%' : '—';

    const bars = features.map(([prefix, title]) => {
      const feature = prefix + "_" + featureSelect.value;
      const first = cells.reduce((total, cell) => total + (cell.counts[feature] || 0), 0);
      const second = cells.reduce((total, cell) => total + (cell.counts[feature + "_hard"] || 0), 0);
      return '<div class="tanner-stress-measure"><h4>' + title + '</h4><div class="tanner-stress-pair">' +
        track(percent(first, draws), "all") + '<span class="tanner-value"><span class="tanner-sr-only">All draws, </span>' +
        label(first, draws) + '</span>' + track(hard ? percent(second, hard) : 0) +
        '<span class="tanner-value"><span class="tanner-sr-only">Hard draws, </span>' +
        (hard ? label(second, hard) : '—<span class="tanner-sr-only"> none in this cell</span>') + '</span></div></div>';
    }).join("");
    byId("tanner-stress").innerHTML = '<div class="tanner-results"><span><b>' + number(draws) +
      '</b> physical draws</span><span><b>' + number(hard) + '</b> hard draws</span>' +
      (cells.length > 1 ? '<span>' + cells.length + ' pooled code–rate cells</span>' : '') + '</div>' +
      '<div class="tanner-legend"><span><i class="tanner-key all"></i>All draws</span>' +
      '<span><i class="tanner-key hard"></i>Hard draws</span><span>Common scale 0–100%</span></div><div class="tanner-stress-bars">' +
      bars + '</div>';
  }

  options(codeSelect, data.codes.map(code => [code.id, code.label]), "bb72");
  explorer.hidden = false;
  renderCode();
  renderStressOptions();
  codeSelect.addEventListener("change", renderCode);
  sectorSelect.addEventListener("change", renderSector);
  caseSelect.addEventListener("change", renderCase);
  streamSelect.addEventListener("change", renderStressOptions);
  cellSelect.addEventListener("change", renderStress);
  featureSelect.addEventListener("change", renderStress);
  const refreshSweep = () => renderSweep(selectedCell().panels[Number(caseSelect.value)]);
  sweep.addEventListener("input", refreshSweep);
  if (typeof ResizeObserver === "function") {
    const chartObserver = new ResizeObserver(refreshSweep);
    chartObserver.observe(byId("tanner-residual"));
    chartObserver.observe(byId("tanner-weight"));
  } else {
    window.addEventListener("resize", refreshSweep);
  }
})();
