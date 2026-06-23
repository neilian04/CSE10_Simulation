import streamlit as st
import pandas as pd
import numpy as np
import time
import random
import math

# ─────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    layout="wide",
    page_title="Buhangin Relief Simulation",
    page_icon="🚛"
)

# ─────────────────────────────────────────────
# GLOBAL CSS
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Rajdhani:wght@400;600;700&family=Share+Tech+Mono&display=swap');

html, body, [class*="css"] {
    font-family: 'Rajdhani', sans-serif;
}

/* ── Main background ── */
.main .block-container {
    background: #0a0f1e;
    padding: 1.5rem 2rem;
    max-width: 1400px;
}

/* ── Title ── */
.sim-title {
    font-family: 'Rajdhani', sans-serif;
    font-size: 2.1rem;
    font-weight: 700;
    color: #e2f0ff;
    letter-spacing: 2px;
    text-transform: uppercase;
    margin-bottom: 0;
}
.sim-subtitle {
    font-family: 'Share Tech Mono', monospace;
    font-size: 0.78rem;
    color: #4a9eff;
    letter-spacing: 3px;
    margin-bottom: 1.2rem;
}

/* ── MAP CONTAINER ── */
.map-wrapper {
    background: #0d1526;
    border: 1px solid #1e3a6e;
    border-radius: 12px;
    padding: 1rem;
    box-shadow: 0 0 40px rgba(30, 80, 200, 0.15) inset;
}

/* ── METRIC CARDS ── */
.metric-card {
    background: linear-gradient(135deg, #101c35 0%, #0d1828 100%);
    border: 1px solid #1e3a6e;
    border-radius: 10px;
    padding: 1rem 1.2rem;
    text-align: center;
    box-shadow: 0 4px 20px rgba(0,0,0,0.3);
}
.metric-label {
    font-family: 'Share Tech Mono', monospace;
    font-size: 0.68rem;
    color: #4a9eff;
    letter-spacing: 2px;
    text-transform: uppercase;
}
.metric-value {
    font-family: 'Rajdhani', sans-serif;
    font-size: 2rem;
    font-weight: 700;
    color: #e2f0ff;
    line-height: 1.1;
}
.metric-unit {
    font-size: 0.9rem;
    color: #7ab3ff;
}

/* ── TABLE ── */
.stDataFrame {
    border-radius: 8px;
    overflow: hidden;
}

/* ── SIDEBAR ── */
section[data-testid="stSidebar"] {
    background: #080e1c !important;
    border-right: 1px solid #1e3a6e;
}
section[data-testid="stSidebar"] * {
    color: #c8d8f0 !important;
}

/* ── PROGRESS BAR ── */
.progress-bar-bg {
    background: #1a2540;
    border-radius: 6px;
    height: 18px;
    width: 100%;
    overflow: hidden;
    margin: 4px 0;
}
.progress-bar-fill {
    height: 100%;
    border-radius: 6px;
    transition: width 0.4s ease;
    display: flex;
    align-items: center;
    justify-content: flex-end;
    padding-right: 6px;
}
.progress-text {
    font-family: 'Share Tech Mono', monospace;
    font-size: 0.7rem;
    color: #fff;
    font-weight: bold;
}

/* ── STATUS BADGE ── */
.badge {
    display: inline-block;
    padding: 2px 10px;
    border-radius: 20px;
    font-size: 0.72rem;
    font-family: 'Share Tech Mono', monospace;
    font-weight: bold;
    letter-spacing: 1px;
}
.badge-green  { background: #0d3320; color: #2dde98; border: 1px solid #2dde98; }
.badge-yellow { background: #2e2500; color: #ffd93d; border: 1px solid #ffd93d; }
.badge-red    { background: #2d0d0d; color: #ff5e5e; border: 1px solid #ff5e5e; }
.badge-gray   { background: #1a1a2e; color: #8899bb; border: 1px solid #8899bb; }

/* ── LOG BOX ── */
.log-box {
    background: #070c18;
    border: 1px solid #1e3a6e;
    border-radius: 8px;
    padding: 0.8rem 1rem;
    font-family: 'Share Tech Mono', monospace;
    font-size: 0.72rem;
    color: #4a9eff;
    height: 200px;
    overflow-y: auto;
    line-height: 1.7;
}
.log-entry-ok   { color: #2dde98; }
.log-entry-warn { color: #ffd93d; }
.log-entry-err  { color: #ff5e5e; }
.log-entry-info { color: #7ab3ff; }

/* ── SECTION HEADERS ── */
.section-header {
    font-family: 'Rajdhani', sans-serif;
    font-size: 1.15rem;
    font-weight: 700;
    color: #4a9eff;
    letter-spacing: 2px;
    text-transform: uppercase;
    border-bottom: 1px solid #1e3a6e;
    padding-bottom: 4px;
    margin-bottom: 0.6rem;
}

/* ── INFO BOX ── */
.info-box {
    background: #0d1828;
    border-left: 3px solid #4a9eff;
    border-radius: 0 8px 8px 0;
    padding: 0.6rem 0.9rem;
    font-size: 0.83rem;
    color: #c8d8f0;
    margin-bottom: 0.5rem;
}
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# SIMULATION ENGINE
# ─────────────────────────────────────────────

# Evacuation Center definitions
CENTERS = {
    "Evacuation Center-1": {
        "name": "Evacuation Center 1",
        "location": "West Buhangin",
        "pos": "top-left",
        "demand_mre": 150,
        "demand_water": 150,
        "color": "#3b82f6",
        "icon": "🏫"
    },
    "Evacuation Center-2": {
        "name": "Evacuation Center 2",
        "location": "East Buhangin",
        "pos": "top-right",
        "demand_mre": 150,
        "demand_water": 150,
        "color": "#22c55e",
        "icon": "🏟️"
    },
    "Evacuation Center-3": {
        "name": "Evacuation Center 3",
        "location": "South Buhangin",
        "pos": "bottom-left",
        "demand_mre": 150,
        "demand_water": 150,
        "color": "#f59e0b",
        "icon": "🏠"
    },
    "Evacuation Center-4": {
        "name": "Evacuation Center 4",
        "location": "North Buhangin",
        "pos": "bottom-right",
        "demand_mre": 150,
        "demand_water": 150,
        "color": "#ec4899",
        "icon": "⛺"
    },
}

ROUTE_DISTANCES = {
    "Evacuation Center-1": 3.2,
    "Evacuation Center-2": 4.1,
    "Evacuation Center-3": 2.8,
    "Evacuation Center-4": 5.5,
}

AVG_SPEED_KMH = 40  # urban disaster speed

def compute_delivery_time(distance_km, num_trucks, load_factor):
    """Simulate delivery time in minutes with variability."""
    base = (distance_km / AVG_SPEED_KMH) * 60
    loading_time = 10 + (load_factor / 100) * 8
    congestion = random.uniform(0.9, 1.3)
    return round((base + loading_time) * congestion, 1)

def run_simulation(truck_config, capacity_mre, capacity_water, priority_mode, fast_forward=1.0, map_placeholder=None, log_placeholder=None):
    """
    Time-stepped simulation. Each evacuation center receives supplies only when its trucks "arrive".
    fast_forward: multiplier for simulated speed (e.g., 2.0 = twice as fast)
    map_placeholder, log_placeholder: optional Streamlit placeholder objects to render live updates.
    """
    # Precompute planned deliveries and ETAs
    planned = {}
    logs = []
    total_demand_mre = sum(c["demand_mre"] for c in CENTERS.values())
    total_demand_water = sum(c["demand_water"] for c in CENTERS.values())

    logs.append(("info", f"[SIM START] Simulation initiated — Priority Mode: {priority_mode}"))
    logs.append(("info", "[HUB] Regional Relief Supply Center (Buhangin) — dispatching vehicles..."))

    arrival_times = []

    for ec_id, ec in CENTERS.items():
        n_trucks = truck_config.get(ec_id, 0)
        dist = ROUTE_DISTANCES[ec_id]

        if n_trucks == 0:
            planned[ec_id] = {
                "trucks": 0,
                "planned_mre": 0,
                "planned_water": 0,
                "mre_pct": 0.0,
                "water_pct": 0.0,
                "eta": None,
                "arrived": False,
            }
            logs.append(("warn", f"[{ec_id}] ⚠ No trucks assigned — {ec['name']} unserved!"))
            continue

        planned_mre = min(n_trucks * capacity_mre, ec["demand_mre"])
        planned_water = min(n_trucks * capacity_water, ec["demand_water"])
        mre_pct = (planned_mre / ec["demand_mre"]) * 100
        water_pct = (planned_water / ec["demand_water"]) * 100
        load_factor = ((planned_mre + planned_water) / ((capacity_mre + capacity_water) * n_trucks)) * 100
        eta = compute_delivery_time(dist, n_trucks, load_factor)

        planned[ec_id] = {
            "trucks": n_trucks,
            "planned_mre": planned_mre,
            "planned_water": planned_water,
            "mre_pct": round(mre_pct, 1),
            "water_pct": round(water_pct, 1),
            "eta": eta,
            "arrived": False,
        }
        arrival_times.append(eta)

        # Log initial dispatch (does not imply arrival)
        if mre_pct >= 100 and water_pct >= 100:
            logs.append(("info", f"[{ec_id}] → {ec['name']} dispatched ({n_trucks} truck(s)) | ETA: {eta} min"))
        else:
            logs.append(("info", f"[{ec_id}] → {ec['name']} dispatched (partial load) | ETA: {eta} min"))

    # If there are no dispatched trucks, return quickly
    if not arrival_times:
        results = {
            ec_id: {
                "trucks": planned.get(ec_id, {}).get("trucks", 0),
                "mre_sent": 0,
                "water_sent": 0,
                "mre_pct": 0.0,
                "water_pct": 0.0,
                "delivery_time": None,
                "status": "Standby",
                "bottleneck": True,
            } for ec_id in CENTERS
        }
        recommendations = generate_recommendations(results, 0, 0, 0, 0, truck_config)
        summary = {
            "overall_mre_pct": 0.0,
            "overall_water_pct": 0.0,
            "total_mre_sent": 0,
            "total_water_sent": 0,
            "avg_delivery_time": 0,
            "max_delivery_time": 0,
            "total_trucks": sum(truck_config.values()),
            "resource_utilization": 0,
            "bottlenecks": [ec for ec, r in results.items() if r["bottleneck"]],
            "logs": logs,
            "recommendations": recommendations,
        }
        return results, summary

    # Time-step simulation
    simulated_time = 0.0
    max_eta = max(arrival_times)
    step_minutes = 1.0
    # Sleep duration scales inversely with fast_forward (faster = smaller sleep)
    base_sleep = 0.45
    sleep_time = max(0.03, base_sleep / max(0.1, fast_forward))

    # Initialize dynamic results (delivered only when arrived)
    results = {
        ec_id: {
            "trucks": planned.get(ec_id, {}).get("trucks", 0),
            "mre_sent": 0,
            "water_sent": 0,
            "mre_pct": 0.0,
            "water_pct": 0.0,
            "delivery_time": planned.get(ec_id, {}).get("eta", None),
            "status": "Waiting" if planned.get(ec_id, {}).get("trucks", 0) == 0 else "En Route",
            "bottleneck": True,
        } for ec_id in CENTERS
    }

    # Live update loop
    while simulated_time <= max_eta + 1:
        # Check arrivals
        for ec_id, p in planned.items():
            if p.get("arrived"):
                continue
            eta = p.get("eta")
            if eta is None:
                continue
            if simulated_time >= eta:
                # Mark as arrived and commit deliveries
                p["arrived"] = True
                results[ec_id]["mre_sent"] = p["planned_mre"]
                results[ec_id]["water_sent"] = p["planned_water"]
                results[ec_id]["mre_pct"] = p["mre_pct"]
                results[ec_id]["water_pct"] = p["water_pct"]
                # Determine final status
                if p["mre_pct"] >= 100 and p["water_pct"] >= 100:
                    results[ec_id]["status"] = "Fulfilled ✓"
                    logs.append(("ok", f"[{ec_id}] ✓ Trucks arrived — {CENTERS[ec_id]['name']} fully supplied ({p['planned_mre']} MRE / {p['planned_water']} Water)."))
                elif p["mre_pct"] > 0 or p["water_pct"] > 0:
                    results[ec_id]["status"] = "Partial ⚠"
                    logs.append(("warn", f"[{ec_id}] ⚠ Trucks arrived — {CENTERS[ec_id]['name']} partially supplied ({p['mre_pct']}% MRE / {p['water_pct']}% Water)."))
                else:
                    results[ec_id]["status"] = "Waiting ✗"
                    logs.append(("err", f"[{ec_id}] ✗ Trucks arrived but carried zero supplies."))
                results[ec_id]["bottleneck"] = results[ec_id]["mre_pct"] < 80 or results[ec_id]["water_pct"] < 80

        # Render intermediate map and logs if placeholders were provided
        if map_placeholder is not None:
            try:
                map_placeholder.markdown(render_map(results, truck_config, sim_running=True), unsafe_allow_html=True)
            except Exception:
                pass
        if log_placeholder is not None:
            try:
                log_html = ""
                for (level, msg) in logs:
                    css_class = {"ok": "log-entry-ok", "warn": "log-entry-warn", "err": "log-entry-err"}.get(level, "log-entry-info")
                    log_html += f'<div class="{css_class}">{msg}</div>'
                log_placeholder.markdown(f'<div class="log-box">{log_html}</div>', unsafe_allow_html=True)
            except Exception:
                pass

        # Advance simulated time
        time.sleep(sleep_time)
        simulated_time += step_minutes * fast_forward

        # Break early if all arrived
        if all(p.get("arrived") or p.get("eta") is None for p in planned.values()):
            break

    # Final aggregation after all arrivals
    total_mre_sent = sum(r["mre_sent"] for r in results.values())
    total_water_sent = sum(r["water_sent"] for r in results.values())
    overall_mre = (total_mre_sent / total_demand_mre) * 100 if total_demand_mre else 0
    overall_water = (total_water_sent / total_demand_water) * 100 if total_demand_water else 0
    delivery_times = [p["eta"] for p in planned.values() if p.get("eta") is not None]
    avg_time = round(np.mean(delivery_times), 1) if delivery_times else 0
    max_time = round(max(delivery_times), 1) if delivery_times else 0
    resource_util = round(
        sum(truck_config.values()) / (len(CENTERS) * max(truck_config.values(), default=1)) * 100, 1
    ) if any(truck_config.values()) else 0

    bottlenecks = [ec_id for ec_id, r in results.items() if r["bottleneck"]]
    if bottlenecks:
        logs.append(("err", f"[ALERT] Bottleneck detected at: {', '.join(bottlenecks)}"))
    else:
        logs.append(("ok", "[STATUS] All centers at optimal fulfillment."))

    logs.append(("info", f"[SUMMARY] MRE Fulfillment: {overall_mre:.1f}% | Water: {overall_water:.1f}% | Avg ETA: {avg_time} min"))

    # Recommendations
    recommendations = generate_recommendations(results, overall_mre, overall_water, avg_time, max_time, truck_config)

    summary = {
        "overall_mre_pct": round(overall_mre, 1),
        "overall_water_pct": round(overall_water, 1),
        "total_mre_sent": int(total_mre_sent),
        "total_water_sent": int(total_water_sent),
        "avg_delivery_time": avg_time,
        "max_delivery_time": max_time,
        "total_trucks": sum(truck_config.values()),
        "resource_utilization": resource_util,
        "bottlenecks": bottlenecks,
        "logs": logs,
        "recommendations": recommendations,
    }

    return results, summary


def generate_recommendations(results, mre_pct, water_pct, avg_time, max_time, truck_config):
    recs = []

    unserved = [ec_id for ec_id, r in results.items() if r["trucks"] == 0]
    if unserved:
        recs.append({
            "type": "critical",
            "msg": f"Immediately assign trucks to {', '.join(unserved)} — these centers received zero supplies."
        })

    partial = [ec_id for ec_id, r in results.items() if 0 < r.get("mre_pct", 0) < 100]
    if partial:
        recs.append({
            "type": "warning",
            "msg": f"Increase truck capacity or vehicle count for {', '.join(partial)} to achieve full fulfillment."
        })

    if max_time > 60:
        farthest = max(ROUTE_DISTANCES, key=ROUTE_DISTANCES.get)
        recs.append({
            "type": "warning",
            "msg": f"{farthest} has the longest route ({ROUTE_DISTANCES[farthest]} km). Pre-position supplies closer or deploy additional fast vehicles."
        })

    counts = list(truck_config.values())
    if max(counts) - min(counts) > 2:
        recs.append({
            "type": "info",
            "msg": "Uneven truck distribution detected. Consider redistributing vehicles more equitably across all centers."
        })

    if mre_pct >= 100 and water_pct >= 100:
        recs.append({
            "type": "success",
            "msg": "All demand fulfilled! Consider reducing truck count to free up resources for other districts."
        })

    if not recs:
        recs.append({
            "type": "info",
            "msg": "System is operating within normal parameters. Monitor delivery times and adjust for real-time congestion."
        })

    return recs


# ─────────────────────────────────────────────
# MAP RENDERER (Pure HTML/CSS 2D Simulation)
# ─────────────────────────────────────────────

def render_map(results, truck_config, sim_running=False):
    """Renders a professional 2D supply chain map with complete highway network and convoy truck movement."""

    # Build animations for convoy-style truck movement following complete road network
    truck_anim = ""
    trucks_html = ""

    if sim_running:
        truck_anim = """
                /* --- Truck Animations: Each truck is always separate, follows main road, and rotates at turns --- */

                /* EC-1: Hub → Main road (right, face right) → Up on vertical main road (face up) → EC-1 */
                @keyframes truck-ec1-out {
                    0% { top:50%; left:50%; opacity:0; transform: translate(-50%,-50%) rotate(180deg); }
                    5% { opacity:1; }
                    45% { top:50%; left:5%; opacity:1; transform: translate(-50%,-50%) rotate(180deg); } /* right on main road */
                    50% { top:50%; left:5%; opacity:1; transform: translate(-50%,-50%) rotate(-90deg); } /* turn up */
                    100% { top:12%; left:5%; opacity:1; transform: translate(-50%,-50%) rotate(-90deg); }
                }

                /* EC-2: Hub → Main road (right, face right) → Up on vertical main road (face up) → EC-2 */
                @keyframes truck-ec2-out {
                    0% { top:50%; left:50%; opacity:0; transform: translate(-50%,-50%) rotate(0deg); }
                    5% { opacity:1; }
                    45% { top:50%; left:95%; opacity:1; transform: translate(-50%,-50%) rotate(0deg); }
                    50% { top:50%; left:95%; opacity:1; transform: translate(-50%,-50%) rotate(-90deg); }
                    100% { top:12%; left:95%; opacity:1; transform: translate(-50%,-50%) rotate(-90deg); }
                }

                /* EC-3: Hub → Main road (left, face left) → Down on vertical main road (face down) → EC-3 */
                @keyframes truck-ec3-out {
                    0% { top:50%; left:50%; opacity:0; transform: translate(-50%,-50%) rotate(180deg); }
                    5% { opacity:1; }
                    45% { top:50%; left:5%; opacity:1; transform: translate(-50%,-50%) rotate(180deg); }
                    50% { top:50%; left:5%; opacity:1; transform: translate(-50%,-50%) rotate(90deg); }
                    100% { top:85%; left:5%; opacity:1; transform: translate(-50%,-50%) rotate(90deg); }
                }

                /* EC-4: Hub → Main road (left, face left) → Down on vertical main road (face down) → EC-4 */
                @keyframes truck-ec4-out {
                    0% { top:50%; left:50%; opacity:0; transform: translate(-50%,-50%) rotate(0deg); }
                    5% { opacity:1; }
                    45% { top:50%; left:95%; opacity:1; transform: translate(-50%,-50%) rotate(0deg); }
                    50% { top:50%; left:95%; opacity:1; transform: translate(-50%,-50%) rotate(90deg); }
                    100% { top:88%; left:95%; opacity:1; transform: translate(-50%,-50%) rotate(90deg); }
                }

                .delivery-truck {
                    position: absolute;
                    width: 32px;
                    height: 20px;
                    z-index: 90;
                    filter: drop-shadow(0 0 6px rgba(0,0,0,0.9));
                    border-radius: 4px;
                }
                .delivery-truck::before {
                    content: '';
                    position: absolute;
                    width: 100%;
                    height: 100%;
                    background: currentColor;
                    border-radius: 4px;
                    opacity: 0.9;
                }
                .delivery-truck::after {
                    content: '';
                    position: absolute;
                    top: 3px;
                    left: 4px;
                    width: 12px;
                    height: 6px;
                    border: 2px solid rgba(255,255,255,0.5);
                    border-radius: 2px;
                }

                /* Each truck gets a unique delay so they never overlap or combine */
                .truck-ec1-1 { animation: truck-ec1-out 12s linear forwards; animation-delay: 0s; }
                .truck-ec1-2 { animation: truck-ec1-out 12s linear forwards; animation-delay: 1.2s; }
                .truck-ec1-3 { animation: truck-ec1-out 12s linear forwards; animation-delay: 2.4s; }
                .truck-ec1-4 { animation: truck-ec1-out 12s linear forwards; animation-delay: 3.6s; }
                .truck-ec1-5 { animation: truck-ec1-out 12s linear forwards; animation-delay: 4.8s; }
                .truck-ec1-6 { animation: truck-ec1-out 12s linear forwards; animation-delay: 6s; }

                .truck-ec2-1 { animation: truck-ec2-out 12s linear forwards; animation-delay: 0s; }
                .truck-ec2-2 { animation: truck-ec2-out 12s linear forwards; animation-delay: 1.2s; }
                .truck-ec2-3 { animation: truck-ec2-out 12s linear forwards; animation-delay: 2.4s; }
                .truck-ec2-4 { animation: truck-ec2-out 12s linear forwards; animation-delay: 3.6s; }
                .truck-ec2-5 { animation: truck-ec2-out 12s linear forwards; animation-delay: 4.8s; }
                .truck-ec2-6 { animation: truck-ec2-out 12s linear forwards; animation-delay: 6s; }

                .truck-ec3-1 { animation: truck-ec3-out 12s linear forwards; animation-delay: 0s; }
                .truck-ec3-2 { animation: truck-ec3-out 12s linear forwards; animation-delay: 1.2s; }
                .truck-ec3-3 { animation: truck-ec3-out 12s linear forwards; animation-delay: 2.4s; }
                .truck-ec3-4 { animation: truck-ec3-out 12s linear forwards; animation-delay: 3.6s; }
                .truck-ec3-5 { animation: truck-ec3-out 12s linear forwards; animation-delay: 4.8s; }
                .truck-ec3-6 { animation: truck-ec3-out 12s linear forwards; animation-delay: 6s; }

                .truck-ec4-1 { animation: truck-ec4-out 12s linear forwards; animation-delay: 0s; }
                .truck-ec4-2 { animation: truck-ec4-out 12s linear forwards; animation-delay: 1.2s; }
                .truck-ec4-3 { animation: truck-ec4-out 12s linear forwards; animation-delay: 2.4s; }
                .truck-ec4-4 { animation: truck-ec4-out 12s linear forwards; animation-delay: 3.6s; }
                .truck-ec4-5 { animation: truck-ec4-out 12s linear forwards; animation-delay: 4.8s; }
                .truck-ec4-6 { animation: truck-ec4-out 12s linear forwards; animation-delay: 6s; }
                """
        
        # Generate animated trucks for each center with convoy spacing
        trucks_list = []
        truck_classes = {
            "Evacuation Center-1": ["truck-ec1-1", "truck-ec1-2", "truck-ec1-3", "truck-ec1-4", "truck-ec1-5", "truck-ec1-6"],
            "Evacuation Center-2": ["truck-ec2-1", "truck-ec2-2", "truck-ec2-3", "truck-ec2-4", "truck-ec2-5", "truck-ec2-6"],
            "Evacuation Center-3": ["truck-ec3-1", "truck-ec3-2", "truck-ec3-3", "truck-ec3-4", "truck-ec3-5", "truck-ec3-6"],
            "Evacuation Center-4": ["truck-ec4-1", "truck-ec4-2", "truck-ec4-3", "truck-ec4-4", "truck-ec4-5", "truck-ec4-6"],
        }
        
        for ec_id in ["Evacuation Center-1", "Evacuation Center-2", "Evacuation Center-3", "Evacuation Center-4"]:
            n_trucks = truck_config.get(ec_id, 0)
            if n_trucks > 0:
                color = CENTERS[ec_id]["color"]
                classes = truck_classes[ec_id]
                
                for i in range(n_trucks):
                    if i < len(classes):
                        truck_class = classes[i]  # Sequential convoy positioning
                        trucks_list.append(f'<div class="delivery-truck {truck_class}" style="color:{color};"></div>')
        
        trucks_html = "".join(trucks_list)

    html = f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Rajdhani:wght@600;700&family=Share+Tech+Mono&display=swap');
    
    @keyframes road-dash {{ 0% {{ background-position: 0 0; }} 100% {{ background-position: 60px 0; }} }}
    @keyframes glow-pulse {{ 0%, 100% {{ opacity: 0.7; }} 50% {{ opacity: 1; }} }}
    
    .map-scene {{
        position: relative;
        width: 100%;
        height: 700px;
        background: linear-gradient(135deg, #0a0f1e 0%, #0d1526 50%, #070c18 100%);
        border-radius: 14px;
        border: 2px solid #2a5a8e;
        overflow: hidden;
        box-shadow: 
          0 0 50px rgba(74,158,255,0.15) inset,
          0 0 100px rgba(0,0,0,0.5);
    }}
    
    /* Terrain grid background - Sky view */
    .map-scene::before {{
        content:'';
        position:absolute;
        inset:0;
        background-image:
            linear-gradient(rgba(74,158,255,0.08) 1px, transparent 1px),
            linear-gradient(90deg, rgba(74,158,255,0.08) 1px, transparent 1px);
        background-size: 60px 60px;
        z-index:1;
        animation: glow-pulse 4s ease-in-out infinite;
    }}
    
    /* Connecting roads from HUB to each EC - Only vertical branches */
    /* Vertical branch to Evacuation Center-1 (Top-Left) */
    .road-up-left {{
        position: absolute;
        left: 4%;
        top: 15%;
        width: 60px;
        height: 35%;
        z-index: 4;
    }}
    .road-up-left::before {{
        content: '';
        position: absolute;
        left: 0;
        top: 0;
        right: 0;
        bottom: 0;
        background: linear-gradient(180deg, 
          transparent 0%, 
          rgba(26,58,92,0.7) 10%,
          rgba(26,74,124,0.8) 50%,
          rgba(26,58,92,0.7) 90%,
          transparent 100%);
    }}
    .road-up-left::after {{
        content: '';
        position: absolute;
        left: 50%;
        top: 0;
        width: 2px;
        height: 100%;
        background: repeating-linear-gradient(
          180deg,
          #ffd93d 0px,
          #ffd93d 30px,
          transparent 30px,
          transparent 60px);
        transform: translateX(-50%);
        animation: road-dash 20s linear infinite;
    }}
    
    /* Vertical branch to Evacuation Center-3 */
    .road-down-left {{
        position: absolute;
        left: 4%;
        top: 50%;
        width: 60px;
        height: 35%;
        z-index: 4;
    }}
    .road-down-left::before {{
        content: '';
        position: absolute;
        left: 0;
        top: 0;
        right: 0;
        bottom: 0;
        background: linear-gradient(180deg, 
          transparent 0%, 
          rgba(26,58,92,0.7) 10%,
          rgba(26,74,124,0.8) 50%,
          rgba(26,58,92,0.7) 90%,
          transparent 100%);
    }}
    .road-down-left::after {{
        content: '';
        position: absolute;
        left: 50%;
        top: 0;
        width: 2px;
        height: 100%;
        background: repeating-linear-gradient(
          180deg,
          #ffd93d 0px,
          #ffd93d 30px,
          transparent 30px,
          transparent 60px);
        transform: translateX(-50%);
        animation: road-dash 20s linear infinite;
    }}
    
    /* Vertical branch to Evacuation Center-2 */
    .road-up-right {{
        position: absolute;
        right: 4%;
        top: 15%;
        width: 60px;
        height: 35%;
        z-index: 4;
    }}
    .road-up-right::before {{
        content: '';
        position: absolute;
        left: 0;
        top: 0;
        right: 0;
        bottom: 0;
        background: linear-gradient(180deg, 
          transparent 0%, 
          rgba(26,58,92,0.7) 10%,
          rgba(26,74,124,0.8) 50%,
          rgba(26,58,92,0.7) 90%,
          transparent 100%);
    }}
    .road-up-right::after {{
        content: '';
        position: absolute;
        left: 50%;
        top: 0;
        width: 2px;
        height: 100%;
        background: repeating-linear-gradient(
          180deg,
          #ffd93d 0px,
          #ffd93d 30px,
          transparent 30px,
          transparent 60px);
        transform: translateX(-50%);
        animation: road-dash 20s linear infinite;
    }}
    
    /* Vertical branch to Evacuation Center-4 */
    .road-down-right {{
        position: absolute;
        right: 4%;
        top: 50%;
        width: 60px;
        height: 35%;
        z-index: 4;
    }}
    .road-down-right::before {{
        content: '';
        position: absolute;
        left: 0;
        top: 0;
        right: 0;
        bottom: 0;
        background: linear-gradient(180deg, 
          transparent 0%, 
          rgba(26,58,92,0.7) 10%,
          rgba(26,74,124,0.8) 50%,
          rgba(26,58,92,0.7) 90%,
          transparent 100%);
    }}
    .road-down-right::after {{
        content: '';
        position: absolute;
        left: 50%;
        top: 0;
        width: 2px;
        height: 100%;
        background: repeating-linear-gradient(
          180deg,
          #ffd93d 0px,
          #ffd93d 30px,
          transparent 30px,
          transparent 60px);
        transform: translateX(-50%);
        animation: road-dash 20s linear infinite;
    }}
    
    /* Main Horizontal Crossing Road (Evacuation Center-1/Evacuation Center-3 ← → Regional Relief Supply Center ← → Evacuation Center-2/Evacuation Center-4) */
    .road-crossing {{
        position: absolute;
        left: 8%;
        top: 50%;
        width: 84%;
        height: 60px;
        z-index: 3;
        transform: translateY(-50%);
    }}
    .road-crossing::before {{
        content: '';
        position: absolute;
        left: 0;
        top: 0;
        right: 0;
        bottom: 0;
        background: linear-gradient(90deg, 
          transparent 0%, 
          rgba(26,58,92,0.6) 10%,
          rgba(26,74,124,0.75) 50%,
          rgba(26,58,92,0.6) 90%,
          transparent 100%);
    }}
    .road-crossing::after {{
        content: '';
        position: absolute;
        left: 0;
        top: 50%;
        width: 100%;
        height: 2px;
        background: repeating-linear-gradient(
          90deg,
          #ff6b9d 0px,
          #ff6b9d 30px,
          transparent 30px,
          transparent 60px);
        transform: translateY(-50%);
        animation: road-dash 20s linear infinite reverse;
    }}
    
    /* Evacuation Centers */
    .evacuation-center {{
        position: absolute;
        width: 130px;
        padding: 12px;
        background: linear-gradient(135deg, rgba(13,30,53,0.95), rgba(8,22,40,0.95));
        border: 2px solid;
        border-radius: 12px;
        backdrop-filter: blur(8px);
        z-index: 80;
        text-align: center;
        transition: all 0.3s ease;
        box-shadow: 0 8px 30px rgba(0,0,0,0.5);
    }}
    .evacuation-center:hover {{
        transform: scale(1.08);
        box-shadow: 0 12px 40px rgba(0,0,0,0.7);
    }}
    .ec-tl {{ top: 6%; left: 2%; border-color: #4a9eff; }}
    .ec-tr {{ top: 6%; right: 2%; border-color: #22c55e; }}
    .ec-bl {{ bottom: 6%; left: 2%; border-color: #f59e0b; }}
    .ec-br {{ bottom: 6%; right: 2%; border-color: #ec4899; }}
    
    .ec-icon {{ font-size: 2rem; margin-bottom: 4px; }}
    .ec-name {{
        font-family: 'Rajdhani', sans-serif;
        font-size: 0.72rem;
        font-weight: 700;
        color: #e2f0ff;
        letter-spacing: 1px;
        text-transform: uppercase;
        margin-bottom: 6px;
    }}
    .ec-supply {{
        font-family: 'Share Tech Mono', monospace;
        font-size: 0.6rem;
        color: #aac4e0;
        text-align: left;
        margin: 3px 0;
        padding: 3px;
        background: rgba(10,18,32,0.5);
        border-radius: 3px;
    }}
    .ec-status {{
        font-family: 'Share Tech Mono', monospace;
        font-size: 0.58rem;
        margin-top: 6px;
        padding-top: 6px;
        border-top: 1px solid rgba(74,158,255,0.3);
        font-weight: bold;
        letter-spacing: 1px;
    }}
    
    /* Supply Hub */
    .supply-hub {{
        position: absolute;
        top: 50%;
        left: 50%;
        transform: translate(-50%, -50%);
        width: 140px;
        height: 160px;
        background: linear-gradient(135deg, #1a3a70, #0d1f45);
        border: 3px solid #4a9eff;
        border-radius: 14px;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        z-index: 100;
        box-shadow: 
          0 0 50px rgba(74,158,255,0.3),
          {'0 0 80px rgba(74,158,255,0.5) inset' if sim_running else '0 0 30px rgba(74,158,255,0.2) inset'};
        transition: all 0.4s ease;
    }}
    .hub-icon {{ font-size: 2rem; margin-bottom: 6px; }}
    .hub-label {{
        font-family: 'Rajdhani', sans-serif;
        font-size: 0.7rem;
        font-weight: 700;
        color: #e2f0ff;
        letter-spacing: 2px;
        text-transform: uppercase;
        line-height: 1.3;
        margin-bottom: 3px;
    }}
    .hub-location {{
        font-family: 'Share Tech Mono', monospace;
        font-size: 0.55rem;
        color: #4a9eff;
        letter-spacing: 1px;
        margin-bottom: 5px;
    }}
    .hub-status {{
        font-family: 'Share Tech Mono', monospace;
        font-size: 0.53rem;
        font-weight: bold;
        letter-spacing: 1px;
        color: {'#2dde98' if sim_running else '#7ab3ff'};
    }}
    
    {truck_anim}
    </style>

    <div class="map-scene">
      <!-- Grid background (already in ::before) -->
      
      <!-- Highway Network - Only roads connected to evacuation centers -->
      <div class="road-up-left"></div>
      <div class="road-down-left"></div>
      <div class="road-up-right"></div>
      <div class="road-down-right"></div>
      <div class="road-crossing"></div>

      <!-- Animated Trucks Following Roads -->
      {trucks_html}

      <!-- Regional Relief Supply Center -->
      <div class="supply-hub">
        <div class="hub-icon">🏭</div>
        <div class="hub-label">REGIONAL<br>RELIEF<br>SUPPLY<br>CENTER</div>
        <div class="hub-location">BUHANGIN</div>
        <div class="hub-status">{"▲ ACTIVE" if sim_running else "◆ READY"}</div>
      </div>

      <!-- Evacuation Centers -->
      <div class="evacuation-center ec-tl">
        <div class="ec-icon">🏫</div>
        <div class="ec-name">Evacuation Center-1</div>
        <div class="ec-supply">📦 {results['Evacuation Center-1']['mre_sent']}/150</div>
        <div class="ec-supply">💧 {results['Evacuation Center-1']['water_sent']}/150</div>
        <div class="ec-status" style="color: {'#2dde98' if 'Fulfilled' in results['Evacuation Center-1']['status'] else '#ffd93d' if 'Partial' in results['Evacuation Center-1']['status'] else '#ff5e5e'};">
          {results['Evacuation Center-1']['status']}
        </div>
      </div>

      <div class="evacuation-center ec-tr">
        <div class="ec-icon">🏟️</div>
        <div class="ec-name">Evacuation Center-2</div>
        <div class="ec-supply">📦 {results['Evacuation Center-2']['mre_sent']}/150</div>
        <div class="ec-supply">💧 {results['Evacuation Center-2']['water_sent']}/150</div>
        <div class="ec-status" style="color: {'#2dde98' if 'Fulfilled' in results['Evacuation Center-2']['status'] else '#ffd93d' if 'Partial' in results['Evacuation Center-2']['status'] else '#ff5e5e'};">
          {results['Evacuation Center-2']['status']}
        </div>
      </div>

      <div class="evacuation-center ec-bl">
        <div class="ec-icon">🏠</div>
        <div class="ec-name">Evacuation Center-3</div>
        <div class="ec-supply">📦 {results['Evacuation Center-3']['mre_sent']}/150</div>
        <div class="ec-supply">💧 {results['Evacuation Center-3']['water_sent']}/150</div>
        <div class="ec-status" style="color: {'#2dde98' if 'Fulfilled' in results['Evacuation Center-3']['status'] else '#ffd93d' if 'Partial' in results['Evacuation Center-3']['status'] else '#ff5e5e'};">
          {results['Evacuation Center-3']['status']}
        </div>
      </div>

      <div class="evacuation-center ec-br">
        <div class="ec-icon">⛺</div>
        <div class="ec-name">Evacuation Center-4</div>
        <div class="ec-supply">📦 {results['Evacuation Center-4']['mre_sent']}/150</div>
        <div class="ec-supply">💧 {results['Evacuation Center-4']['water_sent']}/150</div>
        <div class="ec-status" style="color: {'#2dde98' if 'Fulfilled' in results['Evacuation Center-4']['status'] else '#ffd93d' if 'Partial' in results['Evacuation Center-4']['status'] else '#ff5e5e'};">
          {results['Evacuation Center-4']['status']}
        </div>
      </div>
    </div>
    """
    return html


# ─────────────────────────────────────────────
# MAIN APP
# ─────────────────────────────────────────────

def main():
    # Title
    st.markdown('<div class="sim-title">🚛 Buhangin District Relief Simulation</div>', unsafe_allow_html=True)
    st.markdown('<div class="sim-subtitle">CSE10L · Modeling & Simulation · Food Supply Chain Emergency Response</div>', unsafe_allow_html=True)

    # ── SIDEBAR ──
    st.sidebar.markdown("### ⚙ DISPATCH CONTROL PANEL")
    st.sidebar.markdown("---")

    st.sidebar.markdown("**🚛 Trucks per Evacuation Center**")
    t1 = st.sidebar.slider("Evacuation Center-1 · West Buhangin",  0, 6, 1)
    t2 = st.sidebar.slider("Evacuation Center-2 · East Buhangin",  0, 6, 1)
    t3 = st.sidebar.slider("Evacuation Center-3 · South Buhangin", 0, 6, 1)
    t4 = st.sidebar.slider("Evacuation Center-4 · North Buhangin", 0, 6, 1)

    st.sidebar.markdown("---")
    st.sidebar.markdown("**📦 Vehicle Capacity**")
    cap_mre   = st.sidebar.slider("MRE Capacity (units/truck)",   50, 300, 150, 10)
    cap_water = st.sidebar.slider("Water Capacity (units/truck)", 50, 300, 150, 10)

    st.sidebar.markdown("---")
    st.sidebar.markdown("**🗺 Distribution Strategy**")
    priority_mode = st.sidebar.selectbox(
        "Priority Mode",
        ["Equal Distribution", "Nearest-First", "Highest-Need-First", "Proportional Load"],
    )

    st.sidebar.markdown("---")
    run_btn = st.sidebar.button("🚀 START SIMULATION", use_container_width=True)
    reset_btn = st.sidebar.button("🔄 RESET", use_container_width=True)
    st.sidebar.markdown("---")
    st.sidebar.markdown("**⏩ Fast Forward**")
    ff = st.sidebar.selectbox("Simulation Speed", ["0.25x", "0.5x", "1x", "2x", "4x"], index=2)
    FF_MAP = {"0.25x": 0.25, "0.5x": 0.5, "1x": 1.0, "2x": 2.0, "4x": 4.0}
    fast_forward = FF_MAP.get(ff, 1.0)

    # ── SESSION STATE ──
    if "sim_ran" not in st.session_state:
        st.session_state.sim_ran = False
    if reset_btn:
        st.session_state.sim_ran = False

    truck_config = {"Evacuation Center-1": t1, "Evacuation Center-2": t2, "Evacuation Center-3": t3, "Evacuation Center-4": t4}

    # ── IDLE STATE ──
    if not st.session_state.sim_ran:
        idle_results = {
            ec_id: {"trucks": 0, "mre_sent": 0, "water_sent": 0,
                    "mre_pct": 0.0, "water_pct": 0.0, "delivery_time": None, "status": "Standby", "bottleneck": False}
            for ec_id in CENTERS
        }
        st.markdown('<div class="map-wrapper">', unsafe_allow_html=True)
        st.markdown(render_map(idle_results, truck_config, sim_running=False), unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
        st.markdown("""
        <div class="info-box" style="margin-top:0.8rem;">
          ℹ Configure truck assignments and capacity in the sidebar, then click <b>START SIMULATION</b> to begin the relief dispatch.
        </div>
        """, unsafe_allow_html=True)

        if run_btn:
            st.session_state.sim_ran = True
            st.rerun()
        return

    # ── SIMULATION RUN ──
    if run_btn or st.session_state.sim_ran:
        st.session_state.sim_ran = True

        # Placeholders for live map and logs during time-based dispatch
        map_ph = st.empty()
        log_ph = st.empty()

        with st.spinner("Running simulation..."):
            results, summary = run_simulation(truck_config, cap_mre, cap_water, priority_mode, fast_forward=fast_forward, map_placeholder=map_ph, log_placeholder=log_ph)

        # MAP (final)
        st.markdown('<div class="map-wrapper">', unsafe_allow_html=True)
        st.markdown(render_map(results, truck_config, sim_running=True), unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # ── KPI METRICS ──
        st.markdown('<div class="section-header">📊 Performance Metrics</div>', unsafe_allow_html=True)

        m1, m2, m3, m4, m5, m6 = st.columns(6)

        def metric_card(label, value, unit=""):
            return f"""
            <div class="metric-card">
              <div class="metric-label">{label}</div>
              <div class="metric-value">{value}<span class="metric-unit">{unit}</span></div>
            </div>"""

        mre_color = "#2dde98" if summary["overall_mre_pct"] >= 100 else ("#ffd93d" if summary["overall_mre_pct"] >= 60 else "#ff5e5e")
        water_color = "#2dde98" if summary["overall_water_pct"] >= 100 else ("#ffd93d" if summary["overall_water_pct"] >= 60 else "#ff5e5e")

        with m1:
            st.markdown(f"""<div class="metric-card">
              <div class="metric-label">MRE Fulfillment</div>
              <div class="metric-value" style="color:{mre_color};">{summary['overall_mre_pct']}<span class="metric-unit">%</span></div>
            </div>""", unsafe_allow_html=True)
        with m2:
            st.markdown(f"""<div class="metric-card">
              <div class="metric-label">Water Fulfillment</div>
              <div class="metric-value" style="color:{water_color};">{summary['overall_water_pct']}<span class="metric-unit">%</span></div>
            </div>""", unsafe_allow_html=True)
        with m3:
            st.markdown(metric_card("Total MREs Sent", summary["total_mre_sent"], " units"), unsafe_allow_html=True)
        with m4:
            st.markdown(metric_card("Total Water Sent", summary["total_water_sent"], " units"), unsafe_allow_html=True)
        with m5:
            st.markdown(metric_card("Avg Delivery Time", summary["avg_delivery_time"], " min"), unsafe_allow_html=True)
        with m6:
            st.markdown(metric_card("Active Trucks", summary["total_trucks"], ""), unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # ── TWO COLUMNS: TABLE + LOGS ──
        col_left, col_right = st.columns([3, 2])

        with col_left:
            st.markdown('<div class="section-header">📋 Per-Center Distribution Report</div>', unsafe_allow_html=True)

            table_data = []
            for ec_id, r in results.items():
                ec = CENTERS[ec_id]
                status_badge = (
                    f'<span class="badge badge-green">{r["status"]}</span>' if "Fulfilled" in r["status"]
                    else f'<span class="badge badge-yellow">{r["status"]}</span>' if "Partial" in r["status"]
                    else f'<span class="badge badge-gray">{r["status"]}</span>'
                )
                table_data.append({
                    "Center": f"{ec['icon']} {ec_id}",
                    "Location": ec["location"],
                    "Trucks": r["trucks"],
                    "MRE Sent": f"{r['mre_sent']}/150",
                    "MRE %": r["mre_pct"],
                    "Water Sent": f"{r['water_sent']}/150",
                    "Water %": r["water_pct"],
                    "ETA (min)": r["delivery_time"] if r["delivery_time"] else "—",
                    "Status": r["status"],
                    "Route (km)": ROUTE_DISTANCES[ec_id],
                })

            df = pd.DataFrame(table_data)

            def style_row(row):
                if "Fulfilled" in str(row["Status"]):
                    color = "background-color: #0d2d1a; color: #e2f0ff;"
                elif "Partial" in str(row["Status"]):
                    color = "background-color: #2d2200; color: #e2f0ff;"
                elif "Waiting" in str(row["Status"]) or "Standby" in str(row["Status"]):
                    color = "background-color: #1a0a0a; color: #e2f0ff;"
                else:
                    color = "color: #e2f0ff;"
                return [color] * len(row)

            styled_df = df.style.apply(style_row, axis=1).set_properties(**{
                "font-family": "Share Tech Mono, monospace",
                "font-size": "12px",
            })
            st.dataframe(styled_df, use_container_width=True, hide_index=True)

            # Fulfillment bars
            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown('<div class="section-header">📈 Fulfillment Rate Visualization</div>', unsafe_allow_html=True)

            for ec_id, r in results.items():
                ec = CENTERS[ec_id]
                mre_w = r["mre_pct"]
                water_w = r["water_pct"]
                mre_c = "#2dde98" if mre_w >= 100 else ("#ffd93d" if mre_w >= 60 else "#ff5e5e")
                water_c = "#60b8ff" if water_w >= 100 else ("#ffd93d" if water_w >= 60 else "#ff5e5e")
                st.markdown(f"""
                <div style="margin-bottom:10px;">
                  <div style="font-family:'Rajdhani',sans-serif;font-weight:700;color:#c8d8f0;font-size:0.85rem;margin-bottom:2px;">
                    {ec['icon']} {ec_id} — {ec['location']}
                  </div>
                  <div style="font-family:'Share Tech Mono',monospace;font-size:0.63rem;color:#7ab3ff;">MRE</div>
                  <div class="progress-bar-bg">
                    <div class="progress-bar-fill" style="width:{min(mre_w,100)}%;background:{mre_c};">
                      <span class="progress-text">{mre_w}%</span>
                    </div>
                  </div>
                  <div style="font-family:'Share Tech Mono',monospace;font-size:0.63rem;color:#7ab3ff;margin-top:2px;">Water</div>
                  <div class="progress-bar-bg">
                    <div class="progress-bar-fill" style="width:{min(water_w,100)}%;background:{water_c};">
                      <span class="progress-text">{water_w}%</span>
                    </div>
                  </div>
                </div>
                """, unsafe_allow_html=True)

        with col_right:
            # Activity Log
            st.markdown('<div class="section-header">🖥 Simulation Log</div>', unsafe_allow_html=True)
            log_html = ""
            for (level, msg) in summary["logs"]:
                css_class = {"ok": "log-entry-ok", "warn": "log-entry-warn", "err": "log-entry-err"}.get(level, "log-entry-info")
                log_html += f'<div class="{css_class}">{msg}</div>'
            st.markdown(f'<div class="log-box">{log_html}</div>', unsafe_allow_html=True)

            # Bottleneck Analysis
            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown('<div class="section-header">⚠ Bottleneck Analysis</div>', unsafe_allow_html=True)
            if summary["bottlenecks"]:
                for bn in summary["bottlenecks"]:
                    ec = CENTERS[bn]
                    r = results[bn]
                    st.markdown(f"""
                    <div style="background:#1a0e0e;border-left:3px solid #ff5e5e;border-radius:0 8px 8px 0;padding:8px 12px;margin-bottom:8px;">
                      <div style="font-family:'Rajdhani',sans-serif;font-weight:700;color:#ff5e5e;">{ec['icon']} {bn} — {ec['location']}</div>
                      <div style="font-family:'Share Tech Mono',monospace;font-size:0.68rem;color:#ffaaaa;">
                        Trucks: {r['trucks']} | MRE: {r['mre_pct']}% | Water: {r['water_pct']}% | Route: {ROUTE_DISTANCES[bn]}km
                      </div>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.markdown("""
                <div style="background:#0d2d1a;border-left:3px solid #2dde98;border-radius:0 8px 8px 0;padding:8px 12px;">
                  <div style="font-family:'Rajdhani',sans-serif;font-weight:700;color:#2dde98;">✓ No Bottlenecks Detected</div>
                  <div style="font-family:'Share Tech Mono',monospace;font-size:0.68rem;color:#7aeebb;">All centers meet fulfillment threshold.</div>
                </div>
                """, unsafe_allow_html=True)

            # Route Summary
            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown('<div class="section-header">🗺 Route Summary</div>', unsafe_allow_html=True)
            for ec_id, dist in ROUTE_DISTANCES.items():
                ec = CENTERS[ec_id]
                r = results[ec_id]
                eta = r["delivery_time"] if r["delivery_time"] else "—"
                color = "#2dde98" if r["trucks"] > 0 else "#ff5e5e"
                st.markdown(f"""
                <div style="display:flex;justify-content:space-between;align-items:center;
                     padding:5px 0;border-bottom:1px solid #1e3a6e;font-family:'Share Tech Mono',monospace;font-size:0.68rem;color:#aac4e0;">
                  <span>{ec['icon']} {ec_id}</span>
                  <span style="color:#7ab3ff;">{dist} km</span>
                  <span style="color:{color};">{eta} min</span>
                  <span style="color:#4a9eff;">{r['trucks']} truck(s)</span>
                </div>
                """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # ── RECOMMENDATIONS ──
        st.markdown('<div class="section-header">💡 Recommendations & Analysis</div>', unsafe_allow_html=True)
        rec_cols = st.columns(len(summary["recommendations"]))
        for i, rec in enumerate(summary["recommendations"]):
            color_map = {
                "critical": ("#ff5e5e", "#2d0d0d", "#ff5e5e"),
                "warning":  ("#ffd93d", "#2e2500", "#ffd93d"),
                "info":     ("#4a9eff", "#0d1828", "#4a9eff"),
                "success":  ("#2dde98", "#0d2d1a", "#2dde98"),
            }
            tc, bg, border = color_map.get(rec["type"], ("#c8d8f0","#0d1828","#1e3a6e"))
            icon_map = {"critical": "🔴", "warning": "⚠️", "info": "ℹ️", "success": "✅"}
            with rec_cols[i]:
                st.markdown(f"""
                <div style="background:{bg};border:1px solid {border};border-radius:10px;
                     padding:14px 14px;height:100%;box-sizing:border-box;">
                  <div style="font-size:1.3rem;margin-bottom:6px;">{icon_map.get(rec['type'],'•')}</div>
                  <div style="font-family:'Rajdhani',sans-serif;font-weight:700;color:{tc};
                       font-size:0.8rem;text-transform:uppercase;letter-spacing:1px;margin-bottom:6px;">
                    {rec['type'].upper()}
                  </div>
                  <div style="font-family:'Share Tech Mono',monospace;font-size:0.68rem;color:#c8d8f0;line-height:1.5;">
                    {rec['msg']}
                  </div>
                </div>
                """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # ── SIMULATION SUMMARY TABLE ──
        st.markdown('<div class="section-header">📑 Simulation Summary</div>', unsafe_allow_html=True)
        summary_df = pd.DataFrame([
            {"Parameter": "Total Trucks Deployed", "Value": summary["total_trucks"]},
            {"Parameter": "Total MRE Units Sent", "Value": summary["total_mre_sent"]},
            {"Parameter": "Total Water Units Sent", "Value": summary["total_water_sent"]},
            {"Parameter": "Overall MRE Fulfillment Rate", "Value": f"{summary['overall_mre_pct']}%"},
            {"Parameter": "Overall Water Fulfillment Rate", "Value": f"{summary['overall_water_pct']}%"},
            {"Parameter": "Average Delivery Time", "Value": f"{summary['avg_delivery_time']} min"},
            {"Parameter": "Longest Delivery Time", "Value": f"{summary['max_delivery_time']} min"},
            {"Parameter": "Bottleneck Centers", "Value": ", ".join(summary["bottlenecks"]) if summary["bottlenecks"] else "None"},
            {"Parameter": "Distribution Strategy", "Value": priority_mode},
            {"Parameter": "MRE Capacity per Truck", "Value": f"{cap_mre} units"},
            {"Parameter": "Water Capacity per Truck", "Value": f"{cap_water} units"},
        ])
        st.dataframe(summary_df, use_container_width=True, hide_index=True)

        st.markdown("""
        <div style="font-family:'Share Tech Mono',monospace;font-size:0.62rem;color:#4a9eff;
             text-align:center;margin-top:1rem;letter-spacing:2px;opacity:0.6;">
          CSE10L · MODELING AND SIMULATION · BUHANGIN DISTRICT EMERGENCY FOOD SUPPLY CHAIN
        </div>
        """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()