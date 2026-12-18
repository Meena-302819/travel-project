const API = ""; // Same origin when served by FastAPI
const LOGO_FALLBACK = "/assets/tripora_agencies_logo.JPEG.jpeg";

window.addEventListener("scroll", () => {
  document.getElementById("navbar").classList.toggle("scrolled", window.scrollY > 40);
});

async function loadData() {
  // Destinations
  const destRes = await fetch(`${API}/api/destinations`);
  const destinations = await destRes.json();
  document.getElementById("destinations-grid").innerHTML = destinations.map(d => `
    <div class="dest-card">
      <img src="${d.image_url || LOGO_FALLBACK}" alt="${d.name}" loading="lazy" onerror="this.onerror=null;this.src='${LOGO_FALLBACK}';" />
      <div class="dest-overlay">
        <h3>${d.name}</h3>
        <small>${d.tagline} · Best: ${d.best_time}</small>
      </div>
    </div>
  `).join("");

  // Packages + Comparison Table
  const pkgRes = await fetch(`${API}/api/packages`);
  const packages = await pkgRes.json();
  document.getElementById("packages-grid").innerHTML = packages.map(p => `
    <article class="card">
      <div class="card-img">
        <img src="${p.image_url || LOGO_FALLBACK}" alt="${p.title}" loading="lazy" onerror="this.onerror=null;this.src='${LOGO_FALLBACK}';" />
        <span class="badge-off">${p.discount_label}</span>
      </div>
      <div class="card-body">
        <h3>${p.title}</h3>
        <p style="color:#52626d;font-size:.9rem;">${p.duration} · ${p.highlights}</p>
        <div class="card-foot">
          <div><span class="price">₹${p.price_inr.toLocaleString("en-IN")}</span><span class="old-price">₹${p.old_price_inr.toLocaleString("en-IN")}</span></div>
          <a href="#booking" class="btn-unique" style="padding:8px 16px;font-size:.84rem;">Book</a>
        </div>
      </div>
    </article>
  `).join("");

  document.getElementById("compare-body").innerHTML = packages.map(p => `
    <tr>
      <td><strong>${p.title}</strong></td>
      <td>${p.category}</td>
      <td>${p.duration}</td>
      <td>₹${p.price_inr.toLocaleString("en-IN")}</td>
      <td>${p.includes_hotel ? "Yes" : "No"}</td>
      <td>${p.includes_meals ? "Yes" : "No"}</td>
      <td>${p.includes_transfers ? "Yes" : "No"}</td>
      <td>${p.includes_guide ? "Yes" : "No"}</td>
    </tr>
  `).join("");

  // Hotels
  const hotelRes = await fetch(`${API}/api/hotels`);
  const hotels = await hotelRes.json();
  document.getElementById("hotels-grid").innerHTML = hotels.map(h => `
    <article class="card">
      <div class="card-img"><img src="${h.image_url || LOGO_FALLBACK}" alt="${h.name}" loading="lazy" onerror="this.onerror=null;this.src='${LOGO_FALLBACK}';" /></div>
      <div class="card-body">
        <h3>${h.name} ⭐ ${h.rating}</h3>
        <p style="color:#52626d;font-size:.88rem;">${h.location} · ${h.room_type}</p>
        <p style="color:#52626d;font-size:.84rem;">${h.facilities}</p>
        <div class="card-foot">
          <span class="price">₹${h.price_per_night_inr.toLocaleString("en-IN")} <small style="font-weight:400;">/night</small></span>
          <a href="#booking" class="btn-unique" style="padding:8px 16px;font-size:.84rem;">Reserve</a>
        </div>
      </div>
    </article>
  `).join("");
}

// Trip Planner
document.getElementById("trip-planner-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const payload = {
    destination: document.getElementById("tp-dest").value,
    start_date: document.getElementById("tp-date").value,
    days: Number(document.getElementById("tp-days").value),
    travelers: Number(document.getElementById("tp-travelers").value),
    style: document.getElementById("tp-style").value,
  };
  const res = await fetch(`${API}/api/trip-planner`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const data = await res.json();
  document.getElementById("tp-result").innerHTML =
    data.itinerary.map(i => `<p><strong>${i.day}:</strong> ${i.plan}</p>`).join("");
});

// Chatbot
document.getElementById("chat-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const input = document.getElementById("chat-input");
  const box = document.getElementById("chat-box");
  const q = input.value.trim();
  if (!q) return;
  box.innerHTML += `<div class="msg user">${q}</div>`;
  input.value = "";
  const res = await fetch(`${API}/api/chatbot`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ query: q }),
  });
  const data = await res.json();
  box.innerHTML += `<div class="msg bot">${data.reply}</div>`;
  box.scrollTop = box.scrollHeight;
});

// Budget Calculator
document.getElementById("budget-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const payload = {
    days: Number(document.getElementById("b-days").value),
    travelers: Number(document.getElementById("b-travelers").value),
    stay_per_night: Number(document.getElementById("b-stay").value),
    food_per_day: Number(document.getElementById("b-food").value),
    transport_per_day: Number(document.getElementById("b-transport").value),
    activities_total: Number(document.getElementById("b-activities").value),
  };
  const res = await fetch(`${API}/api/budget`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const data = await res.json();
  document.getElementById("budget-result").textContent =
    `Estimated Total: ₹${data.estimated_total_inr.toLocaleString("en-IN")} (Stay: ₹${data.stay_total.toLocaleString("en-IN")}, Food: ₹${data.food_total.toLocaleString("en-IN")})`;
});

// Booking Create
document.getElementById("booking-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const [item_name, price] = document.getElementById("bk-item").value.split("|");
  const payload = {
    item_name,
    unit_price_inr: Number(price),
    travel_dates: document.getElementById("bk-dates").value,
    lead_name: document.getElementById("bk-name").value,
    contact_info: document.getElementById("bk-contact").value,
    travelers: Number(document.getElementById("bk-travelers").value),
    special_requests: document.getElementById("bk-notes").value,
  };
  const res = await fetch(`${API}/api/bookings`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const data = await res.json();
  document.getElementById("booking-confirm").innerHTML = `
    <div style="background:#e6f3f4;padding:12px;border-radius:10px;border:1px solid #b9dde0;">
      <strong>Booking Reference: ${data.booking_reference}</strong><br/>
      ${data.item_name} · Total: ₹${data.total_inr.toLocaleString("en-IN")} (${data.status})
    </div>`;
});

// Booking Lookup
document.getElementById("lookup-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const ref = document.getElementById("lu-ref").value.trim();
  const contact = document.getElementById("lu-contact").value.trim();
  const url = contact
    ? `${API}/api/bookings/${ref}?contact=${encodeURIComponent(contact)}`
    : `${API}/api/bookings/${ref}`;
  const res = await fetch(url);
  const el = document.getElementById("lookup-result");
  if (!res.ok) {
    el.innerHTML = `<p style="color:#b42318;">Booking reference kidaikkala.</p>`;
    return;
  }
  const b = await res.json();
  el.innerHTML = `<p><strong>${b.booking_reference}</strong> — ${b.item_name} (${b.lead_name}), ₹${b.total_inr.toLocaleString("en-IN")}</p>`;
});

// Contact
document.getElementById("contact-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const payload = {
    name: document.getElementById("c-name").value,
    email: document.getElementById("c-email").value,
    message: document.getElementById("c-msg").value,
  };
  const res = await fetch(`${API}/api/contact`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const data = await res.json();
  document.getElementById("contact-status").textContent = data.message;
  e.target.reset();
});

loadData();
