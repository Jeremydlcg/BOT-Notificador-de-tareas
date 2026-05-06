import os
import smtplib
from email.mime.text import MIMEText
from playwright.sync_api import sync_playwright

# Credenciales desde variables de entorno de GitHub
USUARIO = os.environ.get('OYMAS_USER')
CLAVE = os.environ.get('OYMAS_PWD')
GMAIL_USER = os.environ.get('GMAIL_USER')
GMAIL_APP_PWD = os.environ.get('GMAIL_APP_PWD')

def enviar_correo(asunto, cuerpo):
    msg = MIMEText(cuerpo)
    msg['Subject'] = asunto
    msg['From'] = GMAIL_USER
    msg['To'] = GMAIL_USER # Te lo envías a ti mismo

    with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
        smtp.login(GMAIL_USER, GMAIL_APP_PWD)
        smtp.send_message(msg)

def iniciar_sesion(page):
    print("Iniciando sesión...")
    page.goto("https://lms2.oymas.edu.do/")
    
    # Llenar credenciales con los IDs que me pasaste
    page.locator("#username").fill(USUARIO)
    page.locator("#password").fill(CLAVE)
    
    # Presionar Enter para enviar el formulario
    page.locator("#password").press("Enter")
    page.wait_for_load_state("networkidle")

def navegar_a_tareas(page):
    print("Yendo a asignaturas...")
    page.goto("https://lms2.oymas.edu.do/asignaturas.php")
    
    # Buscar el contenedor de la materia específica y hacer clic en su botón
    print("Buscando Introducción a la Gestión de Proyectos...")
    tarjeta_materia = page.locator(".card-body", has_text="INTRODUCCION A LA GESTION DE PROYECTOS")
    tarjeta_materia.locator("a.btn-primary").click()
    page.wait_for_load_state("networkidle")
    
    # Hacer clic en Contenido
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
            
            # --- ZONA DE PRUEBA: Cuando publiquen una tarea, veremos el HTML aquí ---
            print("Extrayendo el HTML del área de contenido...")
            # Aquí asumimos que todo el contenido está dentro de un contenedor principal.
            # Imprimimos el HTML de la página completa o del body para analizarlo en GitHub.
            html_contenido = page.inner_html("body")
            print("--- INICIO HTML DEL CONTENIDO ---")
            print(html_contenido[:3000]) # Imprimimos los primeros 3000 caracteres por ahora
            print("--- FIN HTML DEL CONTENIDO ---")
            
            # Si quisieras enviar una prueba por correo, descomenta la siguiente línea:
            # enviar_correo("Bot O&M: Ejecución exitosa", "El bot entró a la plataforma correctamente.")
            
        except Exception as e:
            print(f"Error durante la ejecución: {e}")
        finally:
            browser.close()

if __name__ == "__main__":
    run()
