# InkStack Frontend — Blog Público (`blog-dev`) & Panel Admin (`admin-panel`)

Repositorio frontend del ecosistema **InkStack CMS Headless**:
- **`blog-dev/` (Puerto `8082`):** Sitio web público del Dev Blog (portada editorial, búsqueda y filtro por tags, vista de artículo con tabla de contenidos, modo claro/oscuro, ruta privada `/preview/{slug}` y suscripción al newsletter).
- **`admin-panel/` (Puerto `8083`):** Consola gráfica de administración conectada al CMS (`:8080`) para crear/editar artículos, publicar, archivar, editar el perfil del autor y consultar suscriptores.

## Requisitos
- Tener corriendo el backend del CMS en `http://127.0.0.1:8080`.

## Cómo ejecutar

### 1. Blog Público (`:8082`)
```powershell
cd blog-dev
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8082
```
Abre: `http://127.0.0.1:8082/`

### 2. Panel de Administración (`:8083`)
```powershell
cd admin-panel
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn main:app --reload --port 8083
```
Abre: `http://127.0.0.1:8083/`
