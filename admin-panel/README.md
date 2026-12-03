# InkStack Admin Panel (Puerto 8083)

Panel gráfico de administración separado del blog público:
- Lista todos los documentos del CMS (`http://127.0.0.1:8080/api/v1/documents`).
- Crea borradores con metadatos y bloques.
- Abre vista previa privada en `http://127.0.0.1:8082/preview/{slug}`.
- Publica (`BORRADOR -> EN_REVISION -> PUBLICADO`) y archiva/oculta documentos.

## Cómo correr

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn main:app --reload --port 8083
```

Abre en tu navegador: `http://127.0.0.1:8083/`
