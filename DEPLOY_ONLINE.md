# Publish Order Risk Intelligence online

This project has two deployable parts: the static frontend in `frontend/` and the FastAPI model API in the project root.

## 1. Put this project in GitHub

Create a new repository and upload the contents of this folder (the folder containing `backend.py`, `requirements.txt`, `render.yaml`, and `frontend/`). Keep the model files `order_risk_model.pkl` and `features.pkl` in the repository root.

## 2. Deploy the API on Render

1. In Render, choose **New → Blueprint** and connect this GitHub repository, or create a **New → Web Service** from the repository.
2. If creating a Web Service manually, use the repository root as the Root Directory, Python as the runtime, `pip install -r requirements.txt` as Build Command, and `uvicorn backend:app --host 0.0.0.0 --port $PORT` as Start Command.
3. Choose a plan and deploy. The service URL will look like `https://your-api-name.onrender.com`.
4. Open `https://your-api-name.onrender.com/health` to check the API.

## 3. Deploy the frontend on Netlify

1. Open Netlify Drop / manual deploy.
2. Drag the **frontend** folder (not the project root) into the deploy area. It contains `index.html`, CSS, JS, and assets.
3. Netlify will give you a public URL such as `https://your-site-name.netlify.app`.

## 4. Connect the frontend and API

1. In Render, open the API service's **Environment** settings.
2. Add `FRONTEND_ORIGINS` with the exact Netlify site origin, for example `https://your-site-name.netlify.app` (no path and no trailing slash). If you add a custom domain later, include both origins separated by a comma.
3. Save and redeploy/restart the Render service.
4. Open the public Netlify site, go to **API Settings**, set API Base URL to `https://your-api-name.onrender.com`, and click **Test Connection**.
5. Open **Risk Assessment** and submit a test order.

## Notes

- Do not use `localhost` or `127.0.0.1` as the public API URL; those refer to the visitor's own device.
- Render free web services may sleep after inactivity and take a little time to wake on the next request.
- Prediction history is stored in the visitor's browser only; it is not shared between visitors or saved to a server database.
- Dashboard charts are based on the bundled CSV snapshot; the API powers the live risk prediction form.
- Keep the model `.pkl` files alongside `backend.py` in the repository root.
