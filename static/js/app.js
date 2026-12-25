const menuButton = document.querySelector(".menu-button");
const navLinks = document.querySelector(".nav-links");

if (menuButton && navLinks) {
  menuButton.addEventListener("click", () => {
    const open = navLinks.classList.toggle("open");
    menuButton.setAttribute("aria-expanded", String(open));
  });
}

const serviceSelect = document.querySelector("#service_id");
const staffSelect = document.querySelector("#staff_id");
const dateInput = document.querySelector("#date");
const timeSelect = document.querySelector("#time");

const today = new Date();
const todayValue = [
  today.getFullYear(),
  String(today.getMonth() + 1).padStart(2, "0"),
  String(today.getDate()).padStart(2, "0"),
].join("-");
if (dateInput) {
  dateInput.min = todayValue;
  dateInput.value = todayValue;
}

async function loadSlots() {
  if (!serviceSelect?.value || !staffSelect?.value || !dateInput?.value) return;
  timeSelect.innerHTML = '<option value="">Loading times...</option>';
  const params = new URLSearchParams({
    service_id: serviceSelect.value,
    staff_id: staffSelect.value,
    date: dateInput.value,
  });
  try {
    const response = await fetch(`/api/availability?${params}`);
    const data = await response.json();
    timeSelect.innerHTML = data.slots?.length
      ? '<option value="">Select a time</option>' + data.slots.map(slot =>
          `<option value="${slot}">${slot}</option>`
        ).join("")
      : '<option value="">No available times</option>';
  } catch (_error) {
    timeSelect.innerHTML = '<option value="">Unable to load times</option>';
  }
}

[serviceSelect, staffSelect, dateInput].forEach(element => {
  element?.addEventListener("change", loadSlots);
});

document.querySelectorAll("[data-service]").forEach(link => {
  link.addEventListener("click", () => {
    if (serviceSelect) {
      serviceSelect.value = link.dataset.service;
      loadSlots();
    }
  });
});
