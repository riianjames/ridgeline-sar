# Ridgeline SAR — local MVP
Python 3.10+ required. On macOS/Linux, open Terminal in this folder:

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python app.py
```
Open http://127.0.0.1:8000. Demo works without credentials. To enable live mode, put your TwelveLabs API key in `.env` and restart. Never share that file. The static HTML can also be opened directly for offline demo mode.

Live mode sends authorized footage to TwelveLabs, creates a new index per upload, polls asset and index readiness, and requests the first 10 clips per selected query. Direct uploads limited to 200 MB; split larger drone footage first. Search results are candidate matches, not validated detections. Query rank is not probability. Review notes and job state are temporary; export CSV before closing. Remote assets and indexes persist and may incur charges; manage/delete them in the TwelveLabs dashboard. No authentication, TLS, persistent mission database, multipart upload, GPS, thermal analysis or field validation yet. Run locally only, not on a public server. Do not use as sole basis for operational decisions. API integration follows v1.3 docs but requires authenticated testing. Demo is fictional even when you select real video.

Docs: https://docs.twelvelabs.io/api-reference/upload-files/direct-uploads/create ; https://docs.twelvelabs.io/api-reference/index-content ; https://docs.twelvelabs.io/api-reference/any-to-video-search/make-search-request
