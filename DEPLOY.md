# YIT Dowload public web edition

Deploy the repository root Dockerfile on Render with FRONTEND_ORIGIN=https://yit-download.vercel.app and health path /health. Deploy frontend/ on Vercel with API_URL=https://yit-download.onrender.com using the included vercel.json. Replace both origins for other domains. No password required. Remove the old DOWNLOAD_KEY from Render after the new backend is live.

Verify /health reports public access. Test a permitted short video. Active live broadcasts are unsupported. For Ubuntu local use see README.md.

The API allows one conversion at a time and ten starts per minute across all visitors per worker. Counters reset on restart. Origin checks are browser restrictions only. Monitor bandwidth and disk use, configure hosting spend limits and use edge rate limits for heavier traffic. Public users can consume your quota. Run python check_web.py with Flask installed for simulated download tests.
