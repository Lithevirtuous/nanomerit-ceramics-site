const body = document.body;
const navToggle = document.querySelector("[data-nav-toggle]");
const tabs = Array.from(document.querySelectorAll("[data-filter]"));
const productCards = Array.from(document.querySelectorAll(".product-card"));
const selectedList = document.querySelector("[data-selected-list]");
const selectedProductsField = document.querySelector("[data-selected-products]");
const clearProductsButton = document.querySelector("[data-clear-products]");
const form = document.querySelector("[data-inquiry-form]");
const selectedProducts = new Set();

function syncSelectedProducts() {
  const products = Array.from(selectedProducts);
  selectedProductsField.value = products.join(", ");

  if (!products.length) {
    selectedList.innerHTML = "<p>No products selected yet.</p>";
    return;
  }

  selectedList.innerHTML = products
    .map(
      (product) => `
        <span class="product-chip">
          ${product}
          <button type="button" aria-label="Remove ${product}" data-remove-product="${product}">x</button>
        </span>
      `
    )
    .join("");
}

navToggle?.addEventListener("click", () => {
  const isOpen = body.classList.toggle("nav-open");
  navToggle.setAttribute("aria-expanded", String(isOpen));
  navToggle.setAttribute("aria-label", isOpen ? "Close navigation" : "Open navigation");
});

document.querySelectorAll(".site-nav a").forEach((link) => {
  link.addEventListener("click", () => {
    body.classList.remove("nav-open");
    navToggle?.setAttribute("aria-expanded", "false");
    navToggle?.setAttribute("aria-label", "Open navigation");
  });
});

tabs.forEach((tab) => {
  tab.addEventListener("click", () => {
    const filter = tab.dataset.filter;
    tabs.forEach((item) => {
      const isActive = item === tab;
      item.classList.toggle("active", isActive);
      item.setAttribute("aria-pressed", String(isActive));
    });

    productCards.forEach((card) => {
      const category = card.dataset.category || "";
      card.classList.toggle("is-hidden", filter !== "all" && !category.includes(filter));
    });
  });
});

document.querySelectorAll(".add-product").forEach((button) => {
  button.addEventListener("click", () => {
    const product = button.dataset.product;
    selectedProducts.add(product);
    syncSelectedProducts();
    button.textContent = "Added";
    window.setTimeout(() => {
      button.textContent = "Add to RFQ";
    }, 1200);
  });
});

selectedList?.addEventListener("click", (event) => {
  const button = event.target.closest("[data-remove-product]");
  if (!button) return;
  selectedProducts.delete(button.dataset.removeProduct);
  syncSelectedProducts();
});

clearProductsButton?.addEventListener("click", () => {
  selectedProducts.clear();
  syncSelectedProducts();
});

form?.addEventListener("submit", (event) => {
  event.preventDefault();
  const formData = new FormData(form);
  const name = formData.get("name") || "";
  const email = formData.get("email") || "";
  const company = formData.get("company") || "";
  const country = formData.get("country") || "";
  const requestType = formData.get("requestType") || "";
  const products = formData.get("products") || "";
  const message = formData.get("message") || "";

  const subject = encodeURIComponent(`Website inquiry - ${requestType}`);
  const bodyLines = [
    `Name: ${name}`,
    `Email: ${email}`,
    `Company: ${company}`,
    `Country / region: ${country}`,
    `Request type: ${requestType}`,
    `Target product(s): ${products}`,
    "",
    "Application, grade, particle size, quantity, timeline:",
    message
  ];
  const mailBody = encodeURIComponent(bodyLines.join("\n"));
  window.location.href = `mailto:djy@zhongmingci.com?subject=${subject}&body=${mailBody}`;
});

syncSelectedProducts();
