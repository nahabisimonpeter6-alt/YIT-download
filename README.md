# YIT Dowload

Local single-video downloader for YouTube, Instagram and TikTok. Use only for permitted content and follow each platform's terms.

## Ubuntu 24.04 or later
Extract the ZIP, open a terminal inside YIT-Dowload and run:

    bash run.sh

Open http://127.0.0.1:5077 in your browser. Keep the terminal open. Stop with Ctrl+C.
Setup needs internet and may ask for sudo to install Python, venv and FFmpeg. It installs yt-dlp with its default dependencies in .venv. It uses installed Node.js 22+ or installs a Node wheel inside the virtual environment. No API key needed. Run bash run.sh --update to refresh the downloader after platform changes.

Paste a public HTTPS video link, choose MP4 or MP3 and click Download. Use standard Instagram Reel/post links, TikTok video or short links and YouTube watch, Shorts or youtu.be links. For a carousel only the first item is requested. No account cookies or login support. Sites may block automated requests. Quality choices filter known video heights, unknown heights may pass through. MP3 targets 192 kbps.

Keep this service on localhost. One job at a time. The downloader requests a 500 MiB per-file limit and waits up to 15 minutes. Merged output may be larger. Allow free disk space and memory for temporary files and the browser download. The server clears temporary files after sending. Source websites receive your network requests.

## Local test after setup
    source .venv/bin/activate
    python test.py

This generates a one-second video and checks local processing and URL validation. It does not contact the three platforms.
