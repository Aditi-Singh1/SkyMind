import streamlit as st
from dotenv import load_dotenv
import os
from google import genai
import requests
from datetime import datetime
from collections import defaultdict

load_dotenv()

client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))
WEATHER_API = os.getenv("WEATHER_API_KEY")

st.set_page_config(page_title="SkyMind", page_icon="🌦", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&family=Space+Mono:ital@0;1&display=swap');

*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
html, body, .stApp { font-family: 'Outfit', sans-serif; }

.stApp { background: #04080f; min-height: 100vh; }

.stApp::before {
    content: ''; position: fixed; top: -30%; left: -20%;
    width: 70vw; height: 70vh;
    background: radial-gradient(ellipse, rgba(0,100,255,0.18) 0%, transparent 70%);
    border-radius: 50%; animation: auroraA 14s ease-in-out infinite alternate;
    pointer-events: none; z-index: 0;
}
.stApp::after {
    content: ''; position: fixed; bottom: -20%; right: -15%;
    width: 60vw; height: 60vh;
    background: radial-gradient(ellipse, rgba(80,0,200,0.14) 0%, transparent 70%);
    border-radius: 50%; animation: auroraB 18s ease-in-out infinite alternate;
    pointer-events: none; z-index: 0;
}
@keyframes auroraA {
    0%   { transform: translate(0,0) scale(1); }
    50%  { transform: translate(8vw,6vh) scale(1.15); }
    100% { transform: translate(-4vw,10vh) scale(0.9); }
}
@keyframes auroraB {
    0%   { transform: translate(0,0) scale(1); }
    50%  { transform: translate(-6vw,-8vh) scale(1.2); }
    100% { transform: translate(5vw,4vh) scale(0.85); }
}

.particles { position: fixed; inset: 0; pointer-events: none; z-index: 1; overflow: hidden; }
.particle {
    position: absolute; border-radius: 50%; opacity: 0;
    animation: floatUp var(--dur) ease-in infinite;
    animation-delay: var(--delay); background: var(--color);
    width: var(--size); height: var(--size); left: var(--x);
}
@keyframes floatUp {
    0%   { opacity: 0; transform: translateY(100vh) scale(0.4); }
    15%  { opacity: 0.7; } 85% { opacity: 0.4; }
    100% { opacity: 0; transform: translateY(-10vh) scale(1.2); }
}

#MainMenu, footer, header { visibility: hidden; }
.block-container { padding-top: 1.5rem !important; padding-bottom: 1rem !important; position: relative; z-index: 2; }

.skymind-title {
    font-size: 2.2rem; font-weight: 800; letter-spacing: -0.02em;
    background: linear-gradient(90deg, #fff 0%, #7dc4ff 40%, #a78fff 70%, #fff 100%);
    background-size: 200% auto;
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    animation: shimmerTitle 4s linear infinite; display: inline-block;
}
@keyframes shimmerTitle { 0% { background-position: 0% center; } 100% { background-position: 200% center; } }
.skymind-sub {
    font-size: 0.78rem; color: rgba(255,255,255,0.35);
    letter-spacing: 0.14em; text-transform: uppercase; margin-top: 2px; margin-bottom: 1.2rem;
}

.stTextInput > div > div > input {
    background: rgba(255,255,255,0.04) !important;
    border: 1px solid rgba(255,255,255,0.10) !important;
    border-radius: 14px !important; color: white !important;
    font-family: 'Outfit', sans-serif !important; font-size: 0.95rem !important;
    padding: 12px 16px !important; transition: border-color 0.3s, box-shadow 0.3s !important;
}
.stTextInput > div > div > input:focus {
    border-color: rgba(100,180,255,0.5) !important;
    box-shadow: 0 0 0 3px rgba(60,130,255,0.12), 0 0 20px rgba(60,130,255,0.08) !important;
    outline: none !important;
}
.stTextInput > div > div > input::placeholder { color: rgba(255,255,255,0.25) !important; }
.stTextInput > label { color: rgba(255,255,255,0.0) !important; height: 0 !important; }

.stButton > button {
    background: linear-gradient(135deg, #1a6fff 0%, #7040ff 100%) !important;
    color: white !important; border: none !important; border-radius: 14px !important;
    font-family: 'Outfit', sans-serif !important; font-weight: 700 !important;
    font-size: 0.95rem !important; padding: 12px 0 !important; width: 100% !important;
    cursor: pointer !important; position: relative !important; overflow: hidden !important;
    transition: transform 0.15s, box-shadow 0.3s !important;
    box-shadow: 0 4px 24px rgba(50,100,255,0.35) !important;
    animation: buttonPulse 3s ease-in-out infinite !important;
}
.stButton > button::after {
    content: ''; position: absolute; inset: 0;
    background: linear-gradient(120deg, transparent 30%, rgba(255,255,255,0.15) 50%, transparent 70%);
    transform: translateX(-100%); animation: btnShimmer 3s ease infinite;
}
@keyframes buttonPulse {
    0%,100% { box-shadow: 0 4px 24px rgba(50,100,255,0.35); }
    50%      { box-shadow: 0 4px 40px rgba(80,60,255,0.55); }
}
@keyframes btnShimmer {
    0%  { transform: translateX(-100%); } 60% { transform: translateX(100%); }
    100%{ transform: translateX(100%); }
}
.stButton > button:hover { transform: translateY(-2px) !important; box-shadow: 0 8px 40px rgba(50,100,255,0.5) !important; }
.stButton > button:active { transform: translateY(0px) !important; }

/* Weather card */
.weather-card {
    background: linear-gradient(145deg, rgba(255,255,255,0.07) 0%, rgba(255,255,255,0.03) 50%, rgba(60,120,255,0.06) 100%);
    border: 1px solid rgba(255,255,255,0.09); border-radius: 28px; padding: 28px 22px 20px;
    color: white; text-align: center; position: relative; overflow: hidden;
    animation: cardReveal 0.8s cubic-bezier(0.16,1,0.3,1) forwards;
    box-shadow: 0 2px 0 rgba(255,255,255,0.06) inset, 0 20px 60px rgba(0,0,0,0.5), 0 0 80px rgba(40,90,255,0.08);
}
.weather-card::before {
    content: ''; position: absolute; top: 0; left: -100%; width: 60%; height: 100%;
    background: linear-gradient(90deg, transparent, rgba(255,255,255,0.04), transparent);
    animation: cardSweep 5s ease-in-out infinite; pointer-events: none;
}
@keyframes cardSweep { 0% { left: -60%; } 60% { left: 140%; } 100% { left: 140%; } }
@keyframes cardReveal { from { opacity: 0; transform: translateY(24px) scale(0.97); } to { opacity: 1; transform: translateY(0) scale(1); } }

.weather-icon-wrap {
    display: inline-block; animation: iconFloat 4s ease-in-out infinite;
    filter: drop-shadow(0 8px 24px rgba(120,180,255,0.35));
}
@keyframes iconFloat {
    0%,100% { transform: translateY(0px) rotate(-2deg); }
    50%      { transform: translateY(-10px) rotate(2deg); }
}
.temp-display {
    font-size: 4.5rem; font-weight: 800; line-height: 1; margin: 0 0 4px;
    background: linear-gradient(160deg, #ffffff 40%, #7ec8ff 80%);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    animation: tempGlow 3s ease-in-out infinite alternate;
}
@keyframes tempGlow {
    from { filter: drop-shadow(0 0 0px rgba(120,200,255,0)); }
    to   { filter: drop-shadow(0 0 18px rgba(100,180,255,0.45)); }
}
.city-name { font-size: 1.2rem; font-weight: 700; color: rgba(255,255,255,0.9); letter-spacing: 0.06em; text-transform: uppercase; }
.weather-desc { font-size: 0.85rem; color: rgba(255,255,255,0.45); font-style: italic; text-transform: capitalize; margin: 4px 0 16px; }

.stat-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; margin-top: 12px; text-align: left; }
.stat-box {
    background: rgba(255,255,255,0.04); border: 1px solid rgba(255,255,255,0.07);
    border-radius: 14px; padding: 12px; transition: background 0.3s, transform 0.3s;
    animation: statBoxIn 0.6s cubic-bezier(0.16,1,0.3,1) both;
}
.stat-box:nth-child(1){animation-delay:0.1s} .stat-box:nth-child(2){animation-delay:0.2s}
.stat-box:nth-child(3){animation-delay:0.3s} .stat-box:nth-child(4){animation-delay:0.4s}
.stat-box:hover { background: rgba(60,120,255,0.10); transform: translateY(-2px); }
@keyframes statBoxIn { from { opacity: 0; transform: scale(0.9) translateY(8px); } to { opacity: 1; transform: scale(1) translateY(0); } }
.stat-emoji { font-size: 1rem; margin-bottom: 3px; display: block; }
.stat-label { font-size: 0.65rem; color: rgba(255,255,255,0.35); text-transform: uppercase; letter-spacing: 0.10em; margin-bottom: 2px; }
.stat-value { font-family: 'Space Mono', monospace; font-size: 1rem; font-weight: 400; color: white; }

.suggestion-banner {
    margin-top: 14px;
    background: linear-gradient(135deg, rgba(0,140,255,0.12) 0%, rgba(80,40,255,0.10) 100%);
    border: 1px solid rgba(80,160,255,0.18); border-radius: 16px; padding: 12px 14px;
    text-align: left; animation: bannerSlide 0.7s cubic-bezier(0.16,1,0.3,1) 0.5s both;
    position: relative; overflow: hidden;
}
.suggestion-banner::before {
    content: ''; position: absolute; top: 0; left: 0; right: 0; height: 1px;
    background: linear-gradient(90deg, transparent, rgba(100,180,255,0.4), transparent);
    animation: topLineScan 3s ease-in-out infinite;
}
@keyframes topLineScan { 0%,100% { opacity: 0.4; } 50% { opacity: 1; } }
@keyframes bannerSlide { from { opacity: 0; transform: translateY(12px); } to { opacity: 1; transform: translateY(0); } }
.suggestion-item { font-size: 0.82rem; color: rgba(200,225,255,0.88); line-height: 1.6; display: flex; align-items: flex-start; gap: 8px; margin-bottom: 3px; }
.suggestion-item:last-child { margin-bottom: 0; }

/* Section title */
.section-title {
    font-size: 0.72rem; font-weight: 700; color: rgba(255,255,255,0.38);
    text-transform: uppercase; letter-spacing: 0.14em;
    margin: 16px 0 8px; display: flex; align-items: center; gap: 8px;
}
.section-title::after { content: ''; flex: 1; height: 1px; background: linear-gradient(90deg, rgba(255,255,255,0.10), transparent); }

/* Hourly */
.hourly-scroll {
    display: flex; gap: 7px; overflow-x: auto; padding-bottom: 6px;
    scrollbar-width: thin; scrollbar-color: rgba(100,140,255,0.3) transparent;
}
.hourly-scroll::-webkit-scrollbar { height: 3px; }
.hourly-scroll::-webkit-scrollbar-thumb { background: rgba(100,140,255,0.3); border-radius: 4px; }
.hour-pill {
    flex: 0 0 auto; background: rgba(255,255,255,0.04); border: 1px solid rgba(255,255,255,0.08);
    border-radius: 14px; padding: 9px 10px; text-align: center; min-width: 62px;
    transition: background 0.2s, transform 0.2s; animation: statBoxIn 0.5s cubic-bezier(0.16,1,0.3,1) both;
}
.hour-pill:hover { background: rgba(60,120,255,0.12); transform: translateY(-3px); }
.hour-label { font-size: 0.64rem; color: rgba(255,255,255,0.38); margin-bottom: 3px; letter-spacing: 0.06em; }
.hour-icon { width: 30px; height: 30px; object-fit: contain; display: block; margin: 0 auto 2px; }
.hour-temp { font-family: 'Space Mono', monospace; font-size: 0.84rem; color: white; }
.hour-desc { font-size: 0.57rem; color: rgba(255,255,255,0.32); text-transform: capitalize; margin-top: 2px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; max-width: 60px; }

/* 5-day */
.day-row {
    display: grid; grid-template-columns: 90px 32px 1fr auto auto;
    align-items: center; gap: 8px;
    background: rgba(255,255,255,0.03); border: 1px solid rgba(255,255,255,0.06);
    border-radius: 14px; padding: 9px 12px; margin-bottom: 6px;
    transition: background 0.2s, transform 0.2s; animation: statBoxIn 0.5s cubic-bezier(0.16,1,0.3,1) both;
}
.day-row:hover { background: rgba(60,120,255,0.09); transform: translateX(3px); }
.day-name { font-size: 0.80rem; font-weight: 600; color: rgba(255,255,255,0.82); }
.day-bar-wrap { display: flex; flex-direction: column; gap: 2px; }
.day-desc-small { font-size: 0.65rem; color: rgba(255,255,255,0.35); text-transform: capitalize; }
.day-bar-track { background: rgba(255,255,255,0.07); border-radius: 4px; height: 4px; overflow: hidden; margin-top: 2px; }
.day-bar-fill { height: 100%; border-radius: 4px; background: linear-gradient(90deg, #3a8fff, #a060ff); }
.day-temp-min { font-family: 'Space Mono', monospace; font-size: 0.75rem; color: rgba(255,255,255,0.35); }
.day-temp-max { font-family: 'Space Mono', monospace; font-size: 0.82rem; color: white; font-weight: 700; }

/* Divider */
.v-divider-wrap { display: flex; justify-content: center; height: 100%; min-height: 90vh; }
.v-divider {
    width: 1px; height: 100%;
    background: linear-gradient(180deg, transparent 0%, rgba(255,255,255,0.12) 20%, rgba(100,160,255,0.20) 50%, rgba(255,255,255,0.12) 80%, transparent 100%);
    animation: dividerPulse 4s ease-in-out infinite;
}
@keyframes dividerPulse { 0%,100% { opacity: 0.6; } 50% { opacity: 1; } }

/* Right panel */
.panel-header { margin-bottom: 10px; }
.ai-title { font-size: 1.5rem; font-weight: 800; color: white; margin-bottom: 2px; }
.ai-subtitle { font-size: 0.72rem; color: rgba(255,255,255,0.30); letter-spacing: 0.12em; text-transform: uppercase; margin-bottom: 10px; }

.context-badge {
    display: inline-flex; align-items: center; gap: 6px;
    background: rgba(0,220,120,0.10); border: 1px solid rgba(0,220,120,0.22);
    border-radius: 50px; padding: 4px 12px; font-size: 0.72rem;
    color: rgba(80,240,160,0.9); margin-bottom: 10px;
    animation: badgePop 0.4s cubic-bezier(0.16,1,0.3,1);
}
@keyframes badgePop { from { transform: scale(0.8); opacity: 0; } to { transform: scale(1); opacity: 1; } }
.no-context-badge {
    display: inline-flex; align-items: center; gap: 6px;
    background: rgba(255,160,0,0.08); border: 1px solid rgba(255,160,0,0.20);
    border-radius: 50px; padding: 4px 12px; font-size: 0.72rem;
    color: rgba(255,190,60,0.9); margin-bottom: 10px;
}

/* Empty state */
.empty-state {
    display: flex; flex-direction: column; align-items: center; justify-content: center;
    padding: 28px 20px; text-align: center;
    background: rgba(255,255,255,0.02); border: 1px solid rgba(255,255,255,0.06);
    border-radius: 22px; margin-bottom: 12px;
    animation: cardReveal 0.7s cubic-bezier(0.16,1,0.3,1) both;
}
.empty-globe { font-size: 3rem; margin-bottom: 10px; animation: iconFloat 5s ease-in-out infinite; display:inline-block; filter: drop-shadow(0 6px 20px rgba(80,160,255,0.4)); }
.empty-title { font-size: 1rem; font-weight: 700; color: rgba(255,255,255,0.78); margin-bottom: 6px; }
.empty-body { font-size: 0.76rem; color: rgba(255,255,255,0.35); line-height: 1.65; max-width: 230px; }

/* Quick prompts */
.quick-label { font-size: 0.66rem; font-weight: 700; color: rgba(255,255,255,0.28); text-transform: uppercase; letter-spacing: 0.12em; margin-bottom: 7px; }
.chips-wrap { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 12px; }
.chip {
    background: rgba(255,255,255,0.04); border: 1px solid rgba(255,255,255,0.09);
    border-radius: 50px; padding: 5px 11px; font-size: 0.72rem;
    color: rgba(200,220,255,0.70); cursor: pointer;
    transition: background 0.2s, border-color 0.2s, transform 0.15s;
    animation: statBoxIn 0.5s cubic-bezier(0.16,1,0.3,1) both;
}
.chip:hover { background: rgba(60,120,255,0.14); border-color: rgba(80,150,255,0.30); color: white; transform: translateY(-1px); }

/* Tips card */
.tips-card {
    background: linear-gradient(135deg, rgba(0,80,200,0.10) 0%, rgba(80,0,200,0.08) 100%);
    border: 1px solid rgba(80,130,255,0.14); border-radius: 18px; padding: 14px 16px;
    margin-bottom: 12px; position: relative; overflow: hidden;
    animation: bannerSlide 0.6s cubic-bezier(0.16,1,0.3,1) 0.3s both;
}
.tips-card::before {
    content: ''; position: absolute; top: 0; left: 0; right: 0; height: 1px;
    background: linear-gradient(90deg, transparent, rgba(100,180,255,0.35), transparent);
    animation: topLineScan 4s ease-in-out infinite;
}
.tips-title { font-size: 0.66rem; font-weight: 700; color: rgba(100,180,255,0.7); text-transform: uppercase; letter-spacing: 0.12em; margin-bottom: 8px; }
.tip-row { display: flex; align-items: flex-start; gap: 8px; margin-bottom: 5px; }
.tip-row:last-child { margin-bottom: 0; }
.tip-icon { font-size: 0.9rem; flex-shrink: 0; margin-top: 1px; }
.tip-text { font-size: 0.76rem; color: rgba(200,220,255,0.70); line-height: 1.5; }

/* Mini stats */
.mini-stats { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 7px; margin-bottom: 12px; }
.mini-stat {
    background: rgba(255,255,255,0.03); border: 1px solid rgba(255,255,255,0.07);
    border-radius: 14px; padding: 10px 8px; text-align: center;
    animation: statBoxIn 0.5s cubic-bezier(0.16,1,0.3,1) both;
    transition: background 0.2s, transform 0.2s;
}
.mini-stat:hover { background: rgba(60,120,255,0.10); transform: translateY(-2px); }
.mini-stat-icon { font-size: 1rem; display: block; margin-bottom: 3px; }
.mini-stat-val { font-family: 'Space Mono', monospace; font-size: 0.80rem; color: white; display: block; }
.mini-stat-lbl { font-size: 0.58rem; color: rgba(255,255,255,0.30); text-transform: uppercase; letter-spacing: 0.08em; margin-top: 1px; display: block; }

/* Chat */
[data-testid="stChatMessage"] {
    background: rgba(255,255,255,0.034) !important; border: 1px solid rgba(255,255,255,0.07) !important;
    border-radius: 16px !important; margin-bottom: 7px !important;
    animation: msgAppear 0.4s cubic-bezier(0.16,1,0.3,1); transition: background 0.2s;
}
[data-testid="stChatMessage"]:hover { background: rgba(255,255,255,0.055) !important; }
@keyframes msgAppear { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }
[data-testid="stChatMessage"] p { color: rgba(220,235,255,0.90) !important; font-size: 0.86rem !important; line-height: 1.6 !important; }

[data-testid="stChatInput"] {
    background: rgba(255,255,255,0.05) !important; border: 1px solid rgba(255,255,255,0.11) !important;
    border-radius: 16px !important; transition: border-color 0.3s, box-shadow 0.3s !important;
}
[data-testid="stChatInput"]:focus-within {
    border-color: rgba(80,140,255,0.45) !important;
    box-shadow: 0 0 0 3px rgba(60,110,255,0.10), 0 0 20px rgba(60,110,255,0.07) !important;
}
[data-testid="stChatInput"] textarea { color: rgba(220,235,255,0.92) !important; font-family: 'Outfit', sans-serif !important; font-size: 0.88rem !important; }

.stSpinner > div { border-color: rgba(80,140,255,0.15) !important; border-top-color: #5090ff !important; }
.stAlert { background: rgba(255,60,60,0.08) !important; border: 1px solid rgba(255,60,60,0.20) !important; border-radius: 14px !important; color: rgba(255,160,160,0.95) !important; }

::-webkit-scrollbar { width: 3px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: rgba(100,140,255,0.3); border-radius: 4px; }

.reveal { animation: revealUp 0.7s cubic-bezier(0.16,1,0.3,1) both; }
.reveal-1 { animation-delay: 0.05s; } .reveal-2 { animation-delay: 0.12s; }
@keyframes revealUp { from { opacity: 0; transform: translateY(16px); } to { opacity: 1; transform: translateY(0); } }
</style>

<div class="particles" id="particles"></div>
<script>
(function() {
    var colors = ['rgba(80,140,255,0.5)','rgba(120,80,255,0.4)','rgba(0,200,255,0.4)','rgba(255,255,255,0.25)'];
    var c = document.getElementById('particles');
    if (!c) return;
    for (var i = 0; i < 28; i++) {
        var p = document.createElement('div'); p.className = 'particle';
        p.style.setProperty('--size', (Math.random()*5+2)+'px');
        p.style.setProperty('--dur', (Math.random()*14+10)+'s');
        p.style.setProperty('--delay', (Math.random()*12)+'s');
        p.style.setProperty('--color', colors[Math.floor(Math.random()*colors.length)]);
        p.style.setProperty('--x', (Math.random()*100)+'%');
        c.appendChild(p);
    }
})();
</script>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────
#  SESSION STATE
# ─────────────────────────────────────────────────────────────
for key, default in [
    ("messages", []),
    ("weather_context", None),
    ("hourly_forecast", []),
    ("daily_forecast", []),
]:
    if key not in st.session_state:
        st.session_state[key] = default


# ─────────────────────────────────────────────────────────────
#  RENDER HELPERS
# ─────────────────────────────────────────────────────────────
def render_weather_card(ctx):
    temp, feels_like = ctx["temp"], ctx["feels_like"]
    humidity, wind   = ctx["humidity"], ctx["wind_speed"]
    desc, country    = ctx["description"], ctx["country"]
    city_name, vis_km = ctx["city"], ctx["visibility_km"]
    icon_url = f"https://openweathermap.org/img/wn/{ctx.get('icon_code','01d')}@4x.png"

    suggestions = []
    if any(w in desc.lower() for w in ["rain","drizzle","shower","storm"]):
        suggestions.append(("🌂", "Rain detected — pack an umbrella."))
    if any(w in desc.lower() for w in ["snow","blizzard","sleet"]):
        suggestions.append(("❄️", "Snow expected — dress warm & drive carefully."))
    if temp < 10:
        suggestions.append(("🧥", f"Only {temp:.0f}°C — wear a heavy coat."))
    elif temp < 18:
        suggestions.append(("🪶", f"Mild {temp:.0f}°C — a light jacket will do."))
    elif temp > 36:
        suggestions.append(("🌡", f"Very hot ({temp:.0f}°C) — stay hydrated."))
    if humidity > 80:
        suggestions.append(("💧", f"High humidity ({humidity}%) — feels muggy."))
    if wind > 30:
        suggestions.append(("💨", f"Strong winds at {wind} m/s — hold on!"))
    if not suggestions:
        suggestions.append(("✅", "Conditions look great — enjoy your day!"))

    items_html = "".join(
        f'<div class="suggestion-item"><span>{e}</span><span>{t}</span></div>'
        for e, t in suggestions
    )
    st.markdown(f"""
    <div class="weather-card">
        <div class="weather-icon-wrap">
            <img src="{icon_url}" style="width:80px;height:80px;object-fit:contain;">
        </div>
        <div class="temp-display">{temp:.1f}°C</div>
        <div class="city-name">{city_name.title()}, {country}</div>
        <div class="weather-desc">{desc}</div>
        <div class="stat-grid">
            <div class="stat-box"><span class="stat-emoji">🌡</span><div class="stat-label">Feels Like</div><div class="stat-value">{feels_like:.1f}°C</div></div>
            <div class="stat-box"><span class="stat-emoji">💧</span><div class="stat-label">Humidity</div><div class="stat-value">{humidity}%</div></div>
            <div class="stat-box"><span class="stat-emoji">💨</span><div class="stat-label">Wind</div><div class="stat-value">{wind} m/s</div></div>
            <div class="stat-box"><span class="stat-emoji">👁</span><div class="stat-label">Visibility</div><div class="stat-value">{vis_km} km</div></div>
        </div>
        <div class="suggestion-banner">{items_html}</div>
    </div>""", unsafe_allow_html=True)


def render_hourly_forecast(hourly):
    if not hourly:
        return
    st.markdown('<div class="section-title">⏱ Next 24 Hours</div>', unsafe_allow_html=True)
    pills = ""
    for i, h in enumerate(hourly[:8]):
        dt    = datetime.fromtimestamp(h["dt"])
        label = dt.strftime("%I %p").lstrip("0") if i > 0 else "Now"
        icon  = f"https://openweathermap.org/img/wn/{h['icon']}@2x.png"
        pills += f"""<div class="hour-pill" style="animation-delay:{i*0.05}s">
            <div class="hour-label">{label}</div>
            <img class="hour-icon" src="{icon}" alt="">
            <div class="hour-temp">{h['temp']:.0f}°C</div>
            <div class="hour-desc">{h['desc']}</div>
        </div>"""
    st.markdown(f'<div class="hourly-scroll">{pills}</div>', unsafe_allow_html=True)


def render_daily_forecast(daily):
    if not daily:
        return
    st.markdown('<div class="section-title">📅 5-Day Outlook</div>', unsafe_allow_html=True)
    t_min_all = min(d["temp_min"] for d in daily)
    t_max_all = max(d["temp_max"] for d in daily)
    t_range   = max(t_max_all - t_min_all, 1)
    rows = ""
    for i, d in enumerate(daily):
        dt      = datetime.fromtimestamp(d["dt"])
        lbl     = "Today" if i == 0 else dt.strftime("%a, %b ") + str(dt.day)
        icon    = f"https://openweathermap.org/img/wn/{d['icon']}@2x.png"
        bar_pct = max(10, int((d["temp_max"] - t_min_all) / t_range * 100))
        rows += f"""<div class="day-row" style="animation-delay:{i*0.07}s">
            <div class="day-name">{lbl}</div>
            <img src="{icon}" style="width:32px;height:32px;object-fit:contain;" alt="">
            <div class="day-bar-wrap">
                <div class="day-desc-small">{d['desc']}</div>
                <div class="day-bar-track"><div class="day-bar-fill" style="width:{bar_pct}%"></div></div>
            </div>
            <div class="day-temp-min">{d['temp_min']:.0f}°</div>
            <div class="day-temp-max">{d['temp_max']:.0f}°C</div>
        </div>"""
    st.markdown(rows, unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────
#  LAYOUT
# ─────────────────────────────────────────────────────────────
left, div_col, right = st.columns([2.2, 0.05, 1.75])

# ════════════════════════════════════════════
#  LEFT — WEATHER PANEL
# ════════════════════════════════════════════
with left:
    st.markdown("""
    <div class="reveal reveal-1">
        <div class="skymind-title">🌦 SkyMind</div>
        <div class="skymind-sub">Real-time weather · AI-powered advice</div>
    </div>""", unsafe_allow_html=True)

    city  = st.text_input("", placeholder="✈  Enter any city — Mumbai, Paris, Tokyo…", label_visibility="collapsed")
    fetch = st.button("Get Weather →")

    if fetch and city.strip():
        resp = requests.get(f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={WEATHER_API}&units=metric")
        if resp.status_code == 200:
            d = resp.json()
            st.session_state.weather_context = {
                "city": city, "country": d["sys"]["country"],
                "temp": d["main"]["temp"], "feels_like": d["main"]["feels_like"],
                "humidity": d["main"]["humidity"], "wind_speed": d["wind"]["speed"],
                "visibility_km": round(d.get("visibility", 0) / 1000, 1) if d.get("visibility") else "N/A",
                "description": d["weather"][0]["description"],
                "pressure": d["main"]["pressure"], "icon_code": d["weather"][0]["icon"],
            }
            st.session_state.messages = []

            fc = requests.get(f"https://api.openweathermap.org/data/2.5/forecast?q={city}&appid={WEATHER_API}&units=metric")
            if fc.status_code == 200:
                items = fc.json()["list"]
                st.session_state.hourly_forecast = [
                    {"dt": it["dt"], "temp": it["main"]["temp"],
                     "desc": it["weather"][0]["description"], "icon": it["weather"][0]["icon"]}
                    for it in items[:8]
                ]
                day_buckets = defaultdict(list)
                for it in items:
                    day_buckets[datetime.fromtimestamp(it["dt"]).strftime("%Y-%m-%d")].append(it)
                daily = []
                for day_key in sorted(day_buckets.keys())[:5]:
                    slots = day_buckets[day_key]
                    temps = [s["main"]["temp"] for s in slots]
                    noon  = [s for s in slots if datetime.fromtimestamp(s["dt"]).hour == 12]
                    rep   = noon[0] if noon else slots[len(slots)//2]
                    daily.append({"dt": slots[0]["dt"], "temp_min": min(temps), "temp_max": max(temps),
                                  "desc": rep["weather"][0]["description"], "icon": rep["weather"][0]["icon"]})
                st.session_state.daily_forecast = daily
                st.session_state.weather_context["forecast_summary"] = "; ".join(
                    f"{datetime.fromtimestamp(d['dt']).strftime('%a')}: {d['desc']}, {d['temp_min']:.0f}–{d['temp_max']:.0f}°C"
                    for d in daily
                )
            else:
                st.session_state.hourly_forecast = []
                st.session_state.daily_forecast  = []
        else:
            st.error("City not found — please check the spelling and try again.")
    elif fetch and not city.strip():
        st.warning("Please enter a city name.")

    if st.session_state.weather_context:
        render_weather_card(st.session_state.weather_context)
        render_hourly_forecast(st.session_state.hourly_forecast)
        render_daily_forecast(st.session_state.daily_forecast)
    else:
        # Rich empty state — left panel
        st.markdown("""
        <div style="margin-top:16px; background: rgba(255,255,255,0.02); border:1px solid rgba(255,255,255,0.06); border-radius:24px; padding:32px 24px; text-align:center; animation: cardReveal 0.8s cubic-bezier(0.16,1,0.3,1) both;">
            <div style="font-size:3.4rem; animation: iconFloat 5s ease-in-out infinite; display:inline-block; filter:drop-shadow(0 6px 24px rgba(80,160,255,0.4));">🌍</div>
            <div style="font-size:1.05rem; font-weight:700; color:rgba(255,255,255,0.75); margin:12px 0 7px;">Search any city to begin</div>
            <div style="font-size:0.78rem; color:rgba(255,255,255,0.32); line-height:1.7; max-width:290px; margin:0 auto;">
                Get live weather, a 24-hour hourly breakdown, and a 5-day forecast — all in one glance.
            </div>
            <div style="display:flex; justify-content:center; gap:8px; margin-top:20px; flex-wrap:wrap;">
                <div style="background:rgba(60,120,255,0.10);border:1px solid rgba(60,120,255,0.18);border-radius:50px;padding:5px 13px;font-size:0.72rem;color:rgba(160,200,255,0.8);">🇮🇳 Mumbai</div>
                <div style="background:rgba(60,120,255,0.10);border:1px solid rgba(60,120,255,0.18);border-radius:50px;padding:5px 13px;font-size:0.72rem;color:rgba(160,200,255,0.8);">🇫🇷 Paris</div>
                <div style="background:rgba(60,120,255,0.10);border:1px solid rgba(60,120,255,0.18);border-radius:50px;padding:5px 13px;font-size:0.72rem;color:rgba(160,200,255,0.8);">🇯🇵 Tokyo</div>
                <div style="background:rgba(60,120,255,0.10);border:1px solid rgba(60,120,255,0.18);border-radius:50px;padding:5px 13px;font-size:0.72rem;color:rgba(160,200,255,0.8);">🇺🇸 New York</div>
                <div style="background:rgba(60,120,255,0.10);border:1px solid rgba(60,120,255,0.18);border-radius:50px;padding:5px 13px;font-size:0.72rem;color:rgba(160,200,255,0.8);">🇦🇪 Dubai</div>
            </div>
        </div>

        <div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:10px;margin-top:12px;">
            <div style="background:rgba(255,255,255,0.03);border:1px solid rgba(255,255,255,0.06);border-radius:18px;padding:18px 12px;text-align:center;animation:statBoxIn 0.6s cubic-bezier(0.16,1,0.3,1) 0.1s both;">
                <div style="font-size:1.5rem;margin-bottom:7px;">⏱</div>
                <div style="font-size:0.74rem;font-weight:700;color:rgba(255,255,255,0.70);margin-bottom:4px;">24-Hour View</div>
                <div style="font-size:0.66rem;color:rgba(255,255,255,0.28);line-height:1.5;">Hourly temp &amp; conditions</div>
            </div>
            <div style="background:rgba(255,255,255,0.03);border:1px solid rgba(255,255,255,0.06);border-radius:18px;padding:18px 12px;text-align:center;animation:statBoxIn 0.6s cubic-bezier(0.16,1,0.3,1) 0.2s both;">
                <div style="font-size:1.5rem;margin-bottom:7px;">📅</div>
                <div style="font-size:0.74rem;font-weight:700;color:rgba(255,255,255,0.70);margin-bottom:4px;">5-Day Forecast</div>
                <div style="font-size:0.66rem;color:rgba(255,255,255,0.28);line-height:1.5;">Min / max daily outlook</div>
            </div>
            <div style="background:rgba(255,255,255,0.03);border:1px solid rgba(255,255,255,0.06);border-radius:18px;padding:18px 12px;text-align:center;animation:statBoxIn 0.6s cubic-bezier(0.16,1,0.3,1) 0.3s both;">
                <div style="font-size:1.5rem;margin-bottom:7px;">✨</div>
                <div style="font-size:0.74rem;font-weight:700;color:rgba(255,255,255,0.70);margin-bottom:4px;">AI Insights</div>
                <div style="font-size:0.66rem;color:rgba(255,255,255,0.28);line-height:1.5;">Smart outfit &amp; activity tips</div>
            </div>
        </div>

        <div style="background:rgba(255,255,255,0.02);border:1px solid rgba(255,255,255,0.05);border-radius:18px;padding:16px 18px;margin-top:12px;animation:bannerSlide 0.7s cubic-bezier(0.16,1,0.3,1) 0.4s both;">
            <div style="font-size:0.66rem;font-weight:700;color:rgba(100,180,255,0.6);text-transform:uppercase;letter-spacing:0.12em;margin-bottom:10px;">How it works</div>
            <div style="display:flex;flex-direction:column;gap:8px;">
                <div style="display:flex;align-items:center;gap:10px;">
                    <div style="width:24px;height:24px;border-radius:50%;background:rgba(60,120,255,0.20);border:1px solid rgba(60,120,255,0.30);display:flex;align-items:center;justify-content:center;font-size:0.7rem;color:rgba(120,180,255,0.9);font-weight:700;flex-shrink:0;">1</div>
                    <div style="font-size:0.76rem;color:rgba(200,220,255,0.60);">Type any city name above and click <strong style="color:rgba(200,220,255,0.85);">Get Weather</strong></div>
                </div>
                <div style="display:flex;align-items:center;gap:10px;">
                    <div style="width:24px;height:24px;border-radius:50%;background:rgba(60,120,255,0.20);border:1px solid rgba(60,120,255,0.30);display:flex;align-items:center;justify-content:center;font-size:0.7rem;color:rgba(120,180,255,0.9);font-weight:700;flex-shrink:0;">2</div>
                    <div style="font-size:0.76rem;color:rgba(200,220,255,0.60);">See live weather, 24-hour hourly & 5-day outlook instantly</div>
                </div>
                <div style="display:flex;align-items:center;gap:10px;">
                    <div style="width:24px;height:24px;border-radius:50%;background:rgba(60,120,255,0.20);border:1px solid rgba(60,120,255,0.30);display:flex;align-items:center;justify-content:center;font-size:0.7rem;color:rgba(120,180,255,0.9);font-weight:700;flex-shrink:0;">3</div>
                    <div style="font-size:0.76rem;color:rgba(200,220,255,0.60);">Chat with the AI on the right for personalised advice</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

# ════════════════════════════════════════════
#  DIVIDER
# ════════════════════════════════════════════
with div_col:
    st.markdown('<div class="v-divider-wrap"><div class="v-divider"></div></div>', unsafe_allow_html=True)

# ════════════════════════════════════════════
#  RIGHT — AI ASSISTANT PANEL
# ════════════════════════════════════════════
with right:
    st.markdown("""
    <div class="panel-header reveal reveal-1">
        <div class="ai-title">✨ AI Assistant</div>
        <div class="ai-subtitle">Weather-aware · Context-smart</div>
    </div>""", unsafe_allow_html=True)

    ctx = st.session_state.weather_context

    if ctx:
        st.markdown(
            f'<div class="context-badge">🟢 {ctx["city"].title()}, {ctx["country"]} · {ctx["temp"]:.1f}°C · {ctx["description"]}</div>',
            unsafe_allow_html=True
        )
        # Mini stats strip
        st.markdown(f"""
        <div class="mini-stats">
            <div class="mini-stat" style="animation-delay:0.05s">
                <span class="mini-stat-icon">🌡</span>
                <span class="mini-stat-val">{ctx['feels_like']:.0f}°C</span>
                <span class="mini-stat-lbl">Feels like</span>
            </div>
            <div class="mini-stat" style="animation-delay:0.12s">
                <span class="mini-stat-icon">💧</span>
                <span class="mini-stat-val">{ctx['humidity']}%</span>
                <span class="mini-stat-lbl">Humidity</span>
            </div>
            <div class="mini-stat" style="animation-delay:0.19s">
                <span class="mini-stat-icon">💨</span>
                <span class="mini-stat-val">{ctx['wind_speed']} m/s</span>
                <span class="mini-stat-lbl">Wind</span>
            </div>
        </div>""", unsafe_allow_html=True)

        # Quick prompt chips
        st.markdown('<div class="quick-label">Quick Questions</div>', unsafe_allow_html=True)
        chips = [
            ("👕", "What should I wear today?"),
            ("☂️", "Do I need an umbrella?"),
            ("🏃", "Good for outdoor exercise?"),
            ("✈️", "Any travel advisories?"),
            ("🌙", "Tonight's forecast?"),
            ("📆", "Best day this week?"),
        ]
        chip_html = '<div class="chips-wrap">' + "".join(
            f'<div class="chip" style="animation-delay:{i*0.06}s">{icon} {label}</div>'
            for i, (icon, label) in enumerate(chips)
        ) + '</div>'
        st.markdown(chip_html, unsafe_allow_html=True)

    else:
        st.markdown('<div class="no-context-badge">⚠ Fetch a city for weather-aware answers</div>', unsafe_allow_html=True)

        st.markdown("""
        <div class="empty-state">
            <div class="empty-globe">🤖</div>
            <div class="empty-title">Your weather companion</div>
            <div class="empty-body">Search for a city on the left and I'll give you personalised advice based on real-time conditions.</div>
        </div>""", unsafe_allow_html=True)

        st.markdown("""
        <div class="tips-card">
            <div class="tips-title">💡 What you can ask me</div>
            <div class="tip-row"><span class="tip-icon">👕</span><span class="tip-text">What should I wear for today's weather?</span></div>
            <div class="tip-row"><span class="tip-icon">🏕️</span><span class="tip-text">Is this weekend good for a camping trip?</span></div>
            <div class="tip-row"><span class="tip-icon">☂️</span><span class="tip-text">Should I carry an umbrella tomorrow?</span></div>
            <div class="tip-row"><span class="tip-icon">📅</span><span class="tip-text">What's the best day this week to go out?</span></div>
            <div class="tip-row"><span class="tip-icon">💊</span><span class="tip-text">Any health tips for today's conditions?</span></div>
        </div>""", unsafe_allow_html=True)

        st.markdown('<div class="quick-label">General questions</div>', unsafe_allow_html=True)
        general_chips = [
            ("🌍", "Best cities for sun this month"),
            ("🧥", "How to dress for cold weather?"),
            ("⚡", "What causes thunderstorms?"),
        ]
        st.markdown('<div class="chips-wrap">' + "".join(
            f'<div class="chip">{icon} {label}</div>' for icon, label in general_chips
        ) + '</div>', unsafe_allow_html=True)

    # Chat container
    chat_height = 340 if ctx else 240
    chat_container = st.container(height=chat_height)
    with chat_container:
        if not st.session_state.messages and ctx:
            st.markdown("""
            <div style="display:flex;flex-direction:column;align-items:center;justify-content:center;height:160px;opacity:0.45;">
                <div style="font-size:1.8rem;margin-bottom:6px;">💬</div>
                <div style="font-size:0.76rem;color:rgba(255,255,255,0.5);text-align:center;">Ask me anything about the weather!</div>
            </div>""", unsafe_allow_html=True)
        for msg in st.session_state.messages:
            avatar = "👤" if msg["role"] == "user" else "✨"
            with st.chat_message(msg["role"], avatar=avatar):
                st.markdown(msg["content"])

    user_input = st.chat_input("Ask about weather, outfits, plans…")

    if user_input:
        st.session_state.messages.append({"role": "user", "content": user_input})

        if ctx:
            is_followup = len(st.session_state.messages) > 1
            greeting = "Do NOT greet. Jump straight into the answer.\n\n" if is_followup else "Greet briefly then answer.\n\n"
            fc_block  = f"• 5-day forecast: {ctx['forecast_summary']}\n" if ctx.get("forecast_summary") else ""
            system = (
                f"You are SkyMind, a warm and witty weather-aware AI assistant.\n\n{greeting}"
                f"Live weather data:\n"
                f"• City: {ctx['city']}, {ctx['country']}\n"
                f"• Temperature: {ctx['temp']}°C (feels like {ctx['feels_like']}°C)\n"
                f"• Condition: {ctx['description']}\n"
                f"• Humidity: {ctx['humidity']}%\n"
                f"• Wind: {ctx['wind_speed']} m/s\n"
                f"• Pressure: {ctx['pressure']} hPa\n"
                f"• Visibility: {ctx['visibility_km']} km\n{fc_block}\n"
                f"Give specific, data-driven advice. Be friendly, concise, practical (3-5 sentences).\n"
                f"Reference actual numbers for outfit/activity/umbrella advice.\n"
                f"For weekly questions, use the 5-day forecast data."
            )
        else:
            is_followup = len(st.session_state.messages) > 1
            system = (
                f"You are SkyMind, a friendly AI for weather, travel, clothing, and outdoor planning.\n"
                f"{'Do NOT greet again. ' if is_followup else ''}"
                f"No city fetched yet — answer generally or suggest fetching a city."
            )

        full_prompt = system + "\n\n"
        for m in st.session_state.messages:
            full_prompt += f"{'User' if m['role']=='user' else 'Assistant'}: {m['content']}\n"
        full_prompt += "Assistant:"

        with st.spinner("Thinking…"):
            response  = client.models.generate_content(model="gemini-2.5-flash", contents=full_prompt)
            bot_reply = response.text.strip()

        st.session_state.messages.append({"role": "assistant", "content": bot_reply})
        st.rerun()