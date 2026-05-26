import streamlit as st
import requests
import pandas as pd
from typing import Dict, Any
import plotly.express as px
import plotly.graph_objects as go

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="LaptopIQ • AI Price Predictor",
    page_icon="💻",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ---------------------------------------------------------------------------
# Theme + CSS
# ---------------------------------------------------------------------------
CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=JetBrains+Mono:wght@400;600&display=swap');

:root {
  --bg-0: #07080d;
  --bg-1: #0d1018;
  --bg-2: #11151f;
  --surface: rgba(255, 255, 255, 0.04);
  --surface-strong: rgba(255, 255, 255, 0.07);
  --border: rgba(255, 255, 255, 0.08);
  --border-strong: rgba(255, 255, 255, 0.16);
  --text: #e7ecf3;
  --text-dim: #8a92a6;
  --accent: #7c5cff;
  --accent-2: #22d3ee;
  --accent-3: #f472b6;
  --success: #34d399;
  --danger: #f87171;
}

html, body, [class*="css"], .stApp {
  font-family: 'Space Grotesk', -apple-system, BlinkMacSystemFont, sans-serif !important;
  color: var(--text);
}

.stApp {
  background:
    radial-gradient(1200px 600px at 10% -10%, rgba(124,92,255,0.18), transparent 60%),
    radial-gradient(900px 500px at 100% 0%, rgba(34,211,238,0.14), transparent 60%),
    radial-gradient(700px 400px at 50% 100%, rgba(244,114,182,0.10), transparent 60%),
    linear-gradient(180deg, var(--bg-0) 0%, var(--bg-1) 100%);
  background-attachment: fixed;
}

/* Hide default streamlit chrome */
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {visibility: hidden;}
.block-container {padding-top: 1.5rem; padding-bottom: 4rem; max-width: 1200px;}

/* ---------------- Hero ---------------- */
.hero {
  position: relative;
  padding: 2.4rem 2.2rem;
  border-radius: 24px;
  background: linear-gradient(135deg, rgba(124,92,255,0.18), rgba(34,211,238,0.10) 60%, rgba(244,114,182,0.12));
  border: 1px solid var(--border-strong);
  overflow: hidden;
  margin-bottom: 1.6rem;
  backdrop-filter: blur(14px);
}
.hero::before {
  content: "";
  position: absolute;
  inset: 0;
  background:
    radial-gradient(400px 200px at 20% 30%, rgba(124,92,255,0.30), transparent 60%),
    radial-gradient(500px 220px at 80% 70%, rgba(34,211,238,0.25), transparent 60%);
  filter: blur(20px);
  z-index: 0;
}
.hero-inner { position: relative; z-index: 1; display: flex; align-items: center; justify-content: space-between; gap: 2rem; flex-wrap: wrap; }
.hero-title {
  font-size: 2.6rem;
  font-weight: 700;
  letter-spacing: -0.02em;
  margin: 0;
  background: linear-gradient(90deg, #fff, #c8b8ff 40%, #9ae9ff 80%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}
.hero-sub {
  color: var(--text-dim);
  font-size: 1.02rem;
  margin-top: 0.4rem;
  max-width: 580px;
  line-height: 1.5;
}
.hero-badge {
  display: inline-flex; align-items: center; gap: 0.5rem;
  padding: 0.35rem 0.75rem;
  background: rgba(255,255,255,0.06);
  border: 1px solid var(--border-strong);
  border-radius: 999px;
  font-size: 0.78rem;
  color: var(--text-dim);
  margin-bottom: 0.8rem;
  font-family: 'JetBrains Mono', monospace;
}
.hero-badge .dot { width: 8px; height: 8px; border-radius: 50%; background: var(--success); box-shadow: 0 0 12px var(--success); animation: pulse 2s infinite; }
.hero-badge.offline .dot { background: var(--danger); box-shadow: 0 0 12px var(--danger); }
@keyframes pulse { 0%,100% { opacity:1; transform: scale(1);} 50% { opacity: 0.6; transform: scale(0.85);} }

.hero-stats { display: flex; gap: 1.4rem; }
.hero-stat-num {
  font-size: 1.8rem; font-weight: 700; letter-spacing: -0.01em;
  background: linear-gradient(90deg, var(--accent-2), var(--accent));
  -webkit-background-clip: text; -webkit-text-fill-color: transparent;
}
.hero-stat-label { font-size: 0.78rem; color: var(--text-dim); text-transform: uppercase; letter-spacing: 0.08em; }

/* ---------------- Section headings ---------------- */
.section-title {
  display: flex; align-items: center; gap: 0.6rem;
  font-size: 1.05rem; font-weight: 600;
  color: var(--text);
  margin: 0.4rem 0 1rem 0;
  text-transform: uppercase;
  letter-spacing: 0.12em;
}
.section-title::before {
  content: ""; width: 4px; height: 18px;
  background: linear-gradient(180deg, var(--accent), var(--accent-2));
  border-radius: 4px;
}

/* ---------------- Glass card ---------------- */
.glass {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 18px;
  padding: 1.6rem;
  backdrop-filter: blur(12px);
  transition: border-color 0.2s ease, transform 0.2s ease;
}
.glass:hover { border-color: var(--border-strong); }

/* ---------------- Inputs ---------------- */
.stSelectbox label, .stSlider label, .stNumberInput label, .stCheckbox label, .stTextInput label {
  color: var(--text) !important;
  font-weight: 500 !important;
  font-size: 0.85rem !important;
  letter-spacing: 0.02em !important;
}
div[data-baseweb="select"] > div {
  background: var(--surface-strong) !important;
  border: 1px solid var(--border) !important;
  border-radius: 12px !important;
  color: var(--text) !important;
  min-height: 44px;
}
div[data-baseweb="select"] > div:hover { border-color: var(--accent) !important; }
.stSlider > div > div > div > div { background: var(--accent) !important; }
.stSlider [data-baseweb="slider"] [role="slider"] {
  background: #fff !important;
  border: 3px solid var(--accent) !important;
  box-shadow: 0 0 0 4px rgba(124,92,255,0.18) !important;
}
.stCheckbox > label > div:first-child {
  background: var(--surface-strong);
  border: 1px solid var(--border-strong);
  border-radius: 6px;
}

/* ---------------- Buttons ---------------- */
.stButton > button {
  width: 100%;
  background: linear-gradient(135deg, var(--accent) 0%, #5b8bff 50%, var(--accent-2) 100%);
  background-size: 200% 200%;
  color: #0a0b10;
  font-weight: 700;
  font-size: 1rem;
  letter-spacing: 0.04em;
  border: none;
  border-radius: 14px;
  padding: 0.95rem 1.4rem;
  transition: transform 0.15s ease, box-shadow 0.2s ease, background-position 0.4s ease;
  box-shadow: 0 10px 30px rgba(124,92,255,0.32), 0 0 0 1px rgba(255,255,255,0.06) inset;
}
.stButton > button:hover {
  transform: translateY(-1px);
  background-position: 100% 0%;
  box-shadow: 0 14px 40px rgba(124,92,255,0.45), 0 0 0 1px rgba(255,255,255,0.10) inset;
}
.stButton > button:active { transform: translateY(0); }

/* ---------------- Price card ---------------- */
.price-card {
  position: relative;
  padding: 2.4rem 2rem;
  border-radius: 22px;
  background:
    linear-gradient(180deg, rgba(124,92,255,0.10), rgba(34,211,238,0.04)),
    rgba(255,255,255,0.03);
  border: 1px solid var(--border-strong);
  overflow: hidden;
  text-align: center;
}
.price-card::after {
  content: ""; position: absolute; inset: -1px;
  background: linear-gradient(135deg, rgba(124,92,255,0.5), transparent 40%, rgba(34,211,238,0.5));
  border-radius: 22px; z-index: -1; filter: blur(14px); opacity: 0.55;
}
.price-label {
  text-transform: uppercase; letter-spacing: 0.18em;
  font-size: 0.78rem; color: var(--text-dim); margin-bottom: 0.6rem;
}
.price-value {
  font-family: 'Space Grotesk', sans-serif;
  font-size: 3.6rem; font-weight: 700; letter-spacing: -0.025em;
  background: linear-gradient(90deg, #fff 0%, #b8c7ff 50%, #6be4ff 100%);
  -webkit-background-clip: text; -webkit-text-fill-color: transparent;
  line-height: 1.05;
  animation: rise 0.6s ease both;
}
@keyframes rise { from { opacity: 0; transform: translateY(8px);} to { opacity:1; transform: translateY(0);} }
.price-id {
  font-family: 'JetBrains Mono', monospace; font-size: 0.72rem; color: var(--text-dim);
  margin-top: 0.8rem;
  padding: 0.3rem 0.7rem; background: rgba(255,255,255,0.04); border-radius: 8px;
  display: inline-block; border: 1px solid var(--border);
}

/* ---------------- Spec chips ---------------- */
.chip-row { display: flex; flex-wrap: wrap; gap: 0.5rem; margin-top: 1rem; }
.chip {
  display: inline-flex; align-items: center; gap: 0.4rem;
  padding: 0.4rem 0.8rem;
  background: rgba(255,255,255,0.04);
  border: 1px solid var(--border);
  border-radius: 999px;
  font-size: 0.78rem; color: var(--text);
}
.chip .k { color: var(--text-dim); }
.chip .v { font-weight: 600; }

/* ---------------- Mini stat tiles ---------------- */
.tile {
  padding: 1rem 1.1rem;
  border-radius: 14px;
  background: var(--surface);
  border: 1px solid var(--border);
}
.tile-label { font-size: 0.72rem; text-transform: uppercase; letter-spacing: 0.1em; color: var(--text-dim); }
.tile-value { font-size: 1.35rem; font-weight: 700; margin-top: 0.25rem; color: var(--text); }
.tile-value .unit { font-size: 0.85rem; color: var(--text-dim); font-weight: 500; margin-left: 0.25rem; }

/* ---------------- Tabs ---------------- */
.stTabs [data-baseweb="tab-list"] {
  gap: 0.4rem;
  background: var(--surface);
  padding: 0.4rem;
  border-radius: 14px;
  border: 1px solid var(--border);
}
.stTabs [data-baseweb="tab"] {
  background: transparent;
  border-radius: 10px;
  color: var(--text-dim);
  font-weight: 500;
  padding: 0.55rem 1rem;
}
.stTabs [aria-selected="true"] {
  background: rgba(124,92,255,0.18) !important;
  color: var(--text) !important;
}

/* ---------------- Tables ---------------- */
.stDataFrame { border-radius: 14px; overflow: hidden; border: 1px solid var(--border); }

/* ---------------- Alerts ---------------- */
.stAlert {
  background: var(--surface) !important;
  border: 1px solid var(--border-strong) !important;
  border-radius: 12px !important;
  color: var(--text) !important;
}

/* ---------------- Sidebar ---------------- */
section[data-testid="stSidebar"] {
  background: linear-gradient(180deg, #0a0c14, #0d1018) !important;
  border-right: 1px solid var(--border);
}

/* ---------------- Footer ---------------- */
.footer {
  text-align: center; color: var(--text-dim); font-size: 0.8rem;
  margin-top: 3rem; padding-top: 1.5rem; border-top: 1px solid var(--border);
}

/* ---------------- Loading skeleton ---------------- */
.skeleton {
  background: linear-gradient(90deg, rgba(255,255,255,0.04), rgba(255,255,255,0.08), rgba(255,255,255,0.04));
  background-size: 200% 100%;
  animation: shimmer 1.4s infinite;
  border-radius: 12px;
}
@keyframes shimmer { 0% { background-position: 200% 0; } 100% { background-position: -200% 0; } }
</style>
"""

st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# App
# ---------------------------------------------------------------------------
class LaptopPricePredictorFrontend:
    def __init__(self):
        self.api_base_url = "http://localhost:8000/api/v1/prediction"
        self.available_companies = [
            "Apple", "HP", "Acer", "Asus", "Dell", "Lenovo",
            "MSI", "Toshiba", "Samsung", "Other",
        ]
        self.available_types = [
            "Ultrabook", "Notebook", "Netbook", "Gaming",
            "2 in 1 Convertible", "Workstation",
        ]
        self.available_cpus = [
            "Intel Core i3", "Intel Core i5", "Intel Core i7",
            "Intel Core i9", "AMD Processor", "Other Intel Processor",
        ]
        self.available_gpus = ["Intel", "AMD", "Nvidia"]
        self.available_os = ["Mac", "Windows", "Others/No OS/Linux"]

    # ------------- helpers -------------
    @staticmethod
    def format_price(price) -> str:
        try:
            if isinstance(price, str):
                price = float(price.replace("₹", "").replace(",", ""))
            return f"₹{price:,.2f}"
        except (ValueError, TypeError):
            return f"₹{price}"

    def check_api_health(self) -> bool:
        try:
            r = requests.get(f"{self.api_base_url}/health", timeout=3)
            return r.status_code == 200
        except Exception:
            return False

    def make_prediction(self, features: Dict[str, Any]):
        try:
            r = requests.post(f"{self.api_base_url}/predict", json=features, timeout=10)
            if r.status_code == 200:
                return r.json()
            st.error(f"API error: {r.status_code} — {r.text}")
        except Exception as e:
            st.error(f"Connection error: {e}")
        return None

    def get_prediction_history(self):
        try:
            r = requests.get(f"{self.api_base_url}/predictions?limit=50", timeout=5)
            if r.status_code == 200:
                return r.json()
        except Exception:
            pass
        return []

    # ------------- UI sections -------------
    def render_hero(self, api_online: bool, history_count: int):
        badge_class = "" if api_online else "offline"
        badge_text = "API ONLINE" if api_online else "API OFFLINE"
        st.markdown(
            f"""
            <div class="hero">
              <div class="hero-inner">
                <div>
                  <div class="hero-badge {badge_class}"><span class="dot"></span>{badge_text} · v1.0</div>
                  <h1 class="hero-title">Predict any laptop price<br/>in milliseconds.</h1>
                  <p class="hero-sub">An ML-powered estimator trained on thousands of laptop configurations.
                  Tune the specs on the left and watch the price update in real time.</p>
                </div>
                <div class="hero-stats">
                  <div>
                    <div class="hero-stat-num">{history_count}</div>
                    <div class="hero-stat-label">Predictions</div>
                  </div>
                  <div>
                    <div class="hero-stat-num">12</div>
                    <div class="hero-stat-label">Features</div>
                  </div>
                  <div>
                    <div class="hero-stat-num">~50ms</div>
                    <div class="hero-stat-label">Inference</div>
                  </div>
                </div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    def render_inputs(self) -> Dict[str, Any]:
        # Section heading
        st.markdown('<div class="section-title">Configure your laptop</div>', unsafe_allow_html=True)

        with st.container():
            st.markdown('<div class="glass">', unsafe_allow_html=True)

            tab_brand, tab_perf, tab_display = st.tabs(["Brand & Build", "Performance", "Display & OS"])

            with tab_brand:
                c1, c2, c3 = st.columns(3)
                with c1:
                    company = st.selectbox("Manufacturer", self.available_companies, index=4)
                with c2:
                    type_name = st.selectbox("Form factor", self.available_types, index=1)
                with c3:
                    weight = st.slider("Weight (kg)", 0.5, 5.0, 2.0, 0.1)

            with tab_perf:
                c1, c2 = st.columns(2)
                with c1:
                    cpu_brand = st.selectbox("Processor", self.available_cpus, index=1)
                    ram = st.selectbox("RAM (GB)", [2, 4, 6, 8, 12, 16, 24, 32, 64], index=3)
                with c2:
                    gpu_brand = st.selectbox("Graphics", self.available_gpus, index=0)
                    ssd = st.selectbox("SSD (GB)", [0, 128, 256, 512, 1024, 2048], index=2)
                hdd = st.selectbox("HDD (GB)", [0, 500, 1000, 2000], index=0)

            with tab_display:
                c1, c2 = st.columns(2)
                with c1:
                    os_choice = st.selectbox("Operating system", self.available_os, index=1)
                    ppi = st.slider("Screen PPI", 90, 400, 141, 1)
                with c2:
                    touchscreen = st.checkbox("Touchscreen", value=False)
                    ips = st.checkbox("IPS display", value=True)

            st.markdown('</div>', unsafe_allow_html=True)

        return {
            "company": company,
            "type_name": type_name,
            "ram": ram,
            "weight": weight,
            "touchscreen": 1 if touchscreen else 0,
            "ips": 1 if ips else 0,
            "ppi": float(ppi),
            "cpu_brand": cpu_brand,
            "hdd": hdd,
            "ssd": ssd,
            "gpu_brand": gpu_brand,
            "os": os_choice,
        }

    def render_prediction_result(self, prediction_data: Dict):
        if not prediction_data:
            return

        st.markdown('<div class="section-title">Predicted Price</div>', unsafe_allow_html=True)

        price_display = prediction_data.get("price_formatted", "")
        if not price_display.startswith("₹") or "," not in price_display:
            price_display = self.format_price(prediction_data.get("predicted_price", 0))

        pid = prediction_data.get("prediction_id", "")
        features = prediction_data.get("features", {})

        st.markdown(
            f"""
            <div class="price-card">
              <div class="price-label">Estimated market value</div>
              <div class="price-value">{price_display}</div>
              <div class="price-id">ID · {pid[:18]}…</div>
              <div class="chip-row" style="justify-content:center;">
                <span class="chip"><span class="k">Brand</span><span class="v">{features.get('company','—')}</span></span>
                <span class="chip"><span class="k">CPU</span><span class="v">{features.get('cpu_brand','—')}</span></span>
                <span class="chip"><span class="k">GPU</span><span class="v">{features.get('gpu_brand','—')}</span></span>
                <span class="chip"><span class="k">OS</span><span class="v">{features.get('os','—')}</span></span>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Mini stat tiles
        st.markdown("<div style='height:1rem;'></div>", unsafe_allow_html=True)
        c1, c2, c3, c4 = st.columns(4)
        for col, label, value, unit in [
            (c1, "RAM", features.get("ram", 0), "GB"),
            (c2, "SSD", features.get("ssd", 0), "GB"),
            (c3, "HDD", features.get("hdd", 0), "GB"),
            (c4, "Weight", features.get("weight", 0), "kg"),
        ]:
            with col:
                st.markdown(
                    f"""
                    <div class="tile">
                      <div class="tile-label">{label}</div>
                      <div class="tile-value">{value}<span class="unit">{unit}</span></div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

    def render_price_comparison(self, current_prediction: Dict):
        st.markdown('<div class="section-title">Price Benchmarks</div>', unsafe_allow_html=True)

        common_configs = [
            {"name": "Budget", "company": "Acer", "type_name": "Notebook", "ram": 4, "weight": 2.2,
             "touchscreen": 0, "ips": 0, "ppi": 120, "cpu_brand": "Intel Core i3",
             "hdd": 1000, "ssd": 0, "gpu_brand": "Intel", "os": "Windows"},
            {"name": "Mid-range", "company": "Dell", "type_name": "Notebook", "ram": 8, "weight": 2.0,
             "touchscreen": 0, "ips": 1, "ppi": 141, "cpu_brand": "Intel Core i5",
             "hdd": 0, "ssd": 256, "gpu_brand": "Intel", "os": "Windows"},
            {"name": "Gaming", "company": "Asus", "type_name": "Gaming", "ram": 16, "weight": 2.5,
             "touchscreen": 0, "ips": 1, "ppi": 141, "cpu_brand": "Intel Core i7",
             "hdd": 1000, "ssd": 512, "gpu_brand": "Nvidia", "os": "Windows"},
            {"name": "MacBook", "company": "Apple", "type_name": "Ultrabook", "ram": 8, "weight": 1.3,
             "touchscreen": 0, "ips": 1, "ppi": 227, "cpu_brand": "Intel Core i5",
             "hdd": 0, "ssd": 256, "gpu_brand": "Intel", "os": "Mac"},
        ]
        current_config = {"name": "Your build", **{k: current_prediction["features"][k] for k in current_prediction["features"]}}

        predictions = []
        for cfg in common_configs + [current_config]:
            payload = {k: v for k, v in cfg.items() if k != "name"}
            res = self.make_prediction(payload)
            if res:
                predictions.append({
                    "name": cfg["name"],
                    "price": res["predicted_price"],
                    "is_current": cfg["name"] == "Your build",
                })

        if len(predictions) < 2:
            return

        df = pd.DataFrame(predictions)

        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=df["name"],
            y=df["price"],
            marker=dict(
                color=["#7c5cff" if c else "#22d3ee" for c in df["is_current"].apply(lambda x: not x)],
                line=dict(color="rgba(255,255,255,0.1)", width=1),
            ),
            text=[self.format_price(p) for p in df["price"]],
            textposition="outside",
            textfont=dict(color="#e7ecf3", size=12, family="Space Grotesk"),
            hovertemplate="<b>%{x}</b><br>%{text}<extra></extra>",
        ))
        fig.update_layout(
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#e7ecf3", family="Space Grotesk"),
            xaxis=dict(showgrid=False, color="#8a92a6"),
            yaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,0.06)", color="#8a92a6", tickprefix="₹", tickformat=","),
            margin=dict(t=30, b=20, l=20, r=20),
            height=380,
            showlegend=False,
        )
        st.plotly_chart(fig, use_container_width=True)

    def render_prediction_history(self):
        st.markdown('<div class="section-title">Recent Predictions</div>', unsafe_allow_html=True)
        history = self.get_prediction_history()
        if not history:
            st.info("No predictions yet — run one above to populate history.")
            return

        rows = []
        for rec in history[:20]:
            price_display = rec.get("price_formatted", "")
            if not price_display.startswith("₹") or "," not in price_display:
                price_display = self.format_price(rec.get("output_prediction", 0))
            rows.append({
                "ID": rec["prediction_id"][:8] + "…",
                "Price": price_display,
                "Brand": rec["input_features"]["company"],
                "Type": rec["input_features"]["type_name"],
                "RAM": f"{rec['input_features']['ram']} GB",
                "When": rec["timestamp"][:19].replace("T", " "),
            })
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

        prices = [float(r["output_prediction"]) for r in history]
        fig = px.histogram(x=prices, nbins=20)
        fig.update_traces(marker=dict(color="#7c5cff", line=dict(color="rgba(255,255,255,0.08)", width=1)))
        fig.update_layout(
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#e7ecf3", family="Space Grotesk"),
            xaxis=dict(showgrid=False, color="#8a92a6", tickprefix="₹", tickformat=",", title="Price"),
            yaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,0.06)", color="#8a92a6", title="Count"),
            margin=dict(t=30, b=20, l=20, r=20),
            height=300,
            bargap=0.06,
        )
        st.plotly_chart(fig, use_container_width=True)

    # ------------- runner -------------
    def run(self):
        api_online = self.check_api_health()
        history = self.get_prediction_history() if api_online else []

        self.render_hero(api_online, len(history))

        if not api_online:
            st.error(
                "Backend is not reachable. Start it with:\n\n"
                "`uvicorn main:app --reload --host 0.0.0.0 --port 8000`"
            )
            return

        features = self.render_inputs()

        st.markdown("<div style='height:0.6rem;'></div>", unsafe_allow_html=True)
        c1, c2, c3 = st.columns([1, 2, 1])
        with c2:
            predict_clicked = st.button("⚡  Predict Price", type="primary", use_container_width=True)

        if predict_clicked:
            with st.spinner("Crunching the model…"):
                result = self.make_prediction(features)
            if result:
                st.markdown("<div style='height:1.2rem;'></div>", unsafe_allow_html=True)
                self.render_prediction_result(result)
                st.markdown("<div style='height:1.4rem;'></div>", unsafe_allow_html=True)
                self.render_price_comparison(result)
                st.markdown("<div style='height:1.4rem;'></div>", unsafe_allow_html=True)
                self.render_prediction_history()
        else:
            st.markdown(
                """
                <div class="glass" style="margin-top:1rem; text-align:center;">
                  <div style="font-size:0.9rem; color:var(--text-dim);">
                    Tune the configuration above and hit <b style="color:var(--text);">Predict Price</b>
                    to generate an estimate.
                  </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.markdown(
            '<div class="footer">LaptopIQ · FastAPI + Streamlit · ML pricing engine</div>',
            unsafe_allow_html=True,
        )


if __name__ == "__main__":
    LaptopPricePredictorFrontend().run()
