from fastapi import FastAPI, Form, UploadFile, File
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi import Request
import os
import shutil

app = FastAPI()

# Garante que pastas existam mesmo em ambiente limpo
os.makedirs("app/static/fotos", exist_ok=True)

app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")

# Armazena planos em memória (pode ser substituído por DB futuramente)
planos = {}

@app.get("/", response_class=HTMLResponse)
async def form_page(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/salvar", response_class=HTMLResponse)
async def salvar_plano(
    request: Request,
    nome: str = Form(...),
    valores: list[int] = Form(...),
    fotos: list[UploadFile] = File(None)
):
    media = sum(valores) / len(valores)

    plano = {
        "nome": nome,
        "valores": valores,
        "media": media,
        "fotos": []
    }

    # Salvar fotos no static/fotos/
    if fotos:
        for foto in fotos:
            caminho = f"app/static/fotos/{foto.filename}"
            with open(caminho, "wb") as buffer:
                shutil.copyfileobj(foto.file, buffer)
            plano["fotos"].append(foto.filename)

    planos[nome] = plano

    return templates.TemplateResponse("relatorio.html", {"request": request, "plano": plano})

@app.get("/historico", response_class=HTMLResponse)
async def historico(request: Request):
    return templates.TemplateResponse("historico.html", {"request": request, "planos": planos})

@app.get("/excluir/{nome}", response_class=HTMLResponse)
async def excluir_plano(request: Request, nome: str):
    if nome in planos:
        del planos[nome]
    return templates.TemplateResponse("historico.html", {"request": request, "planos": planos})
