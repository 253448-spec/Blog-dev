# InkStack Dev Blog (Puerto 8082)

Frontend web público del ecosistema CMS:
- Lista los artículos `PUBLICADO` desde el CMS (`http://127.0.0.1:8080`).
- Muestra el HTML compilado por `static-sites-generator` (`http://127.0.0.1:8001`).
- Inyecta la baliza `beacon.js` y muestra métricas desde `metrics-navigation` (`http://127.0.0.1:8000`).

## Cómo correr

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8082
```

Abre en tu navegador: `http://127.0.0.1:8082/`
