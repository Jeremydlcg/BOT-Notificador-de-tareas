import os
import smtplib
from email.mime.text import MIMEText
from playwright.sync_api import sync_playwright

USUARIO = os.environ.get('OYMAS_USER')
CLAVE = os.environ.get('OYMAS_PWD')
GMAIL_USER = os.environ.get('GMAIL_USER')
GMAIL_APP_PWD = os.environ.get('GMAIL_APP_PWD')

def enviar_correo(asunto, cuerpo):
    msg = MIMEText(cuerpo)
    msg['Subject'] = asunto
    msg['From'] = GMAIL_USER
    msg['To'] = GMAIL_USER

    with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
        smtp.login(GMAIL_USER, GMAIL_APP_PWD)
        smtp.send_message(msg)

def iniciar_sesion(page):
    print("Yendo a la página principal...")
    # Si la URL de login es otra, cámbiala aquí:
    page.goto("https://lms2.oymas.edu.do/")
    
    # Esperamos 3 segundos por si hay redirecciones
    page.wait_for_timeout(3000) 
    
    # Tomamos una foto ANTES de intentar llenar los datos
    page.screenshot(path="1_antes_del_login.png")
    
    print("Llenando credenciales...")
    page.locator("#username").fill(USUARIO)
    page.locator("#password").fill(CLAVE)
    page.locator("#password").press("Enter")
    
    # Esperamos a que cargue la página después de entrar
    page.wait_for_load_state("networkidle")
    # Foto DESPUÉS de loguearse
    page.screenshot(path="2_despues_del_login.png")

def navegar_a_tareas(page):
    print("Yendo a asignaturas...")
    page.goto("https://lms2.oymas.edu.do/asignaturas.php")
    page.wait_for_timeout(2000)
    
    print("Buscando Introducción a la Gestión de Proyectos...")
    tarjeta_materia = page.locator(".card-body", has_text="INTRODUCCION A LA GESTION DE PROYECTOS")
    tarjeta_materia.locator("a.btn-primary").click()
    page.wait_for_load_state("networkidle")
    
    print("Entrando a Contenido...")
    page.locator("a[href='/asignatura/']", has_text="Contenido").click()
    page.wait_for_load_state("networkidle")

def run():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context()
        page = context.new_page()

        try:
            iniciar_sesion(page)
            navegar_a_tareas(page)
            
            print("¡Éxito! Tomando foto de la zona de tareas...")
            page.screenshot(path="3_zona_de_tareas.png")
            
            html_contenido = page.inner_html("body")
            print("--- INICIO HTML DEL CONTENIDO ---")
            print(html_contenido[:3000])
            print("--- FIN HTML DEL CONTENIDO ---")
            
        except Exception as e:
            print(f"Error durante la ejecución: {e}")
            # Si hay error, tomamos una foto de qué fue lo último que vio el bot
            page.screenshot(path="error_pantalla.png")
        finally:
            browser.close()

if __name__ == "__main__":
    run()