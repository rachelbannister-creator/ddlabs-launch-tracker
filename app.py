"""
DDLabs Launch Tracker — Streamlit Dashboard
Run locally: streamlit run app.py
"""

import streamlit as st
import pandas as pd
import json
from datetime import date, timedelta, datetime

# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="DDLabs Launch Tracker",
    page_icon="🛩️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Custom CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* Pill badges */
.pill {
    display: inline-block; padding: 2px 10px; border-radius: 12px;
    font-size: 12px; font-weight: 600; white-space: nowrap;
}
.pill-blue   { background: #dbeafe; color: #1e40af; }
.pill-green  { background: #d1fae5; color: #065f46; }
.pill-red    { background: #fee2e2; color: #991b1b; }
.pill-yellow { background: #fef3c7; color: #92400e; }
.pill-gray   { background: #f3f4f6; color: #4b5563; }
.pill-purple { background: #ede9fe; color: #5b21b6; }
.pill-orange { background: #ffedd5; color: #9a3412; }
.pill-pink   { background: #fce7f3; color: #9d174d; }

/* KPI row */
.kpi-row { display: flex; gap: 12px; margin-bottom: 24px; }
.kpi-card {
    flex: 1; background: #f9fafb; border: 1px solid #e5e7eb;
    border-radius: 8px; padding: 16px;
}
.kpi-label { font-size: 11px; color: #6b7280; text-transform: uppercase; letter-spacing: 0.05em; font-weight: 600; }
.kpi-value { font-size: 28px; font-weight: 700; margin-top: 4px; color: #1c1f24; }
.kpi-value.red    { color: #dc2626; }
.kpi-value.blue   { color: #2563eb; }
.kpi-value.green  { color: #059669; }
.kpi-value.amber  { color: #d97706; }

/* Kanban */
.kanban-col {
    background: #f9fafb; border-radius: 8px; padding: 12px; min-height: 200px;
}
.kanban-col-header {
    font-size: 11px; text-transform: uppercase; letter-spacing: 0.05em;
    color: #6b7280; font-weight: 700; margin-bottom: 10px;
    display: flex; justify-content: space-between;
}
.kanban-card {
    background: white; border: 1px solid #e5e7eb; border-radius: 6px;
    padding: 10px; margin-bottom: 8px; font-size: 13px;
}
.kanban-card-meta { font-size: 11px; color: #6b7280; margin-top: 4px; }

/* Howto */
.howto-card {
    background: white; border: 1px solid #e5e7eb; border-radius: 8px;
    padding: 16px; margin-bottom: 12px;
}
.howto-label { font-size: 11px; color: #6b7280; text-transform: uppercase; letter-spacing: 0.04em; font-weight: 600; margin-bottom: 4px; margin-top: 12px; }

/* Info box */
.info-box {
    background: #eef2ff; border: 1px solid #c7d2fe; border-radius: 6px;
    padding: 10px 14px; font-size: 13px; color: #3730a3; margin-bottom: 16px;
}

/* Hide streamlit chrome */
#MainMenu { visibility: hidden; }
footer { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

# ── Seed data ──────────────────────────────────────────────────────────────────
SEED_PROJECTS = [
    {"name": "Mallard Pointe", "provider": "Wing", "city": "Charlotte, NC",
     "launch_date": "2026-06-03", "status": "In Progress", "confidence": "Medium",
     "launch_lead": "Rachel Bannister", "address": "9315 N. Tryon St",
     "notes": "Revised site plans submitted; awaiting plan reviewer response. Site setup target 5/18."},
    {"name": "Hulen Bend", "provider": "Wing", "city": "Fort Worth, TX",
     "launch_date": "2026-06-03", "status": "In Progress", "confidence": "Medium",
     "launch_lead": "Rachel Bannister", "address": "6080 S Hulen St",
     "notes": "Permit submitted; pending water department response. Site setup target 5/26."},
    {"name": "Concord Air Nest", "provider": "Air", "city": "Concord, CA",
     "launch_date": "2026-05-31", "status": "In Progress", "confidence": "High",
     "launch_lead": "Rachel Bannister", "address": "Behind Dunkin' Donuts",
     "notes": "First in-house nest; showcase site for v1 design. Containers ordered from WillScot. Battery safe blocked on Michelle's LiPo guidance."},
]

SEED_TASKS = [
    # Mallard Pointe
    {"task": "Scope deployment site",         "project": "Mallard Pointe", "swimlane": "Commercial Ops",      "dri": "Rachel Bannister", "days_before": 60, "status": "Done",        "waiting_on": "",                          "dod": "Site doc with photos, videos, Mx distance map shared",      "notes": "Completed during initial visit"},
    {"task": "Build target Mx list",           "project": "Mallard Pointe", "swimlane": "Commercial Ops",      "dri": "Rachel Bannister", "days_before": 30, "status": "Done",        "waiting_on": "Scope deployment site",     "dod": "Ranked Mx list in tracker",                                  "notes": ""},
    {"task": "Kick off Mx outreach",           "project": "Mallard Pointe", "swimlane": "Commercial Ops",      "dri": "Heather Allen",    "days_before": 30, "status": "In Progress", "waiting_on": "Build target Mx list",      "dod": "First Mx call held",                                         "notes": "Heather doing first wave this week"},
    {"task": "Order site supplies",            "project": "Mallard Pointe", "swimlane": "Commercial Ops",      "dri": "Rachel Bannister", "days_before": 30, "status": "In Progress", "waiting_on": "",                          "dod": "PO submitted; ETA confirmed",                                "notes": "Awaiting confirmation from supplier"},
    {"task": "Submit announcement email request","project":"Mallard Pointe","swimlane": "Marketing",           "dri": "Katie Hodgkinson", "days_before": 30, "status": "Not Started", "waiting_on": "",                          "dod": "Intake form filed in #project-rock-updates",                 "notes": ""},
    {"task": "Upload menu data",               "project": "Mallard Pointe", "swimlane": "Commercial Ops",      "dri": "Rachel Bannister", "days_before": 14, "status": "Not Started", "waiting_on": "Kick off Mx outreach",      "dod": "All target Mx menus uploaded; eligibility confirmed",         "notes": ""},
    {"task": "Test packing algorithm",         "project": "Mallard Pointe", "swimlane": "Software Engineering","dri": "Bin Chen",         "days_before": 14, "status": "Not Started", "waiting_on": "Upload menu data",          "dod": "5-sample test passed per Mx",                                "notes": ""},
    {"task": "Share DG with Wing",             "project": "Mallard Pointe", "swimlane": "Regulatory",          "dri": "Rachel Bannister", "days_before": 14, "status": "Not Started", "waiting_on": "",                          "dod": "DG list submitted; confirmation received",                   "notes": ""},
    {"task": "Place E2E test orders",          "project": "Mallard Pointe", "swimlane": "Commercial Ops",      "dri": "Rachel Bannister", "days_before": 7,  "status": "Not Started", "waiting_on": "Test packing algorithm",    "dod": "Successful test order; algo verified",                        "notes": ""},
    {"task": "Charge everything",              "project": "Mallard Pointe", "swimlane": "Commercial Ops",      "dri": "Rachel Bannister", "days_before": 1,  "status": "Not Started", "waiting_on": "",                          "dod": "All devices at 100%",                                        "notes": ""},
    {"task": "Capture launch-day photos",      "project": "Mallard Pointe", "swimlane": "Marketing",           "dri": "Rachel Bannister", "days_before": 0,  "status": "Not Started", "waiting_on": "",                          "dod": "Photos posted to #labs-drone-xfn",                           "notes": ""},
    # Hulen Bend
    {"task": "Scope deployment site",          "project": "Hulen Bend",     "swimlane": "Commercial Ops",      "dri": "Rachel Bannister", "days_before": 60, "status": "Done",        "waiting_on": "",                          "dod": "Site doc with photos and Mx distance map shared",            "notes": ""},
    {"task": "Build target Mx list",           "project": "Hulen Bend",     "swimlane": "Commercial Ops",      "dri": "Rachel Bannister", "days_before": 30, "status": "Done",        "waiting_on": "Scope deployment site",     "dod": "Ranked Mx list in tracker",                                  "notes": ""},
    {"task": "Kick off Mx outreach",           "project": "Hulen Bend",     "swimlane": "Commercial Ops",      "dri": "Heather Allen",    "days_before": 30, "status": "In Progress", "waiting_on": "Build target Mx list",      "dod": "First Mx call held",                                         "notes": ""},
    {"task": "AHJ water dept permit",          "project": "Hulen Bend",     "swimlane": "Regulatory",          "dri": "Wing",             "days_before": 30, "status": "Blocked",     "waiting_on": "",                          "dod": "Permit approved by Fort Worth water department",              "notes": "🚨 Water dept reviewing; blocks launch"},
    {"task": "Order site supplies",            "project": "Hulen Bend",     "swimlane": "Commercial Ops",      "dri": "Rachel Bannister", "days_before": 30, "status": "Not Started", "waiting_on": "",                          "dod": "PO submitted; ETA confirmed",                                "notes": ""},
    {"task": "Submit announcement email request","project":"Hulen Bend",    "swimlane": "Marketing",           "dri": "Katie Hodgkinson", "days_before": 30, "status": "Not Started", "waiting_on": "",                          "dod": "Intake form filed",                                          "notes": ""},
    {"task": "Upload menu data",               "project": "Hulen Bend",     "swimlane": "Commercial Ops",      "dri": "Rachel Bannister", "days_before": 14, "status": "Not Started", "waiting_on": "Kick off Mx outreach",      "dod": "All target Mx menus uploaded",                               "notes": ""},
    # Concord Air Nest
    {"task": "Decide on-site vs off-site drone storage","project":"Concord Air Nest","swimlane":"Commercial Ops","dri":"Rachel Bannister","days_before":30,"status":"Done",        "waiting_on":"",                           "dod":"Decision documented; team aligned",                            "notes":"Decided on-site; transport overhead too high"},
    {"task": "Order containers from WillScot", "project": "Concord Air Nest","swimlane": "Industrial Design",  "dri": "Rachel Bannister", "days_before": 14, "status": "In Progress", "waiting_on": "Decide on-site vs off-site drone storage","dod":"PO confirmed with WillScot",                            "notes": "Awaiting reply on door config + ceiling height"},
    {"task": "Power requirements mapping",     "project": "Concord Air Nest","swimlane": "Facilities",         "dri": "William Ryder",    "days_before": 14, "status": "In Progress", "waiting_on": "",                          "dod": "Load map for 3/6/12 drone scenarios complete",               "notes": ""},
    {"task": "Confirm LiPo capacity with Michelle","project":"Concord Air Nest","swimlane":"Regulatory",       "dri": "Rachel Bannister", "days_before": 14, "status": "Blocked",     "waiting_on": "",                          "dod": "Max safe LiPo storage capacity confirmed in writing",         "notes": "🚨 Waiting on Michelle; blocks safe order"},
    {"task": "Order Keystone 1903 battery safe","project":"Concord Air Nest","swimlane":"Commercial Ops",      "dri": "Rachel Bannister", "days_before": 14, "status": "Blocked",     "waiting_on": "Confirm LiPo capacity with Michelle","dod":"PO submitted; ETA confirmed",                           "notes": "3-4 wk lead time"},
    {"task": "Perimeter fence installation",   "project": "Concord Air Nest","swimlane": "Facilities",         "dri": "Brian Baksa",      "days_before": 21, "status": "Done",        "waiting_on": "",                          "dod": "Cedar wood fence + metal posts installed",                   "notes": "Complete"},
    {"task": "Sliding gate installation",      "project": "Concord Air Nest","swimlane": "Facilities",         "dri": "Brian Baksa",      "days_before": 7,  "status": "In Progress", "waiting_on": "Perimeter fence installation","dod":"Gate installed and operational",                             "notes": ""},
    {"task": "Decking / raised platform",      "project": "Concord Air Nest","swimlane": "Facilities",         "dri": "Brian Baksa",      "days_before": 7,  "status": "In Progress", "waiting_on": "Perimeter fence installation","dod":"Grate-style deck installed across landing area",             "notes": ""},
    {"task": "5G bonded networking install",   "project": "Concord Air Nest","swimlane": "Software Engineering","dri":"Ben Udkow",         "days_before": 3,  "status": "In Progress", "waiting_on": "",                          "dod": "Pepwave MAX BR1 Pro + BR2 Pro modems live",                  "notes": "Antenna testing at Bay Point this week"},
    {"task": "Pilot tablet UI delivery",       "project": "Concord Air Nest","swimlane": "Product Design",     "dri": "Kevin Chang",      "days_before": -5, "status": "In Progress", "waiting_on": "",                          "dod": "Tablet UI deployed and tested at nest",                      "notes": "ETA early June per Kevin"},
    {"task": "FAA waiver for site",            "project": "Concord Air Nest","swimlane": "Regulatory",         "dri": "Jim O'Sullivan",   "days_before": 3,  "status": "In Progress", "waiting_on": "",                          "dod": "Authorization received from FAA",                            "notes": ""},
    {"task": "Hire Flight Test Lead",          "project": "Concord Air Nest","swimlane": "Flight Ops",         "dri": "Hannah Ferrari",   "days_before": 0,  "status": "In Progress", "waiting_on": "",                          "dod": "Role filled with start date confirmed",                      "notes": "Replacement for Harjot; active recruiting"},
    {"task": "Order defib + first aid + PPE",  "project": "Concord Air Nest","swimlane": "Commercial Ops",     "dri": "Rachel Bannister", "days_before": 7,  "status": "Not Started", "waiting_on": "",                          "dod": "All safety equipment on site",                               "notes": ""},
    {"task": "Bay Point reference site visit", "project": "Concord Air Nest","swimlane": "Flight Ops",         "dri": "Rachel + Carl",    "days_before": 9,  "status": "In Progress", "waiting_on": "",                          "dod": "Walkthrough complete; photos + notes shared",                "notes": "Scheduled Thursday after Concord"},
    {"task": "Fence wrap design",              "project": "Concord Air Nest","swimlane": "Product Design",     "dri": "Steve + Matt D",   "days_before": 7,  "status": "In Progress", "waiting_on": "",                          "dod": "DD + Dunkin co-branded wrap installed",                      "notes": ""},
    {"task": "Pilot training on Concord ConOps","project":"Concord Air Nest","swimlane": "Flight Ops",         "dri": "Flight Test Lead (TBD)","days_before":-7,"status":"Not Started","waiting_on":"Hire Flight Test Lead",      "dod":"All pilots completed site-specific training",                 "notes": ""},
]

SEED_RISKS = [
    # Wing
    {"provider": "Wing", "risk": "AHJ permit delay (water/zoning)",    "likelihood": "Med",  "impact": "High", "mitigation": "Track AHJ status weekly; have backup launch date"},
    {"provider": "Wing", "risk": "Mx pulls out of silent launch",       "likelihood": "Med",  "impact": "High", "mitigation": "Tight comms control until 7d pre-launch; brief Heather on press windows"},
    {"provider": "Wing", "risk": "Menu coverage gaps on launch day",    "likelihood": "Med",  "impact": "Med",  "mitigation": "Validate menu at 14d AND 1d; flag new items"},
    {"provider": "Wing", "risk": "Runner shortage / no-show",           "likelihood": "Med",  "impact": "High", "mitigation": "Hire by 14d with buffer; backup contact list"},
    {"provider": "Wing", "risk": "Drone vertical not visible to Cx",    "likelihood": "Low",  "impact": "High", "mitigation": "Test at night with multiple devices before launch"},
    {"provider": "Wing", "risk": "Press leak before launch",            "likelihood": "Low",  "impact": "High", "mitigation": "Tight comms control; Heather briefs Mx on confidentiality"},
    # Air
    {"provider": "Air",  "risk": "Flight Test Lead not hired in time",  "likelihood": "High", "impact": "High", "mitigation": "Active recruiting; escalate to Hannah / Hamid Sani"},
    {"provider": "Air",  "risk": "AHJ permit slip (county-specific)",   "likelihood": "Med",  "impact": "High", "mitigation": "Track weekly; backup timeline; escalate via Compliance Lead"},
    {"provider": "Air",  "risk": "FAA / BVLOS regulatory delay",        "likelihood": "Med",  "impact": "High", "mitigation": "Decouple buildout from regulatory; can build but not fly"},
    {"provider": "Air",  "risk": "Power supply / generator sizing wrong","likelihood": "Med", "impact": "High", "mitigation": "Front-load load mapping (3/6/12 drone scenarios)"},
    {"provider": "Air",  "risk": "LiPo / fire incident at site",        "likelihood": "Low",  "impact": "High", "mitigation": "Strict SOPs; trained staff; fire-rated charging cabinet"},
    {"provider": "Air",  "risk": "Container delivery delay",            "likelihood": "Med",  "impact": "Med",  "mitigation": "Order with 2-week buffer; confirm vendor lead time at PO"},
]

SEED_TEMPLATES = [
    # Wing
    {"provider": "Wing", "task": "Scope deployment site",     "swimlane": "Commercial Ops",      "dri_role": "Launch Lead",      "days_before": 60, "dod": "Site doc with photos and Mx distance map shared"},
    {"provider": "Wing", "task": "Build target Mx list",       "swimlane": "Commercial Ops",      "dri_role": "Launch Lead",      "days_before": 30, "dod": "Ranked Mx list in tracker"},
    {"provider": "Wing", "task": "Kick off Mx outreach",       "swimlane": "Commercial Ops",      "dri_role": "Mx Outreach Lead", "days_before": 30, "dod": "First Mx call held"},
    {"provider": "Wing", "task": "Order site supplies",        "swimlane": "Commercial Ops",      "dri_role": "Launch Lead",      "days_before": 30, "dod": "PO submitted; ETA confirmed"},
    {"provider": "Wing", "task": "Submit marketing intake",    "swimlane": "Marketing",           "dri_role": "Marketing Lead",   "days_before": 30, "dod": "Intake form filed in #project-rock-updates"},
    {"provider": "Wing", "task": "Upload menu data",           "swimlane": "Commercial Ops",      "dri_role": "Launch Lead",      "days_before": 14, "dod": "All target Mx menus uploaded; eligibility confirmed"},
    {"provider": "Wing", "task": "Test packing algorithm",     "swimlane": "Software Engineering","dri_role": "Data Lead",        "days_before": 14, "dod": "5-sample test passed per Mx"},
    {"provider": "Wing", "task": "Share DG with Wing",         "swimlane": "Regulatory",          "dri_role": "Launch Lead",      "days_before": 14, "dod": "DG list submitted; confirmation received"},
    {"provider": "Wing", "task": "Place E2E test orders",      "swimlane": "Commercial Ops",      "dri_role": "Launch Lead",      "days_before": 7,  "dod": "Successful test order; algo verified"},
    {"provider": "Wing", "task": "Charge everything",          "swimlane": "Commercial Ops",      "dri_role": "Launch Lead",      "days_before": 1,  "dod": "All devices at 100%"},
    {"provider": "Wing", "task": "Capture launch-day photos",  "swimlane": "Marketing",           "dri_role": "Launch Lead",      "days_before": 0,  "dod": "Photos posted to #labs-drone-xfn"},
    {"provider": "Wing", "task": "Set up launch retro",        "swimlane": "Commercial Ops",      "dri_role": "Launch Lead",      "days_before": -7, "dod": "Retro held within 14 days"},
    # Air
    {"provider": "Air",  "task": "Site scoping + design review",        "swimlane": "Industrial Design",  "dri_role": "Launch Lead",       "days_before": 60, "dod": "Render approved; lease secured"},
    {"provider": "Air",  "task": "Order containers (pilot + storage)",  "swimlane": "Industrial Design",  "dri_role": "Launch Lead",       "days_before": 30, "dod": "PO confirmed with vendor"},
    {"provider": "Air",  "task": "Power requirements mapping",          "swimlane": "Facilities",         "dri_role": "Facilities Lead",   "days_before": 30, "dod": "Load map for 3/6/12 drone scenarios"},
    {"provider": "Air",  "task": "Generator order + delivery",          "swimlane": "Facilities",         "dri_role": "Facilities Lead",   "days_before": 21, "dod": "Generator on-site, fueled"},
    {"provider": "Air",  "task": "Confirm LiPo capacity",               "swimlane": "Regulatory",         "dri_role": "Compliance Lead",   "days_before": 30, "dod": "Safe capacity confirmed in writing"},
    {"provider": "Air",  "task": "Order Keystone battery safe",         "swimlane": "Commercial Ops",     "dri_role": "Launch Lead",       "days_before": 28, "dod": "PO submitted (3-4 wk lead time)"},
    {"provider": "Air",  "task": "Perimeter fence + gate",              "swimlane": "Facilities",         "dri_role": "Facilities Lead",   "days_before": 21, "dod": "Installed + inspected"},
    {"provider": "Air",  "task": "Landing pads + fiducials",            "swimlane": "Facilities",         "dri_role": "Facilities Lead",   "days_before": 14, "dod": "3 pads installed; tags calibrated"},
    {"provider": "Air",  "task": "5G networking install",               "swimlane": "Software Engineering","dri_role": "Networking Lead",   "days_before": 10, "dod": "Pepwave modems live"},
    {"provider": "Air",  "task": "Pilot tablet UI delivery",            "swimlane": "Product Design",     "dri_role": "Tablet UI Lead",    "days_before": -5, "dod": "Tablet UI deployed and tested"},
    {"provider": "Air",  "task": "Fence wraps + signage",               "swimlane": "Product Design",     "dri_role": "Design Lead",       "days_before": 7,  "dod": "Branding installed"},
    {"provider": "Air",  "task": "FAA waiver for site",                 "swimlane": "Regulatory",         "dri_role": "Compliance Lead",   "days_before": 14, "dod": "Authorization received"},
    {"provider": "Air",  "task": "Hire/assign Flight Test Lead",        "swimlane": "Flight Ops",         "dri_role": "Manager",           "days_before": 30, "dod": "Role filled"},
    {"provider": "Air",  "task": "End-to-end test flights",             "swimlane": "Flight Ops",         "dri_role": "Flight Test Lead",  "days_before": 3,  "dod": "Successful test flights logged"},
    {"provider": "Air",  "task": "Executive walkthrough",               "swimlane": "Commercial Ops",     "dri_role": "Launch Lead",       "days_before": -3, "dod": "Demo completed for leadership"},
]

SEED_HOWTO = [
    {"provider": "Wing", "task": "Scope deployment site", "swimlane": "Commercial Ops", "dri": "Launch Lead", "days_before": 60,
     "overview": "Visit the site (or do a thorough remote walk via Google Street View + Maps), document the layout, and measure key distances to inform planning.",
     "steps": ["Drive to the site (or schedule a virtual visit with Wing's site lead).", "Photograph the nest location, ingress/egress, surrounding businesses.", "Record GPS coordinates for the nest pad.", "Measure Mx-to-nest distance for each target Mx in the geofence.", "Note any local hazards (busy intersections, schools, noise constraints).", "Drop everything in a site doc and share to #drone-workflows-[site]."],
     "dod": "Site doc with photos, videos, Mx distance map shared with team."},
    {"provider": "Wing", "task": "Kick off Mx outreach", "swimlane": "Commercial Ops", "dri": "Mx Outreach Lead", "days_before": 30,
     "overview": "Begin contacting target merchants to brief them on drone operations and align on silent-launch eligibility.",
     "steps": ["Pull the target Mx list (output from 'Build target Mx list').", "Coordinate with Heather Allen on outreach order and timing.", "Email each Mx contact with the standard silent-launch briefing.", "Set up a 15-min intro call for tier-1 Mx.", "Capture each Mx's status (interested / not now / no) in tracker notes.", "Flag any Mx that opts out so menu upload doesn't include them."],
     "dod": "First Mx call held; each Mx has a status logged in tracker."},
    {"provider": "Wing", "task": "Share DG with Wing", "swimlane": "Regulatory", "dri": "Launch Lead", "days_before": 14,
     "overview": "Submit a list of dangerous goods (DG) restrictions to Wing so they can configure the site's eligibility filters.",
     "steps": ["Open the Wing Partner Dangerous Goods SOP doc.", "Pull the DG-ineligible items list for each merchant on your target list.", "Combine into Wing-required format (CSV with Mx ID + items).", "Post in #dd-wing-drone-ops: 'DG submission for [site name]'.", "Wait for Wing's confirmation reply (usually same day).", "Update task to Done once Wing confirms."],
     "dod": "DG list submitted to Wing in #dd-wing-drone-ops with confirmation received."},
    {"provider": "Wing", "task": "Place E2E test orders", "swimlane": "Commercial Ops", "dri": "Launch Lead", "days_before": 7,
     "overview": "Validate the full order flow end-to-end before going live to real customers.",
     "steps": ["Open the consumer DD app from a phone in the site's geofence.", "Verify the drone vertical is visible and the drone option appears at checkout.", "Place a real test order from each active Mx (small order, 1-2 items).", "Confirm the order appears in the loader app and runner workflow.", "Watch the order go from pickup → loaded → flown → delivered.", "Log any issues in #drone-workflows-[site]."],
     "dod": "At least 1 successful E2E test order per Mx; all issues resolved."},
    {"provider": "Air", "task": "Order containers (pilot + storage)", "swimlane": "Industrial Design", "dri": "Launch Lead", "days_before": 30,
     "overview": "Purchase the modular containers that will house the pilot station and drone storage on-site.",
     "steps": ["Confirm container vendor (WillScot is the current standard).", "Reach out to WillScot rep with the base spec (20×8 Security Office Open Bay).", "Specify mods: pilot has 2 windows + auto-lock + pin pad; storage has NO windows + auto-lock + pin pad + oversized door (1.8m × 0.7m × 2.1m).", "Confirm HVAC and 125A panel on both.", "Request quote with line-itemed mods and earliest delivery date.", "Get sign-off from Hannah on cost; submit PO."],
     "dod": "PO confirmed with WillScot; delivery date logged."},
    {"provider": "Air", "task": "Confirm LiPo capacity", "swimlane": "Regulatory", "dri": "Compliance Lead", "days_before": 30,
     "overview": "Get written confirmation of the maximum safe number of fully-charged LiPo batteries that can be stored together in a single safe.",
     "steps": ["Ping Michelle (DDLabs Compliance) with the proposed setup: Keystone 1903 safe, X fully-charged LiPo batteries.", "Share Carl Adams's battery spec sheet for reference.", "Ask Michelle for the max safe storage number per fire-code interpretation.", "Document her answer in project notes + risk register.", "If her cap is lower than your expected fleet → trigger a second-safe discussion."],
     "dod": "Max safe LiPo storage capacity confirmed in writing from compliance."},
    {"provider": "Air", "task": "Power requirements mapping", "swimlane": "Facilities", "dri": "Facilities Lead", "days_before": 30,
     "overview": "Model the site's electrical load across 3/6/12 drone scenarios so the generator can be sized correctly.",
     "steps": ["List every powered item: HVAC × 2 containers, 18 chargers, battery safe ventilation, WiFi/5G gear, monitors, lighting, cameras.", "Estimate continuous and peak draw for each (use vendor specs).", "Sum for 3-drone, 6-drone, and 12-drone scenarios.", "Add 25% headroom to peak.", "Spec the generator: kW continuous + peak + fuel runtime.", "Share with Brian Baksa for procurement."],
     "dod": "Load map document with 3 scenarios; generator spec recommendation shared."},
    {"provider": "Air", "task": "End-to-end test flights", "swimlane": "Flight Ops", "dri": "Flight Test Lead", "days_before": 3,
     "overview": "Run real flights from the new nest to validate every system before go-live.",
     "steps": ["Pre-flight: confirm weather is within go/no-go thresholds.", "Run takeoff + landing on each of the 3 pads (verify fiducial-based precision landing).", "Fly a full mission to a test DZ at typical delivery range.", "Test failsafes: simulated comms loss, low battery, weather degradation.", "Log all results in the Flight Ops dashboard.", "Debrief with the team and resolve any anomalies before launch."],
     "dod": "All test flights completed successfully; failsafes verified; debrief documented."},
]

# ── Session state init ─────────────────────────────────────────────────────────
def init_state():
    if "projects" not in st.session_state:
        st.session_state.projects = [p.copy() for p in SEED_PROJECTS]
    if "tasks" not in st.session_state:
        st.session_state.tasks = [t.copy() for t in SEED_TASKS]
    if "risks" not in st.session_state:
        st.session_state.risks = [r.copy() for r in SEED_RISKS]
    if "selected_project" not in st.session_state:
        st.session_state.selected_project = None

init_state()

# ── Helper functions ───────────────────────────────────────────────────────────
def get_launch_date(project_name: str):
    p = next((x for x in st.session_state.projects if x["name"] == project_name), None)
    if p and p.get("launch_date"):
        return date.fromisoformat(p["launch_date"])
    return None

def get_due_date(project_name: str, days_before: int):
    ld = get_launch_date(project_name)
    if ld:
        return ld - timedelta(days=days_before)
    return None

def health_for_project(project_name: str):
    tasks = [t for t in st.session_state.tasks if t["project"] == project_name]
    today = date.today()
    for t in tasks:
        if t["status"] not in ("Done",):
            due = get_due_date(project_name, t["days_before"])
            if due and due < today:
                return "🔴 At Risk"
    for t in tasks:
        if t["status"] == "Not Started":
            due = get_due_date(project_name, t["days_before"])
            if due and due <= today + timedelta(days=7):
                return "🟡 Watch"
    return "🟢 On Track"

def progress_for_project(project_name: str):
    tasks = [t for t in st.session_state.tasks if t["project"] == project_name]
    if not tasks:
        return 0
    return round(sum(1 for t in tasks if t["status"] == "Done") / len(tasks) * 100)

def open_tasks_for_project(project_name: str):
    return sum(1 for t in st.session_state.tasks
               if t["project"] == project_name and t["status"] != "Done")

STATUS_COLORS = {
    "Done": "pill-green", "In Progress": "pill-blue",
    "Blocked": "pill-red", "Not Started": "pill-gray",
}
SWIM_COLORS = {
    "Commercial Ops": "pill-blue", "Flight Ops": "pill-purple",
    "Facilities": "pill-orange", "Software Engineering": "pill-gray",
    "Product Design": "pill-pink", "Industrial Design": "pill-yellow",
    "Marketing": "pill-green", "Regulatory": "pill-red",
}
CONFIDENCE_COLORS = {"High": "pill-green", "Medium": "pill-yellow", "Low": "pill-red"}
LIKELIHOOD_COLORS = {"High": "pill-red", "Med": "pill-yellow", "Low": "pill-gray"}

def pill(text, css_class):
    return f'<span class="pill {css_class}">{text}</span>'

def status_pill(s):    return pill(s, STATUS_COLORS.get(s, "pill-gray"))
def swim_pill(s):      return pill(s, SWIM_COLORS.get(s, "pill-gray"))
def provider_pill(p):  return pill(f"🛸 {p}" if p == "Wing" else f"🛩️ {p}", "pill-purple" if p == "Wing" else "pill-orange")
def conf_pill(c):      return pill(c, CONFIDENCE_COLORS.get(c, "pill-gray"))
def lh_pill(l):        return pill(l, LIKELIHOOD_COLORS.get(l, "pill-gray"))

def days_label(d):
    if d == 0:   return "Launch day"
    if d < 0:    return f"{abs(d)}d after"
    return f"{d}d before"

# ── Serialize / deserialize for data editor ───────────────────────────────────
def tasks_to_df(project_filter=None) -> pd.DataFrame:
    tasks = st.session_state.tasks
    if project_filter:
        tasks = [t for t in tasks if t["project"] == project_filter]
    rows = []
    for t in tasks:
        due = get_due_date(t["project"], t["days_before"])
        rows.append({
            "Task":             t["task"],
            "Project":          t["project"],
            "Swimlane":         t["swimlane"],
            "DRI":              t["dri"],
            "Days Before":      days_label(t["days_before"]),
            "Due Date":         due.isoformat() if due else "—",
            "Status":           t["status"],
            "Waiting On":       t["waiting_on"] or "—",
            "Notes":            t["notes"],
        })
    return pd.DataFrame(rows)

def save_edited_tasks(edited_df: pd.DataFrame, project_filter=None):
    """Write edited Status + Notes back to session_state."""
    source = st.session_state.tasks
    if project_filter:
        source = [t for t in source if t["project"] == project_filter]
    for i, row in edited_df.iterrows():
        if i < len(source):
            source[i]["status"] = row["Status"]
            source[i]["notes"]  = row["Notes"] if row["Notes"] != "—" else ""

# ── Header ────────────────────────────────────────────────────────────────────
col_title, col_save = st.columns([6, 1])
with col_title:
    st.markdown("## 🛩️ DDLabs Launch Tracker")
    st.caption("Wing + DDLabs Air launches · Owned by Rachel Bannister")
with col_save:
    # Download data as JSON backup
    backup = {
        "projects": st.session_state.projects,
        "tasks":    st.session_state.tasks,
        "risks":    st.session_state.risks,
    }
    st.download_button(
        "⬇ Export data",
        data=json.dumps(backup, indent=2),
        file_name=f"ddlabs_tracker_{date.today()}.json",
        mime="application/json",
        help="Download your current data as a JSON backup",
    )

st.divider()

# ── Tabs ──────────────────────────────────────────────────────────────────────
tab_portfolio, tab_tasks, tab_kanban, tab_templates, tab_howto, tab_new = st.tabs(
    ["📊 Portfolio", "✅ All Tasks", "🗂️ Kanban", "📚 Templates", "📖 How To", "➕ New Project"]
)

# ══════════════════════════════════════════════════════════════════════════════
# TAB 1: PORTFOLIO
# ══════════════════════════════════════════════════════════════════════════════
with tab_portfolio:
    tasks_all = st.session_state.tasks

    # KPI tiles
    n_active    = sum(1 for p in st.session_state.projects if p["status"] == "In Progress")
    n_blocked   = sum(1 for t in tasks_all if t["status"] == "Blocked")
    n_progress  = sum(1 for t in tasks_all if t["status"] == "In Progress")
    n_done      = sum(1 for t in tasks_all if t["status"] == "Done")
    today = date.today()
    n_overdue   = sum(1 for t in tasks_all
                      if t["status"] not in ("Done",)
                      and (get_due_date(t["project"], t["days_before"]) or today + timedelta(1)) < today)

    kpi_html = f"""
    <div class="kpi-row">
      <div class="kpi-card"><div class="kpi-label">Active Projects</div><div class="kpi-value">{n_active}</div></div>
      <div class="kpi-card"><div class="kpi-label">Overdue Tasks</div><div class="kpi-value red">{n_overdue}</div></div>
      <div class="kpi-card"><div class="kpi-label">In Progress</div><div class="kpi-value blue">{n_progress}</div></div>
      <div class="kpi-card"><div class="kpi-label">Blocked</div><div class="kpi-value red">{n_blocked}</div></div>
      <div class="kpi-card"><div class="kpi-label">Done</div><div class="kpi-value green">{n_done}</div></div>
    </div>
    """
    st.markdown(kpi_html, unsafe_allow_html=True)

    # Projects table
    st.markdown("**Projects** — click a project name to drill down")
    proj_rows = []
    for p in st.session_state.projects:
        h = health_for_project(p["name"])
        pct = progress_for_project(p["name"])
        open_n = open_tasks_for_project(p["name"])
        proj_rows.append({
            "Name":        p["name"],
            "Provider":    p["provider"],
            "City":        p["city"],
            "Launch Date": p["launch_date"],
            "Status":      p["status"],
            "Confidence":  p["confidence"],
            "Health":      h,
            "Progress %":  pct,
            "Open Tasks":  open_n,
        })
    proj_df = pd.DataFrame(proj_rows)
    st.dataframe(proj_df, use_container_width=True, hide_index=True,
                 column_config={
                     "Progress %": st.column_config.ProgressColumn("Progress", min_value=0, max_value=100),
                 })

    # Per-project drill-down
    st.markdown("---")
    project_names = [p["name"] for p in st.session_state.projects]
    selected = st.selectbox("🔍 Drill into project:", ["— select —"] + project_names, key="portfolio_drill")

    if selected and selected != "— select —":
        p = next(x for x in st.session_state.projects if x["name"] == selected)
        h = health_for_project(p["name"])
        pct = progress_for_project(p["name"])

        # Project metadata grid
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Launch Date", p["launch_date"])
        c2.metric("Status", p["status"])
        c3.metric("Confidence", p["confidence"])
        c4.metric("Health", h)
        c1b, c2b, c3b, c4b = st.columns(4)
        c1b.metric("City", p["city"])
        c2b.metric("Address", p["address"])
        c3b.metric("Launch Lead", p["launch_lead"])
        c4b.metric("Progress", f"{pct}%")

        if p["notes"]:
            st.info(p["notes"])

        # Tasks for this project (editable)
        st.markdown(f"**📋 Tasks — {selected}**")
        proj_tasks = [t for t in st.session_state.tasks if t["project"] == selected]
        proj_tasks_sorted = sorted(proj_tasks, key=lambda t: t["days_before"], reverse=True)

        edit_df = pd.DataFrame([{
            "Task":        t["task"],
            "Swimlane":    t["swimlane"],
            "DRI":         t["dri"],
            "Due Date":    (get_due_date(t["project"], t["days_before"]) or "—"),
            "Status":      t["status"],
            "Waiting On":  t["waiting_on"] or "—",
            "Notes":       t["notes"],
        } for t in proj_tasks_sorted])

        edited = st.data_editor(
            edit_df, use_container_width=True, hide_index=True, key=f"edit_{selected}",
            column_config={
                "Status": st.column_config.SelectboxColumn(
                    options=["Not Started", "In Progress", "Blocked", "Done"], required=True),
                "Due Date": st.column_config.DateColumn(format="MMM D, YYYY"),
                "Task":       st.column_config.TextColumn(disabled=True),
                "Swimlane":   st.column_config.TextColumn(disabled=True),
                "DRI":        st.column_config.TextColumn(disabled=True),
                "Waiting On": st.column_config.TextColumn(disabled=True),
            }
        )

        if st.button("💾 Save task changes", key=f"save_{selected}"):
            for i, row in edited.iterrows():
                if i < len(proj_tasks_sorted):
                    # find in full task list and update
                    orig = proj_tasks_sorted[i]
                    for t in st.session_state.tasks:
                        if t["task"] == orig["task"] and t["project"] == orig["project"]:
                            t["status"] = row["Status"]
                            t["notes"]  = row["Notes"] if row["Notes"] != "—" else ""
            st.success("Changes saved!")
            st.rerun()

        # Risks for this project
        st.markdown(f"**⚠️ Risks — {p['provider']} launches**")
        provider_risks = [r for r in st.session_state.risks if r["provider"] == p["provider"]]
        for r in provider_risks:
            with st.container():
                rc1, rc2 = st.columns([3, 1])
                with rc1:
                    st.markdown(f"**{r['risk']}**")
                    st.caption(f"Mitigation: {r['mitigation']}")
                with rc2:
                    st.markdown(
                        f"Likelihood: {lh_pill(r['likelihood'])}  Impact: {lh_pill(r['impact'])}",
                        unsafe_allow_html=True
                    )
                st.divider()

# ══════════════════════════════════════════════════════════════════════════════
# TAB 2: ALL TASKS
# ══════════════════════════════════════════════════════════════════════════════
with tab_tasks:
    st.markdown("**All Tasks** — filter, then edit Status and Notes inline")

    col_f1, col_f2, col_f3 = st.columns([2, 2, 1])
    with col_f1:
        filter_project = st.selectbox("Project", ["All"] + [p["name"] for p in st.session_state.projects])
    with col_f2:
        filter_status  = st.selectbox("Status", ["All", "Not Started", "In Progress", "Blocked", "Done"])
    with col_f3:
        filter_swim    = st.selectbox("Swimlane", ["All"] + sorted({t["swimlane"] for t in st.session_state.tasks}))

    filtered = st.session_state.tasks
    if filter_project != "All": filtered = [t for t in filtered if t["project"] == filter_project]
    if filter_status  != "All": filtered = [t for t in filtered if t["status"]  == filter_status]
    if filter_swim    != "All": filtered = [t for t in filtered if t["swimlane"] == filter_swim]

    edit_rows = []
    for t in filtered:
        due = get_due_date(t["project"], t["days_before"])
        edit_rows.append({
            "Task":      t["task"],
            "Project":   t["project"],
            "Swimlane":  t["swimlane"],
            "DRI":       t["dri"],
            "Due Date":  due,
            "Status":    t["status"],
            "Notes":     t["notes"],
        })

    all_tasks_df = pd.DataFrame(edit_rows) if edit_rows else pd.DataFrame(
        columns=["Task", "Project", "Swimlane", "DRI", "Due Date", "Status", "Notes"])

    edited_all = st.data_editor(
        all_tasks_df, use_container_width=True, hide_index=True, key="all_tasks_editor",
        column_config={
            "Status": st.column_config.SelectboxColumn(
                options=["Not Started", "In Progress", "Blocked", "Done"], required=True),
            "Due Date":  st.column_config.DateColumn(format="MMM D, YYYY"),
            "Task":      st.column_config.TextColumn(disabled=True),
            "Project":   st.column_config.TextColumn(disabled=True),
            "Swimlane":  st.column_config.TextColumn(disabled=True),
            "DRI":       st.column_config.TextColumn(disabled=True),
        }
    )

    if st.button("💾 Save changes", key="save_all_tasks"):
        for i, row in edited_all.iterrows():
            if i < len(filtered):
                orig = filtered[i]
                for t in st.session_state.tasks:
                    if t["task"] == orig["task"] and t["project"] == orig["project"]:
                        t["status"] = row["Status"]
                        t["notes"]  = row["Notes"] if pd.notna(row["Notes"]) else ""
        st.success(f"Saved {len(edited_all)} tasks!")
        st.rerun()

# ══════════════════════════════════════════════════════════════════════════════
# TAB 3: KANBAN
# ══════════════════════════════════════════════════════════════════════════════
with tab_kanban:
    st.markdown("**Kanban — Tasks by Status**")
    col_k1, col_k2, col_k3, col_k4 = st.columns(4)
    statuses = [("Not Started", col_k1), ("In Progress", col_k2), ("Blocked", col_k3), ("Done", col_k4)]

    for status_name, col in statuses:
        bucket = [t for t in st.session_state.tasks if t["status"] == status_name]
        with col:
            st.markdown(f"**{status_name}** · {len(bucket)}")
            for t in bucket:
                due = get_due_date(t["project"], t["days_before"])
                due_str = due.strftime("%b %-d") if due else "—"
                card_html = f"""
                <div class="kanban-card">
                  <div>{t['task']}</div>
                  <div class="kanban-card-meta">
                    {t['project']} · {t['swimlane']}<br>due {due_str}
                  </div>
                </div>"""
                st.markdown(card_html, unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# TAB 4: TEMPLATES
# ══════════════════════════════════════════════════════════════════════════════
with tab_templates:
    st.markdown(
        '<div class="info-box"><strong>Master playbook.</strong> These template tasks auto-copy into new projects when you click "Create Project".</div>',
        unsafe_allow_html=True
    )
    t_wing, t_air = st.tabs(["🛸 Wing Template", "🛩️ Air Template"])

    for tab_t, provider in [(t_wing, "Wing"), (t_air, "Air")]:
        with tab_t:
            tmpl = [x for x in SEED_TEMPLATES if x["provider"] == provider]
            tmpl_rows = [{
                "Task":         t["task"],
                "Swimlane":     t["swimlane"],
                "DRI Role":     t["dri_role"],
                "Days Before":  days_label(t["days_before"]),
                "Definition of Done": t["dod"],
            } for t in tmpl]
            st.dataframe(pd.DataFrame(tmpl_rows), use_container_width=True, hide_index=True)

            st.markdown(f"**⚠️ Common Risks — {provider} launches**")
            prov_risks = [r for r in SEED_RISKS if r["provider"] == provider]
            for r in prov_risks:
                rc1, rc2 = st.columns([3, 1])
                with rc1:
                    st.markdown(f"**{r['risk']}**")
                    st.caption(f"Mitigation: {r['mitigation']}")
                with rc2:
                    st.markdown(
                        f"Likelihood: {lh_pill(r['likelihood'])}  Impact: {lh_pill(r['impact'])}",
                        unsafe_allow_html=True
                    )
                st.divider()

# ══════════════════════════════════════════════════════════════════════════════
# TAB 5: HOW TO
# ══════════════════════════════════════════════════════════════════════════════
with tab_howto:
    st.markdown(
        '<div class="info-box"><strong>How To:</strong> step-by-step instructions for each template task.</div>',
        unsafe_allow_html=True
    )
    hw_wing, hw_air = st.tabs(["🛸 Wing How-To", "🛩️ Air How-To"])

    for tab_h, provider in [(hw_wing, "Wing"), (hw_air, "Air")]:
        with tab_h:
            howtos = [h for h in SEED_HOWTO if h["provider"] == provider]
            for h in howtos:
                with st.expander(f"**{h['task']}** · {h['swimlane']} · {days_label(h['days_before'])}"):
                    st.markdown(f"**Overview**\n\n{h['overview']}")
                    st.markdown("**Steps**")
                    for i, step in enumerate(h["steps"], 1):
                        st.markdown(f"{i}. {step}")
                    st.success(f"✅ Definition of Done: {h['dod']}")

# ══════════════════════════════════════════════════════════════════════════════
# TAB 6: NEW PROJECT
# ══════════════════════════════════════════════════════════════════════════════
with tab_new:
    st.markdown("**Create a new launch project**")
    st.markdown("Fills in all template tasks automatically from the matching playbook.")

    with st.form("new_project_form"):
        c1, c2 = st.columns(2)
        new_name     = c1.text_input("Project Name", placeholder="e.g., Town East Mall")
        new_provider = c2.selectbox("Provider", ["Wing", "Air"])
        c3, c4 = st.columns(2)
        new_city     = c3.text_input("City", placeholder="e.g., Mesquite, TX")
        new_launch   = c4.date_input("Target Launch Date", value=date.today() + timedelta(days=60))
        c5, c6 = st.columns(2)
        new_lead     = c5.text_input("Launch Lead", value="Rachel Bannister")
        new_conf     = c6.selectbox("Confidence", ["High", "Medium", "Low"])
        new_address  = st.text_input("Address / Site", placeholder="e.g., Behind Dunkin' Donuts")
        submitted    = st.form_submit_button("🚀 Create Project")

    if submitted:
        if not new_name:
            st.error("Project name is required.")
        elif any(p["name"] == new_name for p in st.session_state.projects):
            st.error(f"A project named '{new_name}' already exists.")
        else:
            # Add project
            st.session_state.projects.append({
                "name": new_name, "provider": new_provider, "city": new_city,
                "launch_date": new_launch.isoformat(), "status": "Not Started",
                "confidence": new_conf, "launch_lead": new_lead,
                "address": new_address, "notes": "",
            })
            # Copy template tasks
            tmpl_tasks = [t for t in SEED_TEMPLATES if t["provider"] == new_provider]
            for t in tmpl_tasks:
                st.session_state.tasks.append({
                    "task":       t["task"],
                    "project":    new_name,
                    "swimlane":   t["swimlane"],
                    "dri":        t["dri_role"],
                    "days_before": t["days_before"],
                    "status":     "Not Started",
                    "waiting_on": "",
                    "dod":        t["dod"],
                    "notes":      "",
                })
            st.success(f"✅ Created **{new_name}** with {len(tmpl_tasks)} template tasks!")
            st.info("Switch to the Portfolio tab to see your new project.")
