from flask import Flask, render_template, send_from_directory
import serial
import threading

app = Flask(__name__)

# Variables partagées
available_bike_posts = 20  # Valeur initiale
total_bike_posts = 20

# Configuration du port série
try:
    arduino_serial = serial.Serial('COM3', 9600, timeout=1)  # Ajout d'un timeout
except serial.SerialException as e:
    print(f"Erreur : Impossible d'ouvrir le port série : {e}")
    arduino_serial = None

def read_serial():
    global available_bike_posts
    if arduino_serial:
        while True:
            try:
                if arduino_serial.in_waiting > 0:
                    line = arduino_serial.readline().decode('utf-8').strip()
                    if line.startswith("availableBikePosts:"):
                        try:
                            available_bike_posts = int(line.split(":")[1])
                        except ValueError:
                            pass
            except Exception as e:
                print(f"Erreur de lecture série : {e}")

# Thread pour lire les données série
if arduino_serial:
    threading.Thread(target=read_serial, daemon=True).start()

@app.route('/')
def index():
    return render_template('index.html', 
                           available_bike_posts=available_bike_posts, 
                           total_bike_posts=total_bike_posts)

@app.route('/<path:filename>')
def serve_static(filename):
    return send_from_directory('.', filename)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
