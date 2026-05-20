const API_BASE = window.API_BASE_URL || "http://localhost:8000";

let genderChart;
let homeworldChart;

async function fetchJson(path) {
  const response = await fetch(`${API_BASE}${path}`);
  if (!response.ok) {
    throw new Error(`Error API ${response.status}`);
  }
  return response.json();
}

function toSpanishLabel(label) {
  const map = {
    male: "masculino",
    female: "femenino",
    hermaphrodite: "hermafrodita",
    "n/a": "no aplica",
    none: "ninguno",
    unknown: "desconocido",
  };
  return map[label] || label;
}

function renderKpis(overview) {
  const entries = [
    ["Total personajes", overview.total_people],
    ["Altura promedio (cm)", overview.avg_height_cm ?? "n/a"],
    ["Masa promedio (kg)", overview.avg_mass_kg ?? "n/a"],
    ["Sin altura", overview.unknown_height_count],
    ["Sin masa", overview.unknown_mass_count],
  ];

  document.getElementById("kpis").innerHTML = entries
    .map(
      ([label, value]) => `
        <article class="kpi">
          <div class="label">${label}</div>
          <div class="value">${value}</div>
        </article>
      `,
    )
    .join("");
}

function renderBarChart(canvasId, chartVar, data, title) {
  const labels = data.map((item) => toSpanishLabel(item.label));
  const values = data.map((item) => item.total);

  if (chartVar) {
    chartVar.destroy();
  }

  return new Chart(document.getElementById(canvasId), {
    type: "bar",
    data: {
      labels,
      datasets: [
        {
          label: title,
          data: values,
          backgroundColor: "rgba(244, 177, 61, 0.68)",
          borderColor: "rgba(244, 177, 61, 1)",
          borderWidth: 1,
        },
      ],
    },
    options: {
      plugins: {
        legend: { display: false },
      },
      scales: {
        x: {
          ticks: { color: "#eaf2fb" },
          grid: { color: "rgba(255,255,255,0.08)" },
        },
        y: {
          ticks: { color: "#eaf2fb", precision: 0 },
          grid: { color: "rgba(255,255,255,0.08)" },
        },
      },
    },
  });
}

function renderPeopleTable(people) {
  const tbody = document.getElementById("peopleBody");
  tbody.innerHTML = people
    .map(
      (person) => `
      <tr>
        <td>${person.name}</td>
        <td>${toSpanishLabel(person.gender ?? "unknown")}</td>
        <td>${person.homeworld ?? "desconocido"}</td>
        <td>${person.height_cm ?? "n/a"}</td>
        <td>${person.mass_kg ?? "n/a"}</td>
        <td>${person.films_count}</td>
      </tr>
    `,
    )
    .join("");
}

function renderTopCharacters(rows) {
  const tbody = document.getElementById("topBody");
  tbody.innerHTML = rows
    .map(
      (item) => `
      <tr>
        <td>${item.name}</td>
        <td>${item.homeworld ?? "desconocido"}</td>
        <td>${item.films_count}</td>
      </tr>
    `,
    )
    .join("");
}

async function loadPeople() {
  const search = document.getElementById("searchInput").value.trim();
  const minHeight = document.getElementById("minHeightInput").value.trim();
  const maxHeight = document.getElementById("maxHeightInput").value.trim();

  const params = new URLSearchParams({ limit: "50" });
  if (search) params.set("search", search);
  if (minHeight) params.set("min_height", minHeight);
  if (maxHeight) params.set("max_height", maxHeight);

  const people = await fetchJson(`/people?${params.toString()}`);
  renderPeopleTable(people);
}

async function bootstrap() {
  const [overview, gender, homeworld, topByFilms] = await Promise.all([
    fetchJson("/stats/overview"),
    fetchJson("/stats/gender"),
    fetchJson("/stats/homeworld?limit=8"),
    fetchJson("/stats/top-by-films?limit=6"),
  ]);

  renderKpis(overview);
  genderChart = renderBarChart("genderChart", genderChart, gender, "Personajes");
  homeworldChart = renderBarChart("homeworldChart", homeworldChart, homeworld, "Personajes");
  renderTopCharacters(topByFilms);
  await loadPeople();
}

document.getElementById("searchButton").addEventListener("click", () => {
  loadPeople().catch((error) => {
    alert(`No se pudo filtrar la data: ${error.message}`);
  });
});

bootstrap().catch((error) => {
  alert(`No se pudo cargar el dashboard: ${error.message}. Ejecuta ETL y API primero.`);
});
