# YIT Dowload | Private web deployment

For Ubuntu local use see README.md. For the web, put the contents of this folder at the root of a Git repository. Keep secrets out of Git.

1. Import the repository in Vercel. Select frontend as Root Directory and Other as framework. The included vercel.json sets node build.js and dist. Set API_URL temporarily to https://example.org for the first build if your backend address is unknown. Copy the stable production origin, e.g. https://my-yit.vercel.app. Do not enter a key until step 3 is complete.
2. Deploy the repository root on a Docker web host with HTTPS, outbound internet, temporary disk and long HTTP timeouts. Use the included Dockerfile, default port 8080 or host-provided PORT. Set FRONTEND_ORIGIN to your exact production origin and DOWNLOAD_KEY to a secret from openssl rand -hex 32. Only set the key on the backend. Check https://YOUR-BACKEND/health for {"ok":true}.
3. In Vercel set API_URL to the real backend origin including https:// without any path. Redeploy production. Verify the deployed index.html uses that address for fetch. Open the production site, enter your key and test a short permitted public video. Preview domains are intentionally excluded. If the domain changes update FRONTEND_ORIGIN and restart the backend.
4. Keep access private. Rotate exposed keys. Use host limits for disk, memory, traffic and request rates. The API processes one conversion at a time. For larger public use add user accounts, quotas, a job queue and object storage. Platforms may block cloud IPs. Proxy timeouts may interrupt long jobs. Rebuild without Docker cache to update yt-dlp. Bandwidth and hosting may cost money.

For local API checks install Flask in a Python environment with python -m pip install flask then run python check_web.py. This uses a simulated media file. See README.md for conversion tests. The Docker service runs on Linux and does not require the local launcher.
