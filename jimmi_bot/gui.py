"""
Dieses Modul dient als einfacher statischer Webserver für die Bereitstellung
der gebauten Next.js-Frontend-Anwendung.
"""

from flask import Flask, send_from_directory

# Das Flask-App-Objekt wird so konfiguriert, dass es die statischen Dateien
# aus dem 'out'-Verzeichnis der Next.js-App bereitstellt.
app = Flask(__name__, static_folder='../../chatbot-gui/gemini-chatbot/out', static_url_path='/')

@app.route('/')
def index():
    """Stellt die Haupt-HTML-Datei der Anwendung bereit."""
    return send_from_directory(app.static_folder, 'index.html')

@app.route('/<path:path>')
def serve(path):
    """Stellt alle anderen statischen Assets wie JS, CSS, Bilder etc. bereit."""
    return send_from_directory(app.static_folder, path)

def start_gui():
    """
    Startet den statischen Flask-Server für die GUI.
    Dieser Server läuft auf Port 5002, um Konflikte mit dem API-Server (5001) zu vermeiden.
    """
    print("Starte den statischen GUI-Server auf http://localhost:5002")
    # debug=False ist für eine Produktionsumgebung sicherer.
    app.run(port=5002, debug=False)

if __name__ == "__main__":
    start_gui()