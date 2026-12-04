const restaurantSelect = document.querySelector("#restaurant-select");
const restaurantForm = document.querySelector("#restaurant-form");
const restaurantList = document.querySelector("#restaurant-list");
const restaurantStatus = document.querySelector("#restaurant-status");
const restaurantFormHeading = document.querySelector("#restaurant-form-heading");
const restaurantSubmit = document.querySelector("#restaurant-submit");

const restaurantFields = {
  name: document.querySelector("#restaurant-name"),
  cuisine: document.querySelector("#restaurant-cuisine"),
  address: document.querySelector("#restaurant-address"),
  rating: document.querySelector("#restaurant-rating"),
};

const menuSection = document.querySelector("#menu-management");
const menuRestaurantName = document.querySelector("#menu-restaurant-name");
const menuStatus = document.querySelector("#menu-status");
const menuList = document.querySelector("#menu-list");
const menuForm = document.querySelector("#menu-form");
const menuFormHeading = document.querySelector("#menu-form-heading");
const menuSubmit = document.querySelector("#menu-submit");
const menuCancelEdit = document.querySelector("#menu-cancel-edit");
const menuItemName = document.querySelector("#menu-item-name");
const menuItemPrice = document.querySelector("#menu-item-price");
const menuItemAvailable = document.querySelector("#menu-item-available");
const menuItemActive = document.querySelector("#menu-item-active");
const reportsSection = document.querySelector("#reports-management");
const reportsRefresh = document.querySelector("#reports-refresh");
const reportElements = {
  revenue: {
    status: document.querySelector("#revenue-report-status"),
    rows: document.querySelector("#revenue-report-rows"),
  },
  orderCounts: {
    status: document.querySelector("#order-count-report-status"),
    rows: document.querySelector("#order-count-report-rows"),
  },
  popularItems: {
    status: document.querySelector("#popular-items-report-status"),
    rows: document.querySelector("#popular-items-report-rows"),
  },
};

// Login elements
const loginForm = document.querySelector("#management-login-form");
const loginEmail = document.querySelector("#login-email");
const loginPassword = document.querySelector("#login-password");
const loginStatus = document.querySelector("#login-status");
const logoutButton = document.querySelector("#management-logout");

let restaurants = [];
let menuItems = [];
let editingItemId = null;
let accessToken = null;

function setStatus(element, message, isError = false) {
  element.textContent = message;
  element.classList.toggle("error", isError);
}

// General API request function.
// Automatically includes the JWT after a successful login.
async function requestJson(url, options = {}) {
  const response = await fetch(url, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...options.headers,
      ...(accessToken && {
        Authorization: `Bearer ${accessToken}`,
      }),
    },
  });

  if (!response.ok) {
    let detail = `${response.status} ${response.statusText}`;

    try {
      const body = await response.json();

      if (body.detail) {
        detail =
          typeof body.detail === "string"
            ? body.detail
            : JSON.stringify(body.detail);
      }
    } catch (error) {
      // Keep the HTTP status as the useful error when there is no JSON body.
    }

    const error = new Error(detail);
    error.status = response.status;
    throw error;
  }

  return response.json();
}

// Login using OAuth2PasswordRequestForm.
loginForm.addEventListener("submit", async (event) => {
  event.preventDefault();

  const formData = new URLSearchParams();
  formData.append("username", loginEmail.value.trim());
  formData.append("password", loginPassword.value);

  setStatus(loginStatus, "Logging in...");

  try {
    const response = await fetch("/auth/login", {
      method: "POST",
      headers: {
        "Content-Type": "application/x-www-form-urlencoded",
      },
      body: formData,
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(
        typeof data.detail === "string"
          ? data.detail
          : "Login failed."
      );
    }

    accessToken = data.access_token;
    const user = await requestJson("/customers/me");

    loginPassword.value = "";
    setStatus(loginStatus, "Successfully logged in.");
    logoutButton.hidden = false;
    reportsSection.hidden = user.role !== "admin";

    await loadRestaurants();

    if (user.role === "admin") {
      await loadReports();
    }
  } catch (error) {
    accessToken = null;
    logoutButton.hidden = true;
    reportsSection.hidden = true;
    clearReports();

    setStatus(
      loginStatus,
      `Login failed: ${error.message}`,
      true
    );
  }
});

// Logout and remove the stored token.
logoutButton.addEventListener("click", () => {
  accessToken = null;

  logoutButton.hidden = true;
  loginPassword.value = "";

  setStatus(loginStatus, "You have logged out.");

  resetMenuForm();
  clearRestaurantFields();

  restaurantSelect.value = "";
  menuSection.hidden = true;
  reportsSection.hidden = true;
  clearReports();

  restaurantFormHeading.textContent = "Create a restaurant";
  restaurantSubmit.textContent = "Create restaurant";
});

function selectedRestaurant() {
  const id = Number(restaurantSelect.value);

  return restaurants.find(
    (restaurant) => restaurant.id === id
  );
}

function clearRestaurantFields() {
  Object.values(restaurantFields).forEach((field) => {
    field.value = "";
  });
}

function renderRestaurants() {
  restaurantList.replaceChildren();

  restaurantSelect.replaceChildren(
    new Option("Create a new restaurant", "")
  );

  restaurants.forEach((restaurant) => {
    restaurantSelect.append(
      new Option(
        `${restaurant.name} (#${restaurant.id})`,
        restaurant.id
      )
    );

    const row = document.createElement("li");

    row.append(
      document.createTextNode(
        `${restaurant.name} | ${restaurant.cuisine} | ${restaurant.address} | Rating: ${restaurant.rating.toFixed(1)} `
      )
    );

    const editButton = document.createElement("button");
    editButton.type = "button";
    editButton.textContent = "Edit restaurant and menu";

    editButton.addEventListener("click", () => {
      restaurantSelect.value = String(restaurant.id);
      selectRestaurant();
    });

    row.append(editButton);
    restaurantList.append(row);
  });

  if (!restaurants.length) {
    restaurantList.append(
      document.createTextNode("No restaurants available yet.")
    );
  }
}

async function loadRestaurants(selectedId = "") {
  setStatus(restaurantStatus, "Loading restaurants...");

  try {
    restaurants = await requestJson("/restaurants");

    renderRestaurants();

    restaurantSelect.value = selectedId;

    setStatus(
      restaurantStatus,
      restaurants.length ? "" : "No restaurants available yet."
    );

    if (selectedId) {
      await selectRestaurant();
    }
  } catch (error) {
    setStatus(
      restaurantStatus,
      `Restaurants could not be loaded: ${error.message}`,
      true
    );
  }
}

async function loadMenu(restaurant) {
  menuItems = [];
  menuList.replaceChildren();

  setStatus(menuStatus, "Loading menu...");

  try {
    menuItems = await requestJson(
      `/restaurants/${restaurant.id}/menu/items?include_unavailable=true`
    );

    renderMenu();
  } catch (error) {
    if (error.status === 404) {
      renderMenu();
      return;
    }

    setStatus(
      menuStatus,
      `Menu could not be loaded: ${error.message}`,
      true
    );
  }
}

function renderReportRows(tbody, rows, values) {
  tbody.replaceChildren();

  rows.forEach((row) => {
    const tableRow = document.createElement("tr");

    values(row).forEach((value) => {
      const cell = document.createElement("td");
      cell.textContent = value;
      tableRow.append(cell);
    });

    tbody.append(tableRow);
  });
}

async function loadReport(url, elements, emptyMessage, values) {
  setStatus(elements.status, "Loading report...");

  try {
    const rows = await requestJson(url);
    renderReportRows(elements.rows, rows, values);
    setStatus(elements.status, rows.length ? "" : emptyMessage);
  } catch (error) {
    elements.rows.replaceChildren();
    setStatus(
      elements.status,
      `Report could not be loaded: ${error.message}`,
      true
    );
  }
}

async function loadReports() {
  const currency = new Intl.NumberFormat(undefined, {
    style: "currency",
    currency: "USD",
  });

  await Promise.all([
    loadReport(
      "/reports/revenue-by-restaurant",
      reportElements.revenue,
      "No delivered revenue to report.",
      (row) => [row.restaurant_name, currency.format(row.revenue)]
    ),
    loadReport(
      "/reports/order-counts-by-status",
      reportElements.orderCounts,
      "No order statuses to report.",
      (row) => [row.status, String(row.count)]
    ),
    loadReport(
      "/reports/most-ordered-items",
      reportElements.popularItems,
      "No ordered items to report.",
      (row) => [row.item_name, String(row.quantity_ordered)]
    ),
  ]);
}

function clearReports() {
  Object.values(reportElements).forEach(({ status, rows }) => {
    setStatus(status, "");
    rows.replaceChildren();
  });
}

function renderMenu() {
  menuList.replaceChildren();

  if (!menuItems.length) {
    setStatus(menuStatus, "No menu items yet. Add the first one below.");
    return;
  }

  setStatus(menuStatus, "");

  menuItems.forEach((item) => {
    const row = document.createElement("li");

    row.append(
      document.createTextNode(
        `${item.name} | $${item.price.toFixed(2)} | ${
          !item.active
            ? "Deactivated"
            : item.available
              ? "Available"
              : "Unavailable"
        } `
      )
    );

    const editButton = document.createElement("button");
    editButton.type = "button";
    editButton.textContent = "Edit item";

    editButton.addEventListener("click", () => {
      editingItemId = item.item_id;

      menuItemName.value = item.name;
      menuItemPrice.value = item.price;
      menuItemAvailable.checked = item.available;
      menuItemActive.checked = item.active;

      menuFormHeading.textContent =
        `Edit menu item #${item.item_id}`;

      menuSubmit.textContent = "Save menu item";
      menuCancelEdit.hidden = false;

      menuItemName.focus();
    });

    row.append(editButton);
    menuList.append(row);
  });
}

async function selectRestaurant() {
  const restaurant = selectedRestaurant();

  if (!restaurant) {
    restaurantFormHeading.textContent = "Create a restaurant";
    restaurantSubmit.textContent = "Create restaurant";

    clearRestaurantFields();
    menuSection.hidden = true;

    return;
  }

  restaurantFields.name.value = restaurant.name;
  restaurantFields.cuisine.value = restaurant.cuisine;
  restaurantFields.address.value = restaurant.address;
  restaurantFields.rating.value = restaurant.rating;

  restaurantFormHeading.textContent =
    `Edit restaurant #${restaurant.id}`;

  restaurantSubmit.textContent = "Save restaurant";

  menuSection.hidden = false;
  menuRestaurantName.textContent = restaurant.name;

  resetMenuForm();

  await loadMenu(restaurant);
}

function resetMenuForm() {
  editingItemId = null;

  menuForm.reset();

  menuFormHeading.textContent = "Add a menu item";
  menuSubmit.textContent = "Add menu item";
  menuCancelEdit.hidden = true;
}

restaurantSelect.addEventListener("change", selectRestaurant);

// Create or update a restaurant.
restaurantForm.addEventListener("submit", async (event) => {
  event.preventDefault();

  const restaurant = selectedRestaurant();

  const payload = {
    name: restaurantFields.name.value.trim(),
    cuisine: restaurantFields.cuisine.value.trim(),
    address: restaurantFields.address.value.trim(),
    rating: Number(restaurantFields.rating.value),
  };

  try {
    const saved = restaurant
      ? await requestJson(`/restaurants/${restaurant.id}`, {
          method: "PATCH",
          body: JSON.stringify(payload),
        })
      : await requestJson("/restaurants", {
          method: "POST",
          body: JSON.stringify(payload),
        });

    await loadRestaurants(String(saved.id));

    setStatus(
      restaurantStatus,
      `Restaurant "${saved.name}" saved.`
    );
  } catch (error) {
    setStatus(
      restaurantStatus,
      `Restaurant could not be saved: ${error.message}`,
      true
    );
  }
});

// Create or update a menu item.
menuForm.addEventListener("submit", async (event) => {
  event.preventDefault();

  const restaurant = selectedRestaurant();

  if (!restaurant) return;

  const payload = {
    name: menuItemName.value.trim(),
    price: Number(menuItemPrice.value),
    available: menuItemAvailable.checked,
    active: menuItemActive.checked,
  };

  const url =
    editingItemId === null
      ? `/restaurants/${restaurant.id}/menu/items`
      : `/restaurants/${restaurant.id}/menu/items/${editingItemId}`;

  try {
    await requestJson(url, {
      method: editingItemId === null ? "POST" : "PATCH",
      body: JSON.stringify(payload),
    });

    resetMenuForm();

    await loadMenu(restaurant);

    setStatus(menuStatus, "Menu item saved.");
  } catch (error) {
    setStatus(
      menuStatus,
      `Menu item could not be saved: ${error.message}`,
      true
    );
  }
});

menuCancelEdit.addEventListener("click", resetMenuForm);
reportsRefresh.addEventListener("click", loadReports);

// Load the public restaurant list when the page opens.
loadRestaurants();
