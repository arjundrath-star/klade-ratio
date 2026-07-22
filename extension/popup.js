/* popup.js — active-class selection and manual output logging. */

(() => {
  async function render() {
    const { settings } = await KladeSchema.readAll();

    const select = document.getElementById("active-cls");
    select.textContent = "";
    const none = document.createElement("option");
    none.value = KladeSchema.UNCLASSIFIED;
    none.textContent = "Unclassified";
    select.appendChild(none);
    for (const c of settings.classes) {
      const opt = document.createElement("option");
      opt.value = c.id;
      opt.textContent = c.label;
      select.appendChild(opt);
    }
    select.value = settings.active_cls;
    select.onchange = async () => {
      const next = { ...settings, active_cls: select.value };
      await KladeSchema.putSettings(next);
      render();
    };

    const buttons = document.getElementById("log-buttons");
    buttons.textContent = "";
    if (settings.classes.length === 0) {
      const p = document.createElement("p");
      p.className = "hint";
      p.textContent = "No workflow classes configured. Open the dashboard to add one.";
      buttons.appendChild(p);
      return;
    }
    for (const c of settings.classes) {
      const btn = document.createElement("button");
      btn.className = "log-btn";
      btn.textContent = "+1 " + c.unit + " — " + c.label;
      btn.onclick = async () => {
        await KladeOutputs.logManual(c.id, c.unit);
        const status = document.getElementById("log-status");
        status.textContent = "Logged 1 " + c.unit + " (" + c.label + ") at " + new Date().toLocaleTimeString();
      };
      buttons.appendChild(btn);
    }
  }

  document.getElementById("open-dashboard").onclick = () => {
    chrome.runtime.openOptionsPage();
  };

  render();
})();
