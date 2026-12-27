
/* =========================================
   COMMON HELPER FUNCTIONS
========================================= */

function showMessage(elementId, message, type = "success") {
    const element = document.getElementById(elementId);

    if (!element) return;

    element.textContent = message;

    const colors = {
        success: "green",
        error: "red",
        info: "blue"
    };

    element.style.color = colors[type] || "black";
}

function createInput(value, type = "text") {
    const input = document.createElement("input");

    input.type = type;
    input.value = value ?? "";
    input.style.width = "100%";
    input.style.minWidth = "90px";
    input.style.padding = "7px";
    input.style.boxSizing = "border-box";

    return input;
}

function createSelect(options, selectedValue) {
    const select = document.createElement("select");

    select.style.width = "100%";
    select.style.padding = "7px";

    options.forEach(function (value) {
        const option = document.createElement("option");

        option.value = value;
        option.textContent = value;

        if (value === selectedValue) {
            option.selected = true;
        }

        select.appendChild(option);
    });

    return select;
}

function createButton(text, className, backgroundColor) {
    const button = document.createElement("button");

    button.type = "button";
    button.textContent = text;
    button.className = className;
    button.style.margin = "3px";

    if (backgroundColor) {
        button.style.backgroundColor = backgroundColor;
        button.style.color = "white";
    }

    return button;
}


/* =========================================
   MOBILE MENU
========================================= */

const menuBtn = document.getElementById("menuBtn");
const navLinks = document.getElementById("navLinks");

if (menuBtn && navLinks) {
    menuBtn.addEventListener("click", function () {
        navLinks.classList.toggle("active");
    });
}


/* =========================================
   DONOR REGISTRATION
========================================= */

const registerForm = document.getElementById("registerForm");

if (registerForm) {
    registerForm.addEventListener("submit", async function (event) {
        event.preventDefault();

        const fullName = document.getElementById("fullName").value.trim();
        const email = document.getElementById("email").value.trim();
        const password = document.getElementById("password").value;
        const confirmPassword = document.getElementById("confirmPassword").value;
        const phone = document.getElementById("phone").value.trim();
        const dob = document.getElementById("dob").value;
        const gender = document.getElementById("gender").value;
        const bloodGroup = document.getElementById("bloodGroup").value;
        const city = document.getElementById("city").value.trim();
        const address = document.getElementById("address").value.trim();
        const availability = document.getElementById("availability").value;

        const message = document.getElementById("registerMessage");

        if (password.length < 6) {
            showMessage("registerMessage", "Password must contain at least 6 characters.", "error");
            return;
        }

        if (password !== confirmPassword) {
            showMessage("registerMessage", "Passwords do not match.", "error");
            return;
        }

        if (!/^[0-9]{10}$/.test(phone)) {
            showMessage("registerMessage", "Enter a valid 10-digit phone number.", "error");
            return;
        }

        if (!dob) {
            showMessage("registerMessage", "Please select your date of birth.", "error");
            return;
        }

        const birthDate = new Date(dob);
        const today = new Date();

        let age = today.getFullYear() - birthDate.getFullYear();

        if (
            today.getMonth() < birthDate.getMonth() ||
            (today.getMonth() === birthDate.getMonth() &&
                today.getDate() < birthDate.getDate())
        ) {
            age--;
        }

        if (age < 18) {
            showMessage("registerMessage", "You must be at least 18 years old.", "error");
            return;
        }

        showMessage("registerMessage", "Registering... Please wait.", "info");

        try {
            const response = await fetch("/api/donor/register", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    full_name: fullName,
                    email: email,
                    password: password,
                    phone: phone,
                    date_of_birth: dob,
                    gender: gender,
                    blood_group: bloodGroup,
                    city: city,
                    address: address,
                    availability: availability
                })
            });

            const result = await response.json();

            if (!response.ok) {
                throw new Error(result.message || "Registration failed.");
            }

            showMessage("registerMessage", result.message || "Registration successful!", "success");
            registerForm.reset();

        } catch (error) {
            showMessage("registerMessage", error.message || "Backend connection failed.", "error");
            console.error(error);
        }
    });
}


/* =========================================
   PASSWORD SHOW / HIDE
========================================= */

const togglePassword = document.getElementById("togglePassword");

if (togglePassword) {
    togglePassword.addEventListener("click", function () {
        const passwordInput = document.getElementById("loginPassword");

        if (!passwordInput) return;

        if (passwordInput.type === "password") {
            passwordInput.type = "text";
            togglePassword.textContent = "Hide";
        } else {
            passwordInput.type = "password";
            togglePassword.textContent = "Show";
        }
    });
}


/* =========================================
   DONOR LOGIN
========================================= */

const loginForm = document.getElementById("loginForm");

if (loginForm) {
    loginForm.addEventListener("submit", async function (event) {
        event.preventDefault();

        const email = document.getElementById("loginEmail").value.trim();
        const password = document.getElementById("loginPassword").value;

        if (!email || !password) {
            showMessage("loginMessage", "Please enter email and password.", "error");
            return;
        }

        if (password.length < 6) {
            showMessage("loginMessage", "Password must contain at least 6 characters.", "error");
            return;
        }

        showMessage("loginMessage", "Logging in... Please wait.", "info");

        try {
            const response = await fetch("/api/donor/login", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    email: email,
                    password: password
                })
            });

            const result = await response.json();

            if (!response.ok) {
                throw new Error(result.message || "Login failed.");
            }

            localStorage.setItem(
                "loggedInDonor",
                JSON.stringify(result.donor)
            );

            showMessage("loginMessage", result.message || "Login successful!", "success");

            window.location.assign("/donor-dashboard.html");

        } catch (error) {
            showMessage("loginMessage", error.message || "Backend connection failed.", "error");
            console.error(error);
        }
    });
}


/* =========================================
   DONOR SEARCH
========================================= */

const searchBtn = document.getElementById("searchBtn");

if (searchBtn) {
    searchBtn.addEventListener("click", function () {
        const bloodGroup = document.getElementById("searchBlood").value;

        const city = document.getElementById("searchCity").value
            .trim()
            .toLowerCase();

        const donors = document.querySelectorAll(".donor-card");

        let count = 0;

        donors.forEach(function (donor) {
            const donorBlood = donor.dataset.blood;
            const donorCity = (donor.dataset.city || "").toLowerCase();

            const bloodMatch =
                bloodGroup === "" || bloodGroup === donorBlood;

            const cityMatch =
                city === "" || donorCity.includes(city);

            if (bloodMatch && cityMatch) {
                donor.style.display = "";
                count++;
            } else {
                donor.style.display = "none";
            }
        });

        const resultCount = document.getElementById("resultCount");
        const noResults = document.getElementById("noResults");

        if (resultCount) {
            resultCount.textContent = count + " donor(s) found";
        }

        if (noResults) {
            noResults.style.display = count === 0 ? "block" : "none";
        }
    });
}


/* =========================================
   ADMIN DASHBOARD SEARCH
========================================= */

const adminSearch = document.getElementById("adminSearch");

if (adminSearch) {
    adminSearch.addEventListener("input", function () {
        const searchValue = adminSearch.value.toLowerCase();

        const rows = document.querySelectorAll("#adminDonorTable tr");

        rows.forEach(function (row) {
            row.style.display = row.textContent.toLowerCase().includes(searchValue)
                ? ""
                : "none";
        });
    });
}


/* =========================================
   ADMIN DASHBOARD INITIALIZATION
========================================= */

async function initializeAdminDashboard() {
    const donorTable = document.getElementById("adminDonorTable");

    if (!donorTable) return;

    await Promise.all([
        loadAdminDashboard(),
        loadAdminBloodRequests(),
        loadAdminSeekers()
    ]);
}

if (document.readyState === "loading") {
    document.addEventListener(
        "DOMContentLoaded",
        initializeAdminDashboard,
        { once: true }
    );
} else {
    initializeAdminDashboard();
}


/* =========================================
   ADMIN DONOR DASHBOARD DATA
========================================= */

async function loadAdminDashboard() {
    const donorTable = document.getElementById("adminDonorTable");

    if (!donorTable) return;

    try {
        const response = await fetch("/api/admin/dashboard", {
            method: "GET",
            credentials: "include"
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.message || "Dashboard loading failed.");
        }

        document.getElementById("totalDonors").textContent = result.total_donors;
        document.getElementById("availableDonors").textContent = result.available_donors;
        document.getElementById("bloodGroups").textContent = result.blood_groups;
        document.getElementById("totalSeekers").textContent = result.total_seekers;

        const fragment = document.createDocumentFragment();

        if (!result.donors || result.donors.length === 0) {
            const row = document.createElement("tr");
            const cell = document.createElement("td");

            cell.colSpan = 6;
            cell.style.textAlign = "center";
            cell.textContent = "No donors found.";

            row.appendChild(cell);
            fragment.appendChild(row);

        } else {
            result.donors.forEach(function (donor) {
                const row = document.createElement("tr");

                const nameCell = document.createElement("td");
                nameCell.textContent = donor.full_name ?? "-";

                const bloodCell = document.createElement("td");
                bloodCell.textContent = donor.blood_group ?? "-";

                const cityCell = document.createElement("td");
                cityCell.textContent = donor.city ?? "-";

                const phoneCell = document.createElement("td");
                phoneCell.textContent = donor.phone ?? "-";

                const statusCell = document.createElement("td");
                const status = document.createElement("span");

                status.className =
                    donor.availability === "Available"
                        ? "available"
                        : "unavailable";

                status.textContent = donor.availability ?? "-";
                statusCell.appendChild(status);

                const actionCell = document.createElement("td");

                const editButton = createButton("Edit", "login-submit");

                editButton.addEventListener("click", function () {
                    const nameInput = createInput(donor.full_name);
                    const bloodInput = createSelect(
                        ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"],
                        donor.blood_group
                    );
                    const cityInput = createInput(donor.city);
                    const phoneInput = createInput(donor.phone, "tel");
                    const availabilityInput = createSelect(
                        ["Available", "Not Available"],
                        donor.availability
                    );

                    nameCell.replaceChildren(nameInput);
                    bloodCell.replaceChildren(bloodInput);
                    cityCell.replaceChildren(cityInput);
                    phoneCell.replaceChildren(phoneInput);
                    statusCell.replaceChildren(availabilityInput);

                    const saveButton = createButton("Save", "login-submit", "#198754");
                    const cancelButton = createButton("Cancel", "login-submit", "#6c757d");

                    actionCell.replaceChildren(saveButton, cancelButton);

                    cancelButton.addEventListener("click", function () {
                        loadAdminDashboard();
                    });

                    saveButton.addEventListener("click", async function () {
                        const updatedData = {
                            donor_id: donor.donor_id,
                            full_name: nameInput.value.trim(),
                            blood_group: bloodInput.value,
                            city: cityInput.value.trim(),
                            phone: phoneInput.value.trim(),
                            availability: availabilityInput.value
                        };

                        if (
                            !updatedData.full_name ||
                            !updatedData.phone ||
                            !updatedData.city
                        ) {
                            showMessage(
                                "dashboardMessage",
                                "All donor fields are required.",
                                "error"
                            );
                            return;
                        }

                        if (!/^[0-9]{10}$/.test(updatedData.phone)) {
                            showMessage(
                                "dashboardMessage",
                                "Enter a valid 10-digit phone number.",
                                "error"
                            );
                            return;
                        }

                        saveButton.disabled = true;
                        saveButton.textContent = "Saving...";

                        try {
                            const updateResponse = await fetch(
                                "/api/admin/update-donor",
                                {
                                    method: "PUT",
                                    headers: {
                                        "Content-Type": "application/json"
                                    },
                                    credentials: "include",
                                    body: JSON.stringify(updatedData)
                                }
                            );

                            const updateResult = await updateResponse.json();

                            if (!updateResponse.ok) {
                                throw new Error(
                                    updateResult.message || "Donor update failed."
                                );
                            }

                            await loadAdminDashboard();

                            showMessage(
                                "dashboardMessage",
                                updateResult.message || "Donor details updated successfully!",
                                "success"
                            );

                        } catch (error) {
                            showMessage(
                                "dashboardMessage",
                                "Update failed: " + error.message,
                                "error"
                            );

                            saveButton.disabled = false;
                            saveButton.textContent = "Save";
                        }
                    });
                });

                const deleteButton = createButton(
                    "Delete",
                    "login-submit",
                    "#dc3545"
                );

                deleteButton.addEventListener("click", function () {
                    const confirmText = document.createElement("span");
                    confirmText.textContent = " Delete this donor? ";

                    const confirmButton = createButton(
                        "Yes, Delete",
                        "login-submit",
                        "#dc3545"
                    );

                    const cancelButton = createButton(
                        "Cancel",
                        "login-submit",
                        "#6c757d"
                    );

                    actionCell.replaceChildren(
                        confirmText,
                        confirmButton,
                        cancelButton
                    );

                    cancelButton.addEventListener("click", function () {
                        loadAdminDashboard();
                    });

                    confirmButton.addEventListener("click", async function () {
                        confirmButton.disabled = true;
                        confirmButton.textContent = "Deleting...";

                        try {
                            const deleteResponse = await fetch(
                                `/api/admin/delete-donor/${donor.donor_id}`,
                                {
                                    method: "DELETE",
                                    credentials: "include"
                                }
                            );

                            const deleteResult = await deleteResponse.json();

                            if (!deleteResponse.ok) {
                                throw new Error(
                                    deleteResult.message || "Donor deletion failed."
                                );
                            }

                            await loadAdminDashboard();

                            showMessage(
                                "dashboardMessage",
                                deleteResult.message || "Donor deleted successfully!",
                                "success"
                            );

                        } catch (error) {
                            showMessage(
                                "dashboardMessage",
                                "Delete failed: " + error.message,
                                "error"
                            );

                            confirmButton.disabled = false;
                            confirmButton.textContent = "Yes, Delete";
                        }
                    });
                });

                actionCell.append(editButton, deleteButton);

                row.append(
                    nameCell,
                    bloodCell,
                    cityCell,
                    phoneCell,
                    statusCell,
                    actionCell
                );

                fragment.appendChild(row);
            });
        }

        donorTable.replaceChildren(fragment);

    } catch (error) {
        console.error("Admin Dashboard Error:", error);

        showMessage(
            "dashboardMessage",
            "Unable to load dashboard data: " + error.message,
            "error"
        );
    }
}


/* =========================================
   ADMIN BLOOD REQUESTS
========================================= */

async function loadAdminBloodRequests() {
    const requestTable = document.getElementById("adminBloodRequestTable");

    if (!requestTable) return;

    try {
        const response = await fetch("/api/admin/blood-requests", {
            method: "GET",
            credentials: "include"
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(
                result.message || "Unable to load blood requests."
            );
        }

        const fragment = document.createDocumentFragment();

        if (!result.requests || result.requests.length === 0) {
            const row = document.createElement("tr");
            const cell = document.createElement("td");

            cell.colSpan = 8;
            cell.style.textAlign = "center";
            cell.textContent = "No blood requests found.";

            row.appendChild(cell);
            fragment.appendChild(row);

        } else {
            result.requests.forEach(function (item) {
                const row = document.createElement("tr");

                const values = [
                    item.seeker_name,
                    item.blood_group,
                    item.units_required,
                    item.hospital_name,
                    item.city,
                    item.required_date
                ];

                values.forEach(function (value) {
                    const cell = document.createElement("td");
                    cell.textContent = value ?? "-";
                    row.appendChild(cell);
                });

                const statusCell = document.createElement("td");

                const statusSelect = createSelect(
                    ["Pending", "Approved", "Completed", "Cancelled"],
                    item.request_status
                );

                statusCell.appendChild(statusSelect);
                row.appendChild(statusCell);

                const actionCell = document.createElement("td");

                const updateButton = createButton(
                    "Update",
                    "login-submit"
                );

                updateButton.addEventListener("click", async function () {
                    await updateBloodRequestStatus(
                        item.request_id,
                        statusSelect.value
                    );
                });

                actionCell.appendChild(updateButton);
                row.appendChild(actionCell);

                fragment.appendChild(row);
            });
        }

        requestTable.replaceChildren(fragment);

    } catch (error) {
        console.error("Blood Request Error:", error);

        requestTable.replaceChildren();

        const row = document.createElement("tr");
        const cell = document.createElement("td");

        cell.colSpan = 8;
        cell.style.textAlign = "center";
        cell.textContent = "Unable to load blood requests.";

        row.appendChild(cell);
        requestTable.appendChild(row);

        showMessage("bloodRequestMessage", error.message, "error");
    }
}


/* =========================================
   UPDATE BLOOD REQUEST STATUS
========================================= */

async function updateBloodRequestStatus(requestId, status) {
    showMessage(
        "bloodRequestMessage",
        "Updating blood request status...",
        "info"
    );

    try {
        const response = await fetch(
            "/api/admin/update-request-status",
            {
                method: "PUT",
                headers: {
                    "Content-Type": "application/json"
                },
                credentials: "include",
                body: JSON.stringify({
                    request_id: requestId,
                    request_status: status
                })
            }
        );

        const result = await response.json();

        if (!response.ok) {
            throw new Error(
                result.message || "Status update failed."
            );
        }

        await loadAdminBloodRequests();

        showMessage(
            "bloodRequestMessage",
            result.message || "Blood request status updated successfully!",
            "success"
        );

    } catch (error) {
        showMessage(
            "bloodRequestMessage",
            "Update failed: " + error.message,
            "error"
        );
    }
}


/* =========================================
   ADMIN SEEKER MANAGEMENT
========================================= */

async function loadAdminSeekers() {
    const seekerTable = document.getElementById("adminSeekerTable");

    if (!seekerTable) return;

    try {
        const response = await fetch("/api/admin/seekers", {
            method: "GET",
            credentials: "include"
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(
                result.message || "Unable to load seekers."
            );
        }

        const fragment = document.createDocumentFragment();

        if (!result.seekers || result.seekers.length === 0) {
            const row = document.createElement("tr");
            const cell = document.createElement("td");

            cell.colSpan = 7;
            cell.style.textAlign = "center";
            cell.textContent = "No seekers found.";

            row.appendChild(cell);
            fragment.appendChild(row);

        } else {
            result.seekers.forEach(function (item) {
                const row = document.createElement("tr");

                const values = [
                    item.seeker_id,
                    item.full_name,
                    item.email,
                    item.phone,
                    item.city,
                    item.created_at
                ];

                const cells = [];

                values.forEach(function (value) {
                    const cell = document.createElement("td");
                    cell.textContent = value ?? "-";

                    cells.push(cell);
                    row.appendChild(cell);
                });

                const actionCell = document.createElement("td");

                const editButton = createButton(
                    "Edit",
                    "edit-btn"
                );

                editButton.addEventListener("click", function () {
                    const nameInput = createInput(item.full_name);
                    const phoneInput = createInput(item.phone, "tel");
                    const cityInput = createInput(item.city);

                    // ID and Email are not editable.
                    cells[1].replaceChildren(nameInput);
                    cells[3].replaceChildren(phoneInput);
                    cells[4].replaceChildren(cityInput);

                    const saveButton = createButton(
                        "Save",
                        "edit-btn",
                        "#198754"
                    );

                    const cancelButton = createButton(
                        "Cancel",
                        "edit-btn",
                        "#6c757d"
                    );

                    actionCell.replaceChildren(saveButton, cancelButton);

                    cancelButton.addEventListener("click", function () {
                        loadAdminSeekers();
                    });

                    saveButton.addEventListener("click", async function () {
                        const fullName = nameInput.value.trim();
                        const phone = phoneInput.value.trim();
                        const city = cityInput.value.trim();

                        if (!fullName || !phone || !city) {
                            showMessage(
                                "seekerManagementMessage",
                                "All seeker fields are required.",
                                "error"
                            );
                            return;
                        }

                        if (!/^[0-9]{10}$/.test(phone)) {
                            showMessage(
                                "seekerManagementMessage",
                                "Enter a valid 10-digit phone number.",
                                "error"
                            );
                            return;
                        }

                        saveButton.disabled = true;
                        saveButton.textContent = "Saving...";

                        try {
                            const editResponse = await fetch(
                                "/api/admin/update-seeker",
                                {
                                    method: "PUT",
                                    headers: {
                                        "Content-Type": "application/json"
                                    },
                                    credentials: "include",
                                    body: JSON.stringify({
                                        seeker_id: item.seeker_id,
                                        full_name: fullName,
                                        phone: phone,
                                        city: city
                                    })
                                }
                            );

                            const editResult = await editResponse.json();

                            if (!editResponse.ok) {
                                throw new Error(
                                    editResult.message || "Seeker update failed."
                                );
                            }

                            await loadAdminSeekers();

                            showMessage(
                                "seekerManagementMessage",
                                editResult.message || "Seeker updated successfully!",
                                "success"
                            );

                        } catch (error) {
                            showMessage(
                                "seekerManagementMessage",
                                "Unable to update seeker: " + error.message,
                                "error"
                            );

                            saveButton.disabled = false;
                            saveButton.textContent = "Save";
                        }
                    });
                });

                const deleteButton = createButton(
                    "Delete",
                    "delete-donor-btn",
                    "#dc3545"
                );

                deleteButton.addEventListener("click", function () {
                    const confirmText = document.createElement("span");
                    confirmText.textContent = " Delete this seeker? ";

                    const confirmButton = createButton(
                        "Yes, Delete",
                        "delete-donor-btn",
                        "#dc3545"
                    );

                    const cancelButton = createButton(
                        "Cancel",
                        "edit-btn",
                        "#6c757d"
                    );

                    actionCell.replaceChildren(
                        confirmText,
                        confirmButton,
                        cancelButton
                    );

                    cancelButton.addEventListener("click", function () {
                        loadAdminSeekers();
                    });

                    confirmButton.addEventListener("click", async function () {
                        confirmButton.disabled = true;
                        confirmButton.textContent = "Deleting...";

                        try {
                            const deleteResponse = await fetch(
                                `/api/admin/delete-seeker/${item.seeker_id}`,
                                {
                                    method: "DELETE",
                                    credentials: "include"
                                }
                            );

                            const deleteResult = await deleteResponse.json();

                            if (!deleteResponse.ok) {
                                throw new Error(
                                    deleteResult.message || "Seeker deletion failed."
                                );
                            }

                            await loadAdminSeekers();

                            showMessage(
                                "seekerManagementMessage",
                                deleteResult.message || "Seeker deleted successfully!",
                                "success"
                            );

                        } catch (error) {
                            showMessage(
                                "seekerManagementMessage",
                                "Unable to delete seeker: " + error.message,
                                "error"
                            );

                            confirmButton.disabled = false;
                            confirmButton.textContent = "Yes, Delete";
                        }
                    });
                });

                actionCell.append(editButton, deleteButton);
                row.appendChild(actionCell);

                fragment.appendChild(row);
            });
        }

        seekerTable.replaceChildren(fragment);

    } catch (error) {
        console.error("Load Seekers Error:", error);

        seekerTable.replaceChildren();

        const row = document.createElement("tr");
        const cell = document.createElement("td");

        cell.colSpan = 7;
        cell.style.textAlign = "center";
        cell.textContent = "Unable to load seekers.";

        row.appendChild(cell);
        seekerTable.appendChild(row);

        showMessage(
            "seekerManagementMessage",
            error.message,
            "error"
        );
    }
}


/* =========================================
   ADMIN LOGOUT
========================================= */

async function adminLogout() {
    try {
        await fetch("/api/logout", {
            method: "POST",
            credentials: "include"
        });

    } catch (error) {
        console.error("Admin logout error:", error);
    }

    localStorage.removeItem("loggedInAdmin");

    window.location.replace("/admin-login.html");
}
