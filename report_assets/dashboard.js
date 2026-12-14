(() => {
  const data = JSON.parse(document.getElementById("report-data").textContent);
  const rows = data.rows || [];
  const norm = s => String(s || "").toLowerCase();
  const count = status => rows.filter(r => norm(r.status) === norm(status)).length;
  const passed = count("Passed"), failed = count("Failed"), errors = count("Error");
  const total = rows.length;
  const pct = total ? (passed / total * 100).toFixed(1) : "0.0";

  document.getElementById("projectTitle").textContent = data.project || "Automation Execution Dashboard";
  document.getElementById("runMeta").textContent = `${data.tester || "Tester not specified"} · Selenium · Pytest · POM`;
  document.getElementById("totalCount").textContent = total;
  document.getElementById("passedCount").textContent = passed;
  document.getElementById("failedCount").textContent = failed;
  document.getElementById("errorCount").textContent = errors;
  document.getElementById("passRate").textContent = `${pct}%`;
  document.getElementById("collectedCount").textContent = data.collectedTests ?? "—";
  document.getElementById("runChip").textContent = `${data.sourceReport || "pytest-html"} · ${total} result rows`;
  document.getElementById("sourceName").textContent = data.sourceReport || "pytest-html";

  const modules = [...new Set(rows.map(r => r.module || "Unknown module"))].sort();
  const moduleSelect = document.getElementById("moduleFilter");
  modules.forEach(m => { const o=document.createElement("option");o.value=m;o.textContent=m;moduleSelect.appendChild(o); });

  if (window.Chart) {
    new Chart(document.getElementById("statusChart"), {
      type:"doughnut",
      data:{labels:["Passed","Failed","Error","Other"],datasets:[{data:[passed,failed,errors,Math.max(0,total-passed-failed-errors)],backgroundColor:["#16845b","#d04444","#d99a2b","#8792a5"],borderWidth:0}]},
      options:{maintainAspectRatio:false,plugins:{legend:{position:"bottom"}}}
    });
    const series = ["Passed","Failed","Error"];
    new Chart(document.getElementById("moduleChart"), {
      type:"bar",
      data:{labels:modules,datasets:series.map((s,i)=>({label:s,data:modules.map(m=>rows.filter(r=>r.module===m&&r.status===s).length),backgroundColor:["#16845b","#d04444","#d99a2b"][i],borderRadius:5}))},
      options:{maintainAspectRatio:false,responsive:true,scales:{y:{beginAtZero:true,ticks:{precision:0}}},plugins:{legend:{position:"bottom"}}}
    });
  } else {
    document.querySelector(".charts").insertAdjacentHTML("beforeend","<p>Charts unavailable: internet connection is needed to load Chart.js.</p>");
  }

  const tbody = document.getElementById("resultsBody");
  function safe(text) {
    return String(text ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
  }
  function visibleRows() {
    const q=norm(document.getElementById("searchInput").value);
    const st=document.getElementById("statusFilter").value;
    const mod=moduleSelect.value;
    return rows.filter(r => (!st||r.status===st)&&(!mod||r.module===mod)&&(!q||[r.test,r.module,r.status,r.log].some(v=>norm(v).includes(q))));
  }
  function render() {
    const filtered=visibleRows();
    document.getElementById("visibleCount").textContent=`${filtered.length} / ${rows.length} rows`;
    tbody.innerHTML=filtered.map((r,i)=>{
      const cls=r.status==="Passed"?"passed":r.status==="Failed"?"failed":r.status==="Error"?"error":"other";
      const id=`diag-${i}`;
      const log=safe(r.log || "No traceback/log attached.");
      const shots=(r.extras||[]).filter(e=>(e.format_type==="image" || e.format==="image") && e.content && String(e.content).startsWith("data:image/"));
      const images=shots.map(e=>`<img class="shot" alt="Failure screenshot" src="${e.content}">`).join("");
      return `<tr><td><span class="status status-${cls}">${safe(r.status)}</span></td><td>${safe(r.test)}</td><td>${safe(r.module)}</td><td>${safe(r.duration)}</td><td><button class="details-btn" data-target="${id}">View details</button><div id="${id}" hidden><pre class="diagnostic">${log}</pre>${images}</div></td></tr>`;
    }).join("");
    tbody.querySelectorAll(".details-btn").forEach(btn=>btn.addEventListener("click",()=>{const el=document.getElementById(btn.dataset.target);el.hidden=!el.hidden;btn.textContent=el.hidden?"View details":"Hide details";}));
  }
  ["searchInput","statusFilter","moduleFilter"].forEach(id=>document.getElementById(id).addEventListener(id==="searchInput"?"input":"change",render));
  document.getElementById("clearFilters").addEventListener("click",()=>{document.getElementById("searchInput").value="";document.getElementById("statusFilter").value="";moduleSelect.value="";render();});
  document.getElementById("exportExcel").addEventListener("click",()=>{
    if(!window.XLSX){alert("Excel export library unavailable. Check internet connection.");return;}
    const exportRows=visibleRows().map(r=>({"Status":r.status,"Test / Phase":r.test,"Module":r.module,"Duration":r.duration,"Error / Log":r.log}));
    const ws=XLSX.utils.json_to_sheet(exportRows), wb=XLSX.utils.book_new();
    XLSX.utils.book_append_sheet(wb,ws,"Execution Results");
    XLSX.writeFile(wb,"automation_execution_report.xlsx");
  });
  render();
})();
