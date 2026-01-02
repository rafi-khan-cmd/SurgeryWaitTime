# Interactive Dashboard Setup Guide

## Overview

I've created an **interactive Streamlit dashboard** that you can deploy online for free! This is actually better than Power BI for showcasing because:
- ✅ Free to deploy online
- ✅ No account required for viewers
- ✅ Python-based (matches your tech stack)
- ✅ Fully interactive with filters
- ✅ Professional appearance
- ✅ Easy to share with recruiters

---

## Quick Start

### Step 1: Install Dependencies

```bash
pip install streamlit plotly --break-system-packages
```

Or install all requirements:
```bash
pip install -r requirements.txt
pip install streamlit plotly --break-system-packages
```

### Step 2: Run the Dashboard Locally

```bash
streamlit run dashboard.py
```

This will:
- Open in your browser automatically
- Show the interactive dashboard
- Allow you to test all features

### Step 3: Deploy Online (FREE)

Choose one of these free options:

#### Option A: Streamlit Cloud (Recommended - Easiest)

1. **Push code to GitHub** (if not already)
   ```bash
   git add .
   git commit -m "Add Streamlit dashboard"
   git push
   ```

2. **Deploy to Streamlit Cloud**:
   - Go to: https://share.streamlit.io
   - Sign in with GitHub
   - Click "New app"
   - Select your repository
   - Select branch: `main`
   - Main file path: `dashboard.py`
   - Click "Deploy"
   - Your dashboard will be live in 2-3 minutes!

3. **Get your URL**: `https://YOUR-APP-NAME.streamlit.app`

#### Option B: Heroku (Alternative)

1. Create `Procfile`:
   ```
   web: streamlit run dashboard.py --server.port=$PORT --server.address=0.0.0.0
   ```

2. Deploy via Heroku CLI or web interface

#### Option C: GitHub Pages (Static version)

Convert to static HTML using streamlit-static-site generator

---

## Dashboard Features

### 📊 What's Included

1. **KPIs Dashboard**
   - Median wait time
   - 90th percentile wait time
   - Total procedures
   - Total provinces

2. **Interactive Filters**
   - Province selector
   - Procedure selector
   - Year range slider
   - Metric selector

3. **Five Analysis Tabs**:
   - **Overview**: Distribution charts, top procedures/provinces
   - **Provincial Analysis**: Province comparisons, trends
   - **Procedure Analysis**: Procedure comparisons, statistics
   - **Trends**: Time series, year-over-year changes
   - **Data Explorer**: Raw data table with download option

4. **Interactive Charts**:
   - Histograms
   - Line charts
   - Bar charts
   - Trend analysis
   - YoY comparisons

---

## Customization

### Update Styling

Edit `dashboard.py` to customize:
- Colors
- Layout
- Charts
- Filters
- Metrics

### Add More Visualizations

You can easily add more charts by:
1. Adding new tabs
2. Creating new Plotly figures
3. Using `st.plotly_chart()`

---

## Deployment Checklist

Before deploying:

- [ ] Test dashboard locally (`streamlit run dashboard.py`)
- [ ] Verify database file is in repository (or use environment variables for DB path)
- [ ] Push all code to GitHub
- [ ] Test all filters and interactions
- [ ] Check data loads correctly

---

## For Streamlit Cloud Deployment

### Requirements

1. **Database File**: 
   - Make sure `database/surgery_wait_times.db` is in your repository
   - Or update `DATABASE_URL` in config to use a remote database

2. **Requirements File**:
   - Streamlit Cloud will use `requirements.txt`
   - Make sure it includes: `streamlit`, `plotly`, `pandas`, `sqlalchemy`

3. **File Structure**:
   ```
   SurgeryWaitTime/
   ├── dashboard.py          # Main dashboard file
   ├── requirements.txt      # Dependencies
   ├── src/                  # Source code
   ├── database/             # Database file
   └── ...
   ```

### Important Notes

- Streamlit Cloud runs on Linux - make sure your code is platform-agnostic
- Database file size limits apply (use .git-lfs for large files if needed)
- Free tier has usage limits but sufficient for portfolio showcase

---

## Sharing with Recruiters

Once deployed, you'll get a URL like:
```
https://surgery-wait-time.streamlit.app
```

Add this to:
1. **GitHub README**: Add at the top as "View Interactive Dashboard"
2. **LinkedIn Post**: Share the link
3. **Resume/Portfolio**: Include the link
4. **Email Signatures**: Add as portfolio link

---

## Advantages Over Power BI

| Feature | Streamlit Dashboard | Power BI |
|---------|-------------------|----------|
| **Cost** | Free | Free (limited) |
| **Deployment** | Free hosting | Requires account |
| **Sharing** | Public URL | Requires sign-in or paid |
| **Customization** | Full Python control | Limited by Power BI |
| **Tech Stack** | Matches your project | Different tool |
| **Code Visibility** | Open source | Proprietary |

---

## Troubleshooting

### Dashboard won't start
- Check Streamlit is installed: `pip install streamlit`
- Verify Python version: `python --version` (3.8+)
- Check database exists: `ls database/surgery_wait_times.db`

### Data not loading
- Run ETL pipeline first: `python run_etl_pipeline.py`
- Check database path in config.py
- Verify database has data: `sqlite3 database/surgery_wait_times.db "SELECT COUNT(*) FROM fact_wait_times;"`

### Deployment issues
- Ensure all files are in GitHub
- Check requirements.txt includes all dependencies
- Verify database file is included (or use remote DB)
- Check Streamlit Cloud logs for errors

---

## Next Steps

1. ✅ Test dashboard locally
2. ✅ Push to GitHub
3. ✅ Deploy to Streamlit Cloud
4. ✅ Get shareable URL
5. ✅ Add to README and LinkedIn

**Your dashboard will be live and shareable in under 10 minutes!** 🚀

