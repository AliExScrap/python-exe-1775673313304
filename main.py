
import webview
import subprocess
import time
import os
import socket
import threading
import sys
import psutil

def is_n8n_running():
    # Vérifie si le port 5678 est déjà utilisé
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        return s.connect_ex(('127.0.0.1', 5678)) == 0

def launch_n8n():
    if is_n8n_running():
        return True
    
    # Tentative de lancement silencieux
    try:
        # On cherche n8n ou npx n8n
        startupinfo = subprocess.STARTUPINFO()
        startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        
        # On essaie d'abord n8n direct, sinon npx
        try:
            subprocess.Popen(['n8n', 'start'], startupinfo=startupinfo, creationflags=subprocess.CREATE_NO_WINDOW)
        except FileNotFoundError:
            subprocess.Popen(['npx', 'n8n', 'start'], startupinfo=startupinfo, creationflags=subprocess.CREATE_NO_WINDOW)
        
        return True
    except Exception as e:
        print(f"Erreur de lancement: {e}")
        return False

def wait_for_n8n(window):
    retries = 0
    max_retries = 30 # ~30 secondes
    
    while retries < max_retries:
        if is_n8n_running():
            # Une fois prêt, on charge l'URL
            window.load_url('http://localhost:5678')
            return
        time.sleep(1)
        retries += 1
    
    window.evaluate_js(\"document.body.innerHTML = '<h2 style=\"color:white;text-align:center;margin-top:20%;font-family:sans-serif;\">Erreur : n8n n'est pas installé ou met trop de temps à démarrer.</h2>'\")

if __name__ == '__main__':
    # HTML de l'écran de chargement
    loading_html = \"\"\"
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body { background-color: #1a1a1a; display: flex; flex-direction: column; justify-content: center; align-items: center; height: 100vh; color: white; font-family: sans-serif; overflow: hidden; }
            .loader { border: 4px solid #f3f3f3; border-top: 4px solid #FF6D5A; border-radius: 50%; width: 40px; height: 40px; animation: spin 2s linear infinite; margin-bottom: 20px; }
            @keyframes spin { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }
            .progress-container { width: 80%; background-color: #333; border-radius: 10px; height: 10px; }
            .progress-bar { width: 0%; height: 100%; background-color: #FF6D5A; border-radius: 10px; transition: width 0.5s; }
        </style>
    </head>
    <body>
        <div class=\"loader\"></div>
        <h3>Démarrage de n8n...</h3>
        <p>Vérification du service en cours</p>
    </body>
    </html>
    \"\"\"

    if not launch_n8n():
        # Si même la commande de lancement échoue (n8n non installé)
        loading_html = loading_html.replace(\"Démarrage de n8n...\", \"Erreur : n8n n'est pas trouvé sur ce système.\")

    window = webview.create_window('n8n Desktop Launcher', html=loading_html, width=1200, height=800)
    
    # Lancer la vérification en arrière-plan
    threading.Thread(target=wait_for_n8n, args=(window,), daemon=True).start()
    
    webview.start()
