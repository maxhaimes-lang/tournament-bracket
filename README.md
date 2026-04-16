# Tournament Bracket App

Interactive tournament bracket pool with double elimination per house.

## Run locally

```bash
python3 server.py
```

Then open http://localhost:3000 (bracket page) and http://localhost:3000/admin (admin panel).

## Deploy to Render.com (free)

1. Push this folder to a GitHub repo
2. Go to https://render.com and sign up (free)
3. Click "New" → "Web Service" → connect your GitHub repo
4. Render will auto-detect the `render.yaml` config
5. Click "Create Web Service"
6. Your app will be live at `https://your-app-name.onrender.com`

Share that URL with your group — they fill out brackets at the root URL, you manage everything at `/admin`.
