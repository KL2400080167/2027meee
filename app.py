import calendar
import os
import secrets
from datetime import date
from functools import wraps

from flask import (
    Flask,
    abort,
    flash,
    redirect,
    render_template_string,
    request,
    session,
    url_for,
)


app = Flask(__name__)
deployment_mode = os.environ.get("ZAARAH_ENV", "").strip().lower() == "production"
secret_key = os.environ.get("ZAARAH_SECRET_KEY")
if (deployment_mode or "VERCEL" in os.environ) and not secret_key:
    raise RuntimeError("Set ZAARAH_SECRET_KEY before running in production.")
app.secret_key = secret_key or secrets.token_hex(32)
login_username = os.environ.get("ZAARAH_USERNAME")
login_password = os.environ.get("ZAARAH_PASSWORD")
if not login_username or not login_password:
    raise RuntimeError("Set ZAARAH_USERNAME and ZAARAH_PASSWORD before starting the app.")
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=deployment_mode,
    MAX_CONTENT_LENGTH=9 * 1024 * 1024,
)


@app.before_request
def prepare_csrf_token():
    session.setdefault("csrf_token", secrets.token_urlsafe(32))


@app.context_processor
def inject_csrf_token():
    return {"csrf_token": session.get("csrf_token", "")}


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("logged_in"):
            return redirect(url_for("login", next=request.path))
        return view(*args, **kwargs)

    return wrapped


def check_csrf():
    supplied = request.form.get("csrf_token", "")
    expected = session.get("csrf_token", "")
    if not expected or not secrets.compare_digest(supplied, expected):
        abort(400, description="The form expired. Please reload the page and try again.")


BASE = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#f6efe5">
  <title>{{ title }} · Zaarah's Little Progress Space</title>
  <style>
    :root {
      color-scheme: light;
      --cream: #f7f1e8;
      --paper: #fffaf2;
      --paper-deep: #efe3d2;
      --coffee: #735744;
      --chocolate: #493529;
      --rose: #d7a89d;
      --peach: #f0d7c3;
      --sage: #dce8d8;
      --sage-ink: #50694f;
      --ink: #493d34;
      --muted: #88796c;
      --line: #e7d8c6;
      --shadow: 0 12px 30px rgba(83, 61, 43, .09);
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      color: var(--ink);
      background: var(--cream);
      font: 16px/1.6 "Segoe UI", Arial, sans-serif;
    }
    a { color: inherit; }
    button, input, textarea { font: inherit; }
    .site-header {
      position: relative; z-index: 2;
      display: flex; align-items: center; justify-content: space-between;
      gap: 18px; padding: 14px clamp(18px, 5vw, 68px);
      background: rgba(255, 250, 242, .93);
      border-bottom: 1px solid var(--line);
    }
    .brand {
      color: var(--chocolate); text-decoration: none; font-weight: 700;
      letter-spacing: .02em; white-space: nowrap;
    }
    .nav { display: flex; align-items: center; flex-wrap: wrap; gap: 8px; }
    .nav a, .nav button {
      display: inline-block; padding: 8px 13px; border: 0; border-radius: 999px;
      background: transparent; color: var(--coffee); text-decoration: none;
      font-size: .9rem; font-weight: 700; cursor: pointer;
    }
    .nav a:hover, .nav a.active { background: var(--paper-deep); }
    .nav form { margin: 0; }
    .nav button:hover { background: #f2e7dc; }
    .page { width: min(1120px, calc(100% - 36px)); margin: 38px auto 70px; }
    .narrow { width: min(760px, calc(100% - 36px)); }
    .hero { text-align: center; margin: 10px auto 28px; }
    h1, h2, h3, .script {
      color: var(--chocolate); font-family: "Segoe Print", "Bradley Hand",
      "Comic Sans MS", Georgia, cursive;
      font-weight: 600; line-height: 1.25;
    }
    h1 { margin: 0 0 10px; font-size: clamp(2rem, 5vw, 3.2rem); }
    h2 { font-size: 1.7rem; }
    .hero p { margin: 0; color: var(--muted); }
    .eyebrow {
      color: var(--coffee); text-transform: uppercase; letter-spacing: .18em;
      font-size: .76rem; font-weight: 700;
    }
    .paper, .summary-card, .month-card {
      background: rgba(255, 250, 242, .94);
      border: 1px solid rgba(231, 216, 198, .9);
      border-radius: 20px; box-shadow: var(--shadow);
    }
    .paper { padding: clamp(20px, 4vw, 34px); }
    .flash-list { display: grid; gap: 8px; margin: 0 auto 18px; }
    .flash { padding: 10px 15px; border-radius: 12px; background: #f3e5d7; color: var(--coffee); }
    .flash.success { background: var(--sage); color: var(--sage-ink); }
    .flash.error { background: #f4dfdc; color: #804b43; }
    .button {
      display: inline-block; border: 0; border-radius: 999px; padding: 11px 20px;
      background: var(--coffee); color: white; text-decoration: none;
      font-weight: 700; cursor: pointer; transition: background .15s ease;
    }
    .button:hover { background: var(--chocolate); }
    .button.secondary { background: var(--paper-deep); color: var(--chocolate); }
    .button.secondary:hover { background: #e8d7c4; }
    .button.small { padding: 8px 15px; font-size: .9rem; }
    .field { display: grid; gap: 7px; margin: 15px 0; }
    .field label, .section-label { color: var(--coffee); font-weight: 700; }
    input[type="text"], input[type="password"], input[type="date"], input[type="number"], textarea {
      width: 100%; padding: 12px 14px; border: 1px solid var(--line);
      border-radius: 12px; background: rgba(255,255,255,.75); color: var(--ink);
    }
    textarea { min-height: 92px; resize: vertical; }
    input:focus, textarea:focus { outline: 2px solid #c9a58b; outline-offset: 1px; }
    .login-wrap { min-height: 100vh; display: grid; place-items: center; padding: 24px; }
    .login-card { width: min(440px, 100%); padding: 38px; text-align: center; }
    .login-card .heart { color: var(--rose); font-size: 1.5rem; }
    .login-card h1 { font-size: 2rem; }
    .login-card .field { text-align: left; }
    .progress-track { height: 11px; overflow: hidden; border-radius: 99px; background: #e9dfd3; }
    .progress-fill { height: 100%; border-radius: inherit; background: #8ca388; }
    input[type="checkbox"] { width: 18px; height: 18px; flex: 0 0 auto; margin: 3px 0 0; accent-color: #708b6b; }
    .calendar-progress { display: flex; justify-content: space-between; gap: 12px; align-items: baseline; margin: 25px 0 9px; }
    .calendar-progress strong { font-size: 1.2rem; color: var(--chocolate); }
    .calendar-backdrop {
      position: relative; isolation: isolate; padding: 1px 0 34px;
      background-color: var(--cream);
      background-size: 100% auto; background-position: center top; background-repeat: no-repeat;
    }
    .calendar-backdrop::before {
      content: ""; position: absolute; z-index: -1; inset: 0;
      background: rgba(247, 241, 232, .48); pointer-events: none;
    }
    .calendar-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 18px; }
    .month-card { padding: 17px 13px 15px; background: rgba(255,250,242,.89); }
    .month-card h2 { margin: 0 0 12px; text-align: center; font-size: 1.4rem; }
    .month-weekdays, .month-days { display: grid; grid-template-columns: repeat(7, minmax(0, 1fr)); gap: 4px; }
    .weekday { text-align: center; color: var(--muted); font-size: .68rem; font-weight: 700; padding: 4px 0; }
    .date-cell { min-width: 0; aspect-ratio: 1; }
    .date-cell.empty { pointer-events: none; }
    .date-link {
      display: flex; flex-direction: column; align-items: center; justify-content: center;
      width: 100%; height: 100%; border-radius: 11px; text-decoration: none;
      color: var(--ink); background: rgba(255,255,255,.5); font-size: .85rem;
    }
    .date-link:hover { background: var(--peach); }
    .date-link.complete { background: var(--sage); color: var(--sage-ink); font-weight: 700; }
    .checkmark { min-height: 13px; font-size: .68rem; line-height: 1; }
    .gallery-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 18px; }
    .gallery-card { overflow: hidden; background: rgba(255,250,242,.92); }
    .gallery-card a { display: block; text-decoration: none; }
    .gallery-photo { display: block; width: 100%; aspect-ratio: 4 / 5; object-fit: cover; background: var(--paper-deep); }
    .gallery-date { margin: 0; padding: 12px 15px; color: var(--chocolate); font-weight: 700; }
    .gallery-empty { padding: 30px; text-align: center; }
    .money-totals { display: grid; grid-template-columns: repeat(3, 1fr); gap: 13px; margin: 24px 0; }
    .money-total { padding: 18px; text-align: center; }
    .money-total strong { display: block; color: var(--chocolate); font-size: 1.45rem; }
    .money-total span { color: var(--muted); font-size: .9rem; }
    .money-forms { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 16px; }
    .money-form-card { padding: 22px; }
    .money-form-card h2 { margin-top: 0; font-size: 1.4rem; }
    .piggy-display { display: grid; justify-items: center; margin: 8px 0 25px; padding: 15px; }
    .piggy-stage {
      position: relative; display: grid; place-items: center; width: min(100%, 440px);
      min-height: 165px; overflow: hidden; border-radius: 20px;
      background: linear-gradient(135deg, #fff8eb, #f8e6d5);
    }
    .piggy { font-size: 7rem; line-height: 1; filter: drop-shadow(0 8px 7px rgba(83, 61, 43, .14)); }
    .piggy-coin {
      position: absolute; top: 16px; left: calc(50% + 24px); display: grid;
      place-items: center; width: 38px; height: 38px; border: 2px solid #c58f34;
      border-radius: 50%; background: #f7d879; color: #704b16; font-weight: 800;
      opacity: 0; transform: translateY(-45px);
    }
    .piggy-stage.celebrating .piggy { animation: piggy-bounce .8s ease-in-out 2; }
    .piggy-stage.celebrating .piggy-coin { animation: coin-drop .8s ease-in 1; }
    @keyframes piggy-bounce {
      0%, 100% { transform: translateY(0) rotate(0); }
      35% { transform: translateY(-14px) rotate(-5deg); }
      70% { transform: translateY(0) rotate(5deg); }
    }
    @keyframes coin-drop {
      0% { opacity: 0; transform: translateY(-45px) rotate(0); }
      20% { opacity: 1; }
      75% { opacity: 1; transform: translateY(75px) rotate(200deg); }
      100% { opacity: 0; transform: translateY(92px) rotate(260deg); }
    }
    .piggy-caption { margin: 12px 0 0; text-align: center; color: var(--coffee); font-weight: 700; }
    .money-history { display: grid; gap: 10px; margin-top: 25px; }
    .money-row { display: flex; align-items: center; justify-content: space-between; gap: 14px; padding: 14px 16px; }
    .money-description { overflow-wrap: anywhere; color: var(--chocolate); font-weight: 700; }
    .money-meta { color: var(--muted); font-size: .85rem; }
    .money-amount { white-space: nowrap; font-weight: 800; }
    .money-amount.saving { color: var(--sage-ink); }
    .money-amount.expense { color: #a75151; }
    .money-row-end { display: flex; align-items: center; gap: 12px; }
    .money-delete { padding: 6px 9px; }
    .money-empty { padding: 24px; text-align: center; }
    @media (prefers-reduced-motion: reduce) {
      .piggy-stage.celebrating .piggy, .piggy-stage.celebrating .piggy-coin { animation: none; }
    }
    .journal-header { display: flex; align-items: center; justify-content: space-between; gap: 15px; flex-wrap: wrap; }
    .journal-header h1 { font-size: clamp(1.7rem, 4vw, 2.5rem); }
    .journal-form { margin-top: 22px; }
    .completed-toggle { display: flex; align-items: center; gap: 10px; padding: 14px; border-radius: 13px; background: var(--sage); color: var(--sage-ink); font-weight: 700; }
    .daily-photo { display: block; width: min(100%, 560px); max-height: 620px; margin: 18px auto; border: 1px solid var(--line); border-radius: 16px; object-fit: contain; background: var(--paper-deep); }
    .photo-actions { display: flex; justify-content: center; margin: 0 0 20px; }
    .journal-form .field { margin: 20px 0; }
    .vision-upload { margin: 18px 0 23px; padding: 16px 18px; background: rgba(255,250,242,.88); border: 1px dashed #cdb8a2; border-radius: 15px; }
    .vision-upload form { display: flex; align-items: end; flex-wrap: wrap; gap: 10px; margin-top: 9px; }
    .vision-upload .field { flex: 1; min-width: 210px; margin: 0; }
    .muted { color: var(--muted); font-size: .9rem; }
    .footer-note { margin: 30px 0 0; text-align: center; color: var(--muted); font-size: .85rem; }
    @media (max-width: 850px) {
      .site-header { align-items: flex-start; flex-direction: column; gap: 8px; }
      .nav { width: 100%; }
      .calendar-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
      .gallery-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
      .money-forms { grid-template-columns: 1fr; }
    }
    @media (max-width: 560px) {
      .site-header { padding: 13px 14px; }
      .nav { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 6px; }
      .nav a, .nav button { display: block; min-height: 42px; padding: 9px 7px; text-align: center; font-size: .76rem; line-height: 1.25; }
      .nav form { grid-column: 1 / -1; }
      .nav form button { width: 100%; }
      .page { width: calc(100% - 24px); margin-top: 25px; }
      .narrow { width: calc(100% - 24px); }
      .hero { margin-bottom: 20px; }
      h1 { font-size: clamp(1.7rem, 8vw, 2.4rem); }
      .calendar-progress { align-items: flex-start; flex-direction: column; gap: 4px; }
      .calendar-grid { grid-template-columns: 1fr; }
      .gallery-grid { grid-template-columns: 1fr; }
      .money-totals { grid-template-columns: 1fr; gap: 8px; }
      .money-total { padding: 12px; }
      .money-form-card { padding: 18px; }
      .money-row { align-items: flex-start; }
      .money-row-end { align-items: flex-end; flex-direction: column; gap: 6px; }
      .piggy { font-size: 6rem; }
      .month-card { padding: 17px; }
      .date-link { font-size: .95rem; }
      .login-card { padding: 28px 22px; }
    }
    @media (max-width: 360px) {
      .page, .narrow { width: calc(100% - 20px); }
      .money-row { gap: 8px; padding: 11px; }
      .money-amount { font-size: .9rem; }
    }
  </style>
</head>
<body>
{% if logged_in %}
  <header class="site-header">
    <a class="brand" href="{{ url_for('calendar_page') }}">Zaarah's Little Progress Space ♡</a>
    <nav class="nav" aria-label="Main navigation">
      <a href="{{ url_for('calendar_page') }}" class="{{ 'active' if active == 'calendar' else '' }}">2027 — 365 DAYS CALENDAR</a>
      <a href="{{ url_for('gallery_page') }}" class="{{ 'active' if active == 'gallery' else '' }}">PHOTO GALLERY</a>
      <a href="{{ url_for('money_page') }}" class="{{ 'active' if active == 'money' else '' }}">SAVINGS &amp; EXPENSES</a>
      <form method="post" action="{{ url_for('logout') }}">
        <input type="hidden" name="csrf_token" value="{{ csrf_token }}">
        <button type="submit">Log out</button>
      </form>
    </nav>
  </header>
{% endif %}
{% with messages = get_flashed_messages(with_categories=true) %}
  {% if messages %}
    <div class="page flash-list" role="status">
      {% for category, message in messages %}<div class="flash {{ category }}">{{ message }}</div>{% endfor %}
    </div>
  {% endif %}
{% endwith %}
{{ content|safe }}
<script>
(() => {
  const STORAGE_KEY = "zaarahLittleProgressSpaceV1";

  function emptyState() {
    return { entries: {}, transactions: [], visionBoard: null };
  }

  function loadState() {
    try {
      const parsed = JSON.parse(localStorage.getItem(STORAGE_KEY));
      if (!parsed || typeof parsed !== "object") return emptyState();
      return {
        entries: parsed.entries && typeof parsed.entries === "object" ? parsed.entries : {},
        transactions: Array.isArray(parsed.transactions) ? parsed.transactions : [],
        visionBoard: parsed.visionBoard && typeof parsed.visionBoard === "object"
          ? parsed.visionBoard
          : null
      };
    } catch (error) {
      console.warn("Zaarah journal storage could not be read.", error);
      return emptyState();
    }
  }

  let state = loadState();

  function saveState() {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
      return true;
    } catch (error) {
      alert("This browser could not save the journal. Storage may be full or disabled.");
      console.warn("Zaarah journal storage could not be written.", error);
      return false;
    }
  }

  function escapeHtml(value) {
    const element = document.createElement("div");
    element.textContent = value == null ? "" : String(value);
    return element.innerHTML;
  }

  function formatDate(dayText) {
    const date = new Date(dayText + "T12:00:00");
    return date.toLocaleDateString(undefined, {
      year: "numeric",
      month: "long",
      day: "numeric"
    });
  }

  function formatRupees(paise) {
    const rupees = Math.abs(paise) / 100;
    const sign = paise < 0 ? "−" : "";
    return sign + "₹" + rupees.toLocaleString("en-IN", {
      minimumFractionDigits: 2,
      maximumFractionDigits: 2
    });
  }

  function readImage(file) {
    if (!file) return Promise.resolve(null);
    const allowed = ["image/png", "image/jpeg", "image/webp"];
    if (!allowed.includes(file.type)) {
      alert("Please choose a PNG, JPEG, or WebP image.");
      return Promise.reject(new Error("Invalid image type"));
    }
    if (file.size > 8 * 1024 * 1024) {
      alert("Please choose an image under 8 MB.");
      return Promise.reject(new Error("Image too large"));
    }
    return new Promise((resolve, reject) => {
      const reader = new FileReader();
      reader.onload = () => resolve({ dataUrl: reader.result, mimeType: file.type });
      reader.onerror = () => reject(reader.error);
      reader.readAsDataURL(file);
    });
  }

  function showStorageNote() {
    const note = document.createElement("p");
    note.className = "muted";
    note.textContent = "Data stays in this browser on this device. Clearing browser storage removes it.";
    const page = document.querySelector(".page");
    if (page) page.prepend(note);
  }
  showStorageNote();

  const calendarPage = document.querySelector(".calendar-backdrop");
  if (calendarPage) {
    const completed = Object.entries(state.entries)
      .filter(([, entry]) => entry && entry.completed);
    for (const [day, entry] of completed) {
      const link = document.querySelector(`.date-link[href="/calendar/${day}"]`);
      if (link) {
        link.classList.add("complete");
        const checkmark = link.querySelector(".checkmark");
        if (checkmark) checkmark.textContent = "✓";
      }
    }
    const completedCount = completed.length;
    const percent = Math.round(completedCount / 365 * 1000) / 10;
    const strong = document.querySelector(".calendar-progress strong");
    const fill = document.querySelector(".progress-fill");
    if (strong) strong.textContent = `${completedCount} / 365 days · ${percent}%`;
    if (fill) fill.style.width = percent + "%";
    if (state.visionBoard && state.visionBoard.dataUrl) {
      calendarPage.style.backgroundImage = `url("${state.visionBoard.dataUrl}")`;
      const text = document.querySelector(".vision-upload .muted");
      if (text) text.textContent = "Your vision board is saved in this browser.";
      const button = document.querySelector(".vision-upload button");
      if (button) button.textContent = "Replace image";
    }

    const visionForm = document.querySelector(".vision-upload form");
    if (visionForm) {
      visionForm.addEventListener("submit", async (event) => {
        event.preventDefault();
        const file = visionForm.querySelector('input[type="file"]').files[0];
        try {
          const image = await readImage(file);
          if (!image) return;
          state.visionBoard = {
            dataUrl: image.dataUrl,
            mimeType: image.mimeType,
            updatedAt: new Date().toISOString()
          };
          if (saveState()) location.reload();
        } catch (error) {
          console.warn(error);
        }
      });
    }
  }

  const journalForm = document.querySelector(".journal-form");
  if (journalForm) {
    const dayMatch = location.pathname.match(/^\/calendar\/(2027-\d{2}-\d{2})$/);
    const dayText = dayMatch ? dayMatch[1] : null;
    if (dayText) {
      const entry = state.entries[dayText];
      const happened = journalForm.querySelector("#happened");
      const grateful = journalForm.querySelector("#grateful");
      const learned = journalForm.querySelector("#learned");
      const completed = journalForm.querySelector('input[name="completed"]');
      const photo = document.querySelector("#entry-photo");
      const photoActions = document.querySelector("#entry-photo-actions");
      const deletePhoto = document.querySelector("#delete-entry-photo");
      const deleteEntry = document.querySelector("#delete-entry");
      const meta = document.querySelector("#entry-meta");

      if (entry) {
        if (happened) happened.value = entry.happened || "";
        if (grateful) grateful.value = entry.grateful || "";
        if (learned) learned.value = entry.learned || "";
        if (completed) completed.checked = Boolean(entry.completed);
        if (meta) {
          meta.textContent = entry.updatedAt
            ? `Saved ${new Date(entry.updatedAt).toLocaleString()}`
            : "Saved in this browser";
        }
        if (deleteEntry) deleteEntry.hidden = false;
        if (entry.photo && photo) {
          photo.src = entry.photo;
          photo.hidden = false;
          if (photoActions) photoActions.hidden = false;
        }
      } else if (meta) {
        meta.textContent = "Not saved yet";
      }

      if (deleteEntry) {
        deleteEntry.addEventListener("click", () => {
          if (!confirm("Delete this journal entry? This cannot be undone.")) return;
          delete state.entries[dayText];
          if (saveState()) location.href = "/calendar";
        });
      }

      if (deletePhoto) {
        deletePhoto.addEventListener("click", () => {
          if (!confirm("Delete this photo? Your journal notes will stay saved.")) return;
          if (entry) {
            entry.photo = null;
            entry.photoMimeType = null;
            entry.updatedAt = new Date().toISOString();
            if (saveState()) location.reload();
          }
        });
      }

      journalForm.addEventListener("submit", async (event) => {
        event.preventDefault();
        const fileInput = journalForm.querySelector('input[name="daily_photo"]');
        let photoData = null;
        try {
          photoData = await readImage(fileInput.files[0]);
        } catch (error) {
          return;
        }
        const previous = state.entries[dayText] || {};
        const now = new Date().toISOString();
        state.entries[dayText] = {
          completed: Boolean(completed && completed.checked),
          happened: happened ? happened.value : "",
          grateful: grateful ? grateful.value : "",
          learned: learned ? learned.value : "",
          photo: photoData ? photoData.dataUrl : (previous.photo || null),
          photoMimeType: photoData ? photoData.mimeType : (previous.photoMimeType || null),
          createdAt: previous.createdAt || now,
          updatedAt: now
        };
        if (saveState()) location.reload();
      });
    }
  }

  const gallery = document.querySelector("#journal-gallery");
  if (gallery) {
    function renderGallery(query) {
      const normalized = query.trim().toLowerCase();
      const entries = Object.entries(state.entries)
        .filter(([, entry]) => entry && entry.photo)
        .sort(([dayA], [dayB]) => dayB.localeCompare(dayA));
      gallery.innerHTML = "";
      if (!entries.length) {
        gallery.innerHTML = `<section class="paper gallery-empty">
          <p class="script">Your gallery is waiting for its first memory ♡</p>
          <p class="muted">Add a photo from any day in the calendar and it will appear here with its date.</p>
          <a class="button" href="/calendar">Open 2027 Calendar</a>
        </section>`;
        return;
      }
      for (const [day, entry] of entries) {
        const haystack = [day, entry.happened, entry.grateful, entry.learned].join(" ").toLowerCase();
        if (normalized && !haystack.includes(normalized)) continue;
        gallery.insertAdjacentHTML("beforeend", `
          <article class="paper gallery-card">
            <a href="/calendar/${day}">
              <img class="gallery-photo" src="${entry.photo}" alt="Daily photo from ${formatDate(day)}">
              <p class="gallery-date">${formatDate(day)}</p>
            </a>
          </article>`);
      }
    }

    function renderSearch(query) {
      const results = document.querySelector("#journal-results");
      if (!results) return;
      const normalized = query.trim().toLowerCase();
      results.innerHTML = "";
      if (!normalized) return;
      const matches = Object.entries(state.entries)
        .filter(([, entry]) => entry)
        .filter(([day, entry]) => [day, entry.happened, entry.grateful, entry.learned]
          .join(" ").toLowerCase().includes(normalized))
        .sort(([dayA], [dayB]) => dayB.localeCompare(dayA));
      if (!matches.length) {
        results.innerHTML = `<section class="paper gallery-empty"><p>No matching journal entries found.</p></section>`;
        return;
      }
      for (const [day, entry] of matches) {
        results.insertAdjacentHTML("beforeend", `
          <article class="paper gallery-card">
            <a href="/calendar/${day}">
              <p class="gallery-date">${formatDate(day)}</p>
              <p class="muted" style="padding:0 15px 15px">${escapeHtml(entry.happened || entry.grateful || entry.learned || "Journal entry")}</p>
            </a>
          </article>`);
      }
    }

    const search = document.querySelector("#journal-search");
    renderGallery("");
    if (search) {
      search.addEventListener("input", () => {
        renderGallery(search.value);
        renderSearch(search.value);
      });
    }
  }

  const moneyHistory = document.querySelector("#money-history");
  if (moneyHistory) {
    function renderMoney() {
      let savings = 0;
      let expenses = 0;
      for (const transaction of state.transactions) {
        const amount = Number(transaction.amountPaise) || 0;
        if (transaction.kind === "saving") savings += amount;
        if (transaction.kind === "expense") expenses += amount;
      }
      const savingsText = document.querySelector("#savings-total");
      const expensesText = document.querySelector("#expenses-total");
      const balanceText = document.querySelector("#money-balance");
      if (savingsText) savingsText.textContent = formatRupees(savings);
      if (expensesText) expensesText.textContent = formatRupees(expenses);
      if (balanceText) balanceText.textContent = formatRupees(savings - expenses);

      const ordered = [...state.transactions].sort((a, b) =>
        (b.date + b.createdAt).localeCompare(a.date + a.createdAt));
      if (!ordered.length) {
        moneyHistory.innerHTML = `<div class="paper money-empty muted">No savings or expenses recorded yet. Add your first entry above ♡</div>`;
        return;
      }
      moneyHistory.innerHTML = "";
      for (const transaction of ordered) {
        const sign = transaction.kind === "saving" ? "+" : "−";
        const amount = formatRupees(transaction.amountPaise);
        moneyHistory.insertAdjacentHTML("beforeend", `
          <article class="paper money-row" data-transaction-id="${escapeHtml(transaction.id)}">
            <div>
              <div class="money-description">${escapeHtml(transaction.description)}</div>
              <div class="money-meta">${escapeHtml(transaction.date)} · ${transaction.kind === "saving" ? "Savings" : "Expense"}</div>
            </div>
            <div class="money-row-end">
              <span class="money-amount ${transaction.kind === "saving" ? "saving" : "expense"}">${sign}${amount.replace("−", "")}</span>
              <button class="button secondary small money-delete" type="button" data-delete-transaction="${escapeHtml(transaction.id)}">Delete</button>
            </div>
          </article>`);
      }
    }

    for (const kind of ["saving", "expense"]) {
      const form = document.querySelector(kind === "saving"
        ? 'form[action="/money/saving"]'
        : 'form[action="/money/expense"]');
      if (!form) continue;
      form.addEventListener("submit", (event) => {
        event.preventDefault();
        const amountInput = form.querySelector('input[name="amount"]');
        const descriptionInput = form.querySelector('input[name="description"]');
        const dateInput = form.querySelector('input[name="entry_date"]');
        const rupees = Number(amountInput.value);
        if (!Number.isFinite(rupees) || rupees <= 0) {
          alert("Enter an amount greater than zero.");
          return;
        }
        const cents = Math.round(rupees * 100);
        if (Math.abs(cents / 100 - rupees) > 0.0001) {
          alert("Use no more than two decimal places.");
          return;
        }
        const description = descriptionInput.value.trim();
        if (kind === "expense" && !description) {
          alert("Write what the expense was for.");
          return;
        }
        if (description.length > 160) {
          alert("Keep the description to 160 characters or fewer.");
          return;
        }
        if (!dateInput.value) {
          alert("Choose a valid date.");
          return;
        }
        state.transactions.push({
          id: crypto.randomUUID ? crypto.randomUUID() : String(Date.now()),
          kind,
          amountPaise: cents,
          description: description || "Savings",
          date: dateInput.value,
          createdAt: new Date().toISOString()
        });
        if (saveState()) {
          if (kind === "saving") {
            const piggyStage = document.querySelector(".piggy-stage");
            const caption = document.querySelector(".piggy-caption");
            if (piggyStage) {
              piggyStage.classList.remove("celebrating");
              void piggyStage.offsetWidth;
              piggyStage.classList.add("celebrating");
            }
            if (caption) caption.textContent = `${formatRupees(cents)} added to your piggy bank! ♡`;
          }
          renderMoney();
          form.reset();
          if (dateInput) dateInput.value = new Date().toISOString().slice(0, 10);
        }
      });
    }

    moneyHistory.addEventListener("click", (event) => {
      const button = event.target.closest("[data-delete-transaction]");
      if (!button) return;
      if (!confirm("Delete this money record?")) return;
      state.transactions = state.transactions.filter(
        (transaction) => transaction.id !== button.dataset.deleteTransaction);
      if (saveState()) renderMoney();
    });
    renderMoney();
  }

  window.addEventListener("storage", (event) => {
    if (event.key === STORAGE_KEY) location.reload();
  });
})();
</script>
</body>
</html>
"""

LOGIN_CONTENT = """
<main class="login-wrap">
  <section class="paper login-card">
    <div class="heart">♡</div>
    <p class="eyebrow">a little space just for you</p>
    <h1>Zaarah's Little<br>Progress Space</h1>
    <p class="muted">Come in gently. Your next chapter is waiting.</p>
    <form method="post" action="{{ url_for('login') }}">
      <input type="hidden" name="csrf_token" value="{{ csrf_token }}">
      <div class="field"><label for="username">Username</label><input id="username" name="username" type="text" autocomplete="username" required></div>
      <div class="field"><label for="password">Password</label><input id="password" name="password" type="password" autocomplete="current-password" required></div>
      <button class="button" type="submit">Enter my space ♡</button>
    </form>
  </section>
</main>
"""

CALENDAR_CONTENT = """
<div class="calendar-backdrop">
  <main class="page">
    <section class="hero">
      <p class="eyebrow">your year, one day at a time</p>
      <h1>365 Days of Becoming Her ♡</h1>
      <p>A year to grow, learn, heal, achieve and become stronger.</p>
    </section>
    <div class="calendar-progress"><span class="muted">A little progress adds up</span><strong>{{ completed_count }} / 365 days · {{ percent }}%</strong></div>
    <div class="progress-track" aria-label="Calendar progress {{ percent }} percent"><div class="progress-fill" style="width: {{ percent }}%"></div></div>
    <section class="vision-upload" aria-label="Vision board image">
      <strong class="script">A little inspiration for your year ♡</strong>
      {% if has_vision %}
        <p class="muted">Your vision board is saved privately in this journal and shown behind this calendar.</p>
      {% else %}
        <p class="muted">Add your original vision-board image here to place it softly behind the calendar. No image was included with the project files.</p>
      {% endif %}
      <form method="post" action="{{ url_for('upload_vision_board') }}" enctype="multipart/form-data">
        <input type="hidden" name="csrf_token" value="{{ csrf_token }}">
        <div class="field"><label for="vision-image">Choose a PNG, JPEG, or WebP image (up to 8 MB)</label><input id="vision-image" type="file" name="vision_image" accept="image/png,image/jpeg,image/webp" required></div>
        <button class="button secondary small" type="submit">{{ 'Replace image' if has_vision else 'Save vision board' }}</button>
      </form>
    </section>
    <section class="calendar-grid" aria-label="2027 calendar">
      {% for month in months %}
      <article class="month-card">
        <h2>{{ month.name }}</h2>
        <div class="month-weekdays">{% for weekday in weekdays %}<span class="weekday">{{ weekday }}</span>{% endfor %}</div>
        <div class="month-days">
          {% for week in month.weeks %}
            {% for number in week %}
              {% if number %}
                {% set day_key = month.year|string + '-' + '%02d'|format(month.number) + '-' + '%02d'|format(number) %}
                <div class="date-cell"><a class="date-link {{ 'complete' if day_key in completed_dates else '' }}" href="{{ url_for('calendar_day', day_text=day_key) }}" aria-label="{{ month.name }} {{ number }}{% if day_key in completed_dates %}, completed{% endif %}"><span>{{ number }}</span><span class="checkmark">{% if day_key in completed_dates %}✓{% endif %}</span></a></div>
              {% else %}<div class="date-cell empty"></div>{% endif %}
            {% endfor %}
          {% endfor %}
        </div>
      </article>
      {% endfor %}
    </section>
    <p class="footer-note">Click any date to write a little note to your future self ♡</p>
  </main>
</div>
"""

GALLERY_CONTENT = """
<main class="page">
  <section class="hero">
    <p class="eyebrow">little moments, kept close</p>
    <h1>My 2027 Photo Gallery ♡</h1>
    <p>Every daily photo, saved with its date.</p>
  </section>
  <div class="field">
    <label for="journal-search">Search journal entries</label>
    <input id="journal-search" type="text" placeholder="Search dates or journal words">
  </div>
  <p class="muted">Journal data is stored only in this browser and on this device.</p>
  <section class="gallery-grid" id="journal-gallery" aria-label="Daily photo gallery"></section>
  <section class="gallery-grid" id="journal-results" aria-label="Search results"></section>
</main>
"""

MONEY_CONTENT = """
<main class="page">
  <section class="hero">
    <p class="eyebrow">little steps toward big dreams</p>
    <h1>My Savings &amp; Expenses ♡</h1>
    <p>Keep track of every rupee you save and spend.</p>
  </section>
  <section class="money-totals" aria-label="Money summary">
    <div class="paper money-total"><strong id="savings-total">{{ savings_total }}</strong><span>Total saved</span></div>
    <div class="paper money-total"><strong id="expenses-total">{{ expenses_total }}</strong><span>Total expenses</span></div>
    <div class="paper money-total"><strong id="money-balance">{{ balance }}</strong><span>Balance in my piggy bank</span></div>
  </section>
  <section class="paper piggy-display" aria-live="polite">
    <div class="piggy-stage {{ 'celebrating' if added_message else '' }}">
      <span class="piggy" role="img" aria-label="Piggy bank">🐷</span>
      {% if added_message %}<span class="piggy-coin" aria-hidden="true">₹</span>{% endif %}
    </div>
    <p class="piggy-caption">
      {% if added_message %}{{ added_message }} added to your piggy bank! ♡
      {% else %}Every little saving helps your dreams grow ♡{% endif %}
    </p>
  </section>
  <section class="money-forms" aria-label="Record savings or expenses">
    <form class="paper money-form-card" method="post" action="{{ url_for('add_saving') }}">
      <h2>Add to savings</h2>
      <input type="hidden" name="csrf_token" value="{{ csrf_token }}">
      <div class="field"><label for="saving-amount">Amount (₹)</label><input id="saving-amount" name="amount" type="number" min="0.01" step="0.01" placeholder="0.00" required></div>
      <div class="field"><label for="saving-description">Note (optional)</label><input id="saving-description" name="description" type="text" maxlength="160" placeholder="e.g. Pocket money"></div>
      <div class="field"><label for="saving-date">Date</label><input id="saving-date" name="entry_date" type="date" value="{{ today }}" required></div>
      <button class="button" type="submit">Add money to my piggy ♡</button>
    </form>
    <form class="paper money-form-card" method="post" action="{{ url_for('add_expense') }}">
      <h2>Record an expense</h2>
      <input type="hidden" name="csrf_token" value="{{ csrf_token }}">
      <div class="field"><label for="expense-amount">Amount (₹)</label><input id="expense-amount" name="amount" type="number" min="0.01" step="0.01" placeholder="0.00" required></div>
      <div class="field"><label for="expense-description">What did you spend on?</label><input id="expense-description" name="description" type="text" maxlength="160" required placeholder="e.g. Lunch"></div>
      <div class="field"><label for="expense-date">Date</label><input id="expense-date" name="entry_date" type="date" value="{{ today }}" required></div>
      <button class="button secondary" type="submit">Save expense</button>
    </form>
  </section>
  <section class="money-history" aria-label="Money history">
    <h2>Money history</h2>
    <div id="money-history"></div>
  </section>
</main>
"""

JOURNAL_CONTENT = """
<main class="page narrow">
  <section class="paper">
    <div class="journal-header">
      <div><p class="eyebrow">your 2027 journal</p><h1>{{ full_date }}</h1></div>
      <a class="button secondary small" href="{{ url_for('calendar_page') }}">← Back to Calendar</a>
    </div>
    <p class="muted" id="entry-meta"></p>
    <img class="daily-photo" id="entry-photo" alt="Your photo for {{ full_date }}" hidden>
    <div class="photo-actions" id="entry-photo-actions" hidden>
      <button class="button secondary small" id="delete-entry-photo" type="button">Delete photo</button>
    </div>
    <form class="journal-form" method="post" action="{{ url_for('save_calendar_day', day_text=day_text) }}" enctype="multipart/form-data">
      <input type="hidden" name="csrf_token" value="{{ csrf_token }}">
      <label class="completed-toggle"><input type="checkbox" name="completed" {% if entry and entry.completed %}checked{% endif %}><span>I completed this day.</span></label>
      <div class="field"><label for="daily-photo">A photo of me today ♡</label><input id="daily-photo" type="file" name="daily_photo" accept="image/png,image/jpeg,image/webp"><span class="muted">Optional · PNG, JPEG, or WebP up to 8 MB. Uploading another photo replaces this day's photo.</span></div>
      <div class="field"><label for="happened">What happened today?</label><textarea id="happened" name="happened">{{ entry.happened if entry else '' }}</textarea></div>
      <div class="field"><label for="grateful">What am I grateful for?</label><textarea id="grateful" name="grateful">{{ entry.grateful if entry else '' }}</textarea></div>
      <div class="field"><label for="learned">What did I learn?</label><textarea id="learned" name="learned">{{ entry.learned if entry else '' }}</textarea></div>
      <button class="button" type="submit">Save this day ♡</button>
      <button class="button secondary" id="delete-entry" type="button" hidden>Delete this entry</button>
    </form>
  </section>
  <p class="footer-note">You are allowed to grow at your own pace.</p>
</main>
"""


def render_page(title, content, **context):
    inner = render_template_string(content, **context)
    page_context = dict(context)
    page_context.update(
        title=title,
        content=inner,
        logged_in=bool(session.get("logged_in")),
        active=context.get("active", ""),
        has_vision=context.get("has_vision", False),
    )
    return render_template_string(BASE, **page_context)


@app.route("/", methods=["GET"])
def home():
    if session.get("logged_in"):
        return redirect(url_for("calendar_page"))
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if session.get("logged_in"):
        return redirect(url_for("calendar_page"))
    if request.method == "POST":
        check_csrf()
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        if secrets.compare_digest(username, login_username) and secrets.compare_digest(password, login_password):
            session.clear()
            session["logged_in"] = True
            session["csrf_token"] = secrets.token_urlsafe(32)
            return redirect(url_for("calendar_page"))
        flash("That username or password doesn't look right. Please try again.", "error")
    return render_page("Login", LOGIN_CONTENT)


@app.route("/logout", methods=["POST"])
@login_required
def logout():
    check_csrf()
    session.clear()
    return redirect(url_for("login"))


@app.route("/challenge")
@app.route("/challenge/<path:_subpath>")
@login_required
def legacy_challenge(_subpath=None):
    return redirect(url_for("calendar_page"))


@app.route("/calendar")
@login_required
def calendar_page():
    months = []
    for month_number in range(1, 13):
        months.append(
            {
                "number": month_number,
                "year": 2027,
                "name": calendar.month_name[month_number],
                "weeks": calendar.Calendar(firstweekday=calendar.SUNDAY).monthdayscalendar(
                    2027, month_number
                ),
            }
        )
    return render_page(
        "2027 Calendar",
        CALENDAR_CONTENT,
        active="calendar",
        months=months,
        weekdays=["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"],
        completed_dates=set(),
        completed_count=0,
        percent=0,
        has_vision=False,
    )


@app.route("/gallery")
@login_required
def gallery_page():
    return render_page(
        "Photo Gallery",
        GALLERY_CONTENT,
        active="gallery",
        photos=[],
    )


@app.route("/money")
@login_required
def money_page():
    return render_page(
        "Savings & Expenses",
        MONEY_CONTENT,
        active="money",
        today=date.today().isoformat(),
        savings_total="₹0.00",
        expenses_total="₹0.00",
        balance="₹0.00",
        transactions=[],
        added_message="",
    )


@app.route("/money/saving", methods=["POST"])
@login_required
def add_saving():
    return redirect(url_for("money_page"))


@app.route("/money/expense", methods=["POST"])
@login_required
def add_expense():
    return redirect(url_for("money_page"))


@app.route("/money/transaction/<transaction_id>/delete", methods=["POST"])
@login_required
def delete_money_transaction(transaction_id):
    return redirect(url_for("money_page"))


def parse_calendar_date(day_text):
    try:
        parsed = date.fromisoformat(day_text)
    except (TypeError, ValueError):
        abort(404)
    if parsed.year != 2027 or parsed.isoformat() != day_text:
        abort(404)
    return parsed


@app.route("/calendar/<day_text>")
@login_required
def calendar_day(day_text):
    selected_date = parse_calendar_date(day_text)
    full_date = (
        f"{selected_date.strftime('%A, %B')} {selected_date.day}, {selected_date.year}"
    )
    return render_page(
        "Daily Journal",
        JOURNAL_CONTENT,
        active="calendar",
        day_text=day_text,
        full_date=full_date,
        entry=None,
    )


@app.route("/calendar/<day_text>/save", methods=["POST"])
@login_required
def save_calendar_day(day_text):
    parse_calendar_date(day_text)
    return redirect(url_for("calendar_day", day_text=day_text))


@app.route("/calendar/<day_text>/photo/delete", methods=["POST"])
@login_required
def delete_calendar_day_photo(day_text):
    parse_calendar_date(day_text)
    return redirect(url_for("calendar_day", day_text=day_text))


@app.route("/vision-board/upload", methods=["POST"])
@login_required
def upload_vision_board():
    return redirect(url_for("calendar_page"))


@app.route("/calendar/<day_text>/photo")
@login_required
def calendar_day_photo(day_text):
    parse_calendar_date(day_text)
    abort(404)


@app.route("/vision-board")
@login_required
def vision_board_image():
    abort(404)


if __name__ == "__main__":
    app.run(debug=False)
