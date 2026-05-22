# DDLabs Drone Launch Tracker

Streamlit dashboard for tracking Wing + DDLabs Air site launches. Manage projects, tasks, risks, and launch templates -- all in one place.

---

## Run locally

**Requirements:** Python 3.9+

```bash
# 1. Clone your repo (or just navigate to the folder with app.py)
cd path/to/ddlabs-tracker

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the app
streamlit run app.py
```

The app opens at `http://localhost:8501`.

**Note on data:** Edits live in memory for the current session. Use the "Export data" button (Settings tab) to download a JSON backup. Data resets to seed values on restart -- the import button lets you reload a saved backup.

---

## Deploy to Streamlit Community Cloud

Streamlit Community Cloud is free. It auto-deploys from a GitHub repo and gives you a shareable URL.

### One-time setup

1. Push your files to a GitHub repo (public or private). You need at minimum:
   - `app.py`
   - `requirements.txt`

2. Go to [share.streamlit.io](https://share.streamlit.io) and sign in with GitHub.

3. Click **New app**.

4. Fill in:
   - **Repository:** your repo (e.g. `rbannister/ddlabs-tracker`)
   - **Branch:** `main`
   - **Main file path:** `app.py`

5. Click **Deploy**. Streamlit installs dependencies and launches the app. Takes ~1 minute.

6. You get a URL like `https://rbannister-ddlabs-tracker-app-xyz123.streamlit.app` -- share with your team.

### Updating the app

Push any change to `main` and Streamlit Cloud auto-redeploys. No manual steps.

### Persistent data (optional upgrade)

The current app uses in-memory state. If you want edits to survive redeploys or be shared across users, the easiest upgrade is a Google Sheet backend:

1. Store project/task/risk rows in a Sheet.
2. Use the `gspread` library to read/write rows.
3. Add `gspread` and `google-auth` to `requirements.txt`.
4. Store your service account JSON as a Streamlit secret (`st.secrets`).

Happy to build that out when you're ready.

---

## File structure

```
ddlabs-tracker/
├── app.py            # full dashboard
├── requirements.txt  # streamlit + pandas
└── README.md         # this file
```
