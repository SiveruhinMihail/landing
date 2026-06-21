(function () {
  "use strict";

  const dom = {
    resultDiv: document.getElementById("test-result"),
    totalContacts: document.getElementById("total-contacts"),
    todayContacts: document.getElementById("today-contacts"),
    sentimentDistribution: document.getElementById("sentiment-distribution"),
    contactsTableBody: document.getElementById("contacts-table-body"),
    rateLimitResults: document.getElementById("rate-limit-results"),
    rateLimitList: document.getElementById("rate-limit-list"),
    testResultsContainer: document.getElementById("test-results"),
    refreshMetricsBtn: document.getElementById("refresh-metrics"),
    testHealthBtn: document.getElementById("test-health"),
    testValidationBtn: document.getElementById("test-validation"),
    testContactBtn: document.getElementById("test-contact"),
    testRateLimitBtn: document.getElementById("test-rate-limit"),
    runAllTestsBtn: document.getElementById("run-all-tests"),
  };

  function setResult(text, isError = false) {
    dom.resultDiv.textContent = text;
    dom.resultDiv.className =
      "bg-gray-900 p-4 rounded-lg font-mono text-sm overflow-x-auto min-h-[60px] whitespace-pre-wrap " +
      (isError ? "text-red-400" : "text-green-400");
  }

  function sentimentColor(s) {
    const colors = {
      positive: "bg-green-100 text-green-700",
      negative: "bg-red-100 text-red-700",
    };
    return colors[s] || "bg-gray-100 text-gray-600";
  }

  function escapeHtml(text) {
    const div = document.createElement("div");
    div.textContent = text;
    return div.innerHTML;
  }

  async function loadMetrics() {
    try {
      const res = await fetch("/api/metrics");
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();
      dom.totalContacts.textContent = data.total_contacts;
      dom.todayContacts.textContent = data.today_contacts;
      const dist = data.sentiment_distribution || {};
      dom.sentimentDistribution.textContent =
        Object.entries(dist)
          .map(([k, v]) => `${k}: ${v}`)
          .join(", ") || "—";
    } catch (e) {
      setResult("Ошибка загрузки метрик: " + e.message, true);
    }
  }

  async function loadContacts() {
    try {
      const res = await fetch("/api/contacts?limit=10");
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();
      const tbody = dom.contactsTableBody;
      if (!data.contacts || !data.contacts.length) {
        tbody.innerHTML =
          '<tr><td colspan="7" class="p-3 text-center text-gray-500">Нет обращений</td></tr>';
        return;
      }
      tbody.innerHTML = data.contacts
        .map((c) => {
          const created = c.created_at
            ? new Date(c.created_at).toLocaleString()
            : "—";
          return `<tr class="border-b border-gray-100 hover:bg-blue-50 transition">
          <td class="p-3">${c.id}</td>
          <td class="p-3 font-medium">${escapeHtml(c.name)}</td>
          <td class="p-3">${escapeHtml(c.email)}</td>
          <td class="p-3 max-w-[200px] truncate" title="${escapeHtml(c.comment)}">${escapeHtml(c.comment)}</td>
          <td class="p-3"><span class="px-2 py-1 rounded-full text-xs font-semibold ${sentimentColor(c.sentiment)}">${c.sentiment || "—"}</span></td>
          <td class="p-3 max-w-[250px]"><div class="bg-blue-50 p-2 rounded text-sm">${escapeHtml(c.reply || "—")}</div></td>
          <td class="p-3 text-gray-500 text-xs">${created}</td>
        </tr>`;
        })
        .join("");
    } catch (e) {
      setResult("Ошибка загрузки обращений: " + e.message, true);
    }
  }

  async function testHealth() {
    try {
      const res = await fetch("/api/health");
      const data = await res.json();
      setResult(JSON.stringify(data, null, 2));
    } catch (e) {
      setResult("Ошибка: " + e.message, true);
    }
  }

  async function testValidation() {
    const payload = { name: "A", phone: "123", email: "bad", comment: "short" };
    try {
      const res = await fetch("/api/contact", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const data = await res.json();
      setResult(JSON.stringify({ status: res.status, body: data }, null, 2));
    } catch (e) {
      setResult("Ошибка: " + e.message, true);
    }
  }

  async function testContact() {
    const testData = {
      name: "Тестовый пользователь",
      phone: "+79001234567",
      email: "test@example.com",
      comment: "Автоматический тестовый запрос для проверки AI и метрик.",
    };
    try {
      const res = await fetch("/api/contact", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(testData),
      });
      const data = await res.json();
      setResult(JSON.stringify(data, null, 2));
      await Promise.all([loadContacts(), loadMetrics()]);
    } catch (e) {
      setResult("Ошибка: " + e.message, true);
    }
  }

  async function testRateLimit() {
    dom.rateLimitResults.classList.remove("hidden");
    dom.rateLimitList.innerHTML = "";
    const payload = {
      name: "RateTest",
      phone: "+79009999999",
      email: "ratetest@example.com",
      comment: "Testing rate limit functionality",
    };
    for (let i = 1; i <= 6; i++) {
      try {
        const res = await fetch("/api/contact", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
        });
        const status = res.status;
        const badgeClass =
          status === 201
            ? "bg-green-100 text-green-700"
            : "bg-red-100 text-red-700";
        const badgeText = status === 201 ? "201" : "429";
        const desc = status === 201 ? "ОК" : "Слишком много запросов";
        dom.rateLimitList.innerHTML += `<div class="flex items-center gap-2 bg-gray-50 rounded-lg p-2 text-sm">
          <span class="font-medium">Запрос ${i}:</span>
          <span class="px-2 py-1 rounded text-xs font-semibold ${badgeClass}">${badgeText}</span>
          <span class="text-gray-600 text-xs">${desc}</span>
        </div>`;
      } catch (e) {
        dom.rateLimitList.innerHTML += `<div class="text-red-600 text-sm">Запрос ${i}: ошибка сети</div>`;
      }
    }
  }

  async function runAllTests() {
    dom.testResultsContainer.innerHTML =
      '<p class="text-gray-500">⏳ Выполнение тестов...</p>';
    try {
      const res = await fetch("/api/run-tests");
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();
      if (!data || !data.details) {
        dom.testResultsContainer.innerHTML =
          '<p class="text-red-600">Ошибка формата ответа</p>';
        return;
      }
      let html = `<div class="flex gap-4 mb-4">
        <span class="text-green-700 font-semibold">✅ Пройдено: ${data.passed}</span>
        <span class="text-red-700 font-semibold">❌ Провалено: ${data.failed}</span>
        <span class="text-gray-700">Всего: ${data.total}</span>
      </div>`;
      data.details.forEach((test) => {
        const icon = test.status === "passed" ? "✅" : "❌";
        const borderColor =
          test.status === "passed" ? "border-green-500" : "border-red-500";
        html += `<div class="border-l-4 ${borderColor} pl-3 py-1">
          <div class="font-medium">${icon} ${test.name}</div>
          <div class="text-sm text-gray-600">${JSON.stringify(test.details)}</div>
        </div>`;
      });
      dom.testResultsContainer.innerHTML = html;
    } catch (e) {
      dom.testResultsContainer.innerHTML = `<p class="text-red-600">Ошибка: ${e.message}</p>`;
    }
  }

  function init() {
    loadMetrics();
    loadContacts();

    dom.refreshMetricsBtn.addEventListener("click", loadMetrics);
    dom.testHealthBtn.addEventListener("click", testHealth);
    dom.testValidationBtn.addEventListener("click", testValidation);
    dom.testContactBtn.addEventListener("click", testContact);
    dom.testRateLimitBtn.addEventListener("click", testRateLimit);
    dom.runAllTestsBtn.addEventListener("click", runAllTests);
  }

  init();
})();
