(function () {
  "use strict";

  const elements = {
    form: document.getElementById("contact-form"),
    messageDiv: document.getElementById("form-message"),
    submitBtn: document.getElementById("submit-btn"),
    submitText: document.getElementById("submit-text"),
    submitIcon: document.getElementById("submit-icon"),
    spinner: document.getElementById("spinner"),
    name: document.getElementById("name"),
    phone: document.getElementById("phone"),
    email: document.getElementById("email"),
    comment: document.getElementById("comment"),
  };

  function showMessage(text, isSuccess) {
    elements.messageDiv.textContent = text;
    elements.messageDiv.className =
      "mt-4 p-3 rounded-lg text-sm " +
      (isSuccess ? "bg-green-100 text-green-700" : "bg-red-100 text-red-700");
    elements.messageDiv.classList.remove("hidden");
  }

  function hideMessage() {
    elements.messageDiv.classList.add("hidden");
  }

  function setLoading(isLoading) {
    elements.submitBtn.disabled = isLoading;
    elements.submitText.classList.toggle("hidden", isLoading);
    elements.submitIcon.classList.toggle("hidden", isLoading);
    elements.spinner.classList.toggle("hidden", !isLoading);
  }

  function getFormData() {
    return {
      name: elements.name.value.trim(),
      phone: elements.phone.value.trim(),
      email: elements.email.value.trim(),
      comment: elements.comment.value.trim(),
    };
  }

  function validateForm(data) {
    if (data.name.length < 2) return "Имя должно содержать минимум 2 символа.";
    if (!/^\+?[\d\s\-\(\)]{6,20}$/.test(data.phone))
      return "Введите корректный номер телефона.";
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(data.email))
      return "Введите корректный email.";
    if (data.comment.length < 10 || data.comment.length > 1000)
      return "Комментарий должен быть от 10 до 1000 символов.";
    return null;
  }

  async function submitForm(data) {
    const response = await fetch("/api/contact", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(data),
    });

    if (response.ok) {
      const result = await response.json();
      showMessage(
        `Спасибо! Ваше обращение принято. Номер: ${result.contact_id}`,
        true,
      );
      elements.form.reset();
    } else if (response.status === 429) {
      showMessage("Слишком много запросов. Попробуйте позже.", false);
    } else {
      const errorData = await response.json().catch(() => null);
      const detail =
        errorData?.detail || "Произошла ошибка. Попробуйте ещё раз.";
      showMessage(detail, false);
    }
  }

  elements.form.addEventListener("submit", async function (event) {
    event.preventDefault();
    hideMessage();

    const formData = getFormData();
    const validationError = validateForm(formData);
    if (validationError) {
      showMessage(validationError, false);
      return;
    }

    setLoading(true);
    try {
      await submitForm(formData);
    } catch (error) {
      showMessage("Сетевая ошибка. Проверьте подключение.", false);
    } finally {
      setLoading(false);
    }
  });
})();
