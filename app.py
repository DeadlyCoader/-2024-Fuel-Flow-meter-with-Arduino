from flask import Flask, render_template, request, jsonify
from flask_socketio import SocketIO
import sqlite3
import serial
import threading
import time

app = Flask(__name__)
socketio = SocketIO(app)


# Function to reset the database values to Arduino default values
def reset_to_defaults():
    default_values = (0.0, 0.0, 0.5)  # Reset flow_rate, current_volume, and target_volume
    conn = sqlite3.connect('fuel_flow.db')
    c = conn.cursor()
    c.execute('UPDATE flow_data SET flow_rate=?, current_volume=?, target_volume=? WHERE id=1', default_values)
    conn.commit()
    conn.close()

# Background function to monitor the database and send data to Arduino
def monitor_and_write_serial():
    ser = serial.Serial('COM9', 9600, timeout=1)
    last_target_volume = None

    while True:
        conn = sqlite3.connect('fuel_flow.db')
        c = conn.cursor()
        c.execute('SELECT target_volume FROM flow_data WHERE id=1')
        row = c.fetchone()
        target_volume = row[0] if row else None
        conn.close()

        if target_volume != last_target_volume and target_volume is not None:
            ser.write(f"{target_volume}\n".encode())  # Send new target volume to Arduino
            last_target_volume = target_volume

        if ser.in_waiting > 0:
            data = ser.readline().decode('utf-8').strip()
            if data.startswith('Target volume has BEEN reached'):
                socketio.emit('alert', {'message': 'Target volume reached!'})
            else:
                try:
                    parts = data.split(',')
                    flow_rate = float(parts[0].split(' ')[0])

                    volume = float(parts[1].split(': ')[1])
                    
                    conn = sqlite3.connect('fuel_flow.db')
                    c = conn.cursor()
                    c.execute('UPDATE flow_data SET flow_rate=?, current_volume=? WHERE id=1', (flow_rate, volume))
                    conn.commit()
                    conn.close()
                except ValueError:
                    if "Flow rate: 0" == data:
                        conn = sqlite3.connect('fuel_flow.db')
                        c = conn.cursor()
                        c.execute('UPDATE flow_data SET flow_rate=? WHERE id=1', (0.0,))
                        conn.commit()
                        conn.close()
                    else:
                        print("Received unrecognized data:", data)

        time.sleep(1)


@app.route('/')
def index():
    return render_template('index.html')

@app.route('/set_target_volume', methods=['POST'])
def set_target_volume():
    target_volume = float(request.json['target_volume'])  # Use request.json for JSON data
    
    # Update the target volume in the database
    conn = sqlite3.connect('fuel_flow.db')
    c = conn.cursor()
    c.execute('UPDATE flow_data SET target_volume=? WHERE id=1', (target_volume,))
    conn.commit()
    conn.close()

    return jsonify({'success': True})

def send_data():
    while True:
        conn = sqlite3.connect('fuel_flow.db')
        c = conn.cursor()
        c.execute('SELECT * FROM flow_data WHERE id=1')
        row = c.fetchone()
        data = {
            'flow_rate': row[1],
            'volume': row[2],
            'target_volume': row[3]
        }
        conn.close()

        socketio.emit('update_data', data)
        time.sleep(1)

if __name__ == '__main__':
    # Reset values to Arduino default values when the app starts
    reset_to_defaults()
    
    # Start a thread to monitor the database and handle serial communication
    serial_thread = threading.Thread(target=monitor_and_write_serial)
    serial_thread.daemon = True
    serial_thread.start()

    # Start a thread to send data to the front-end
    socketio_thread = threading.Thread(target=send_data)
    socketio_thread.daemon = True
    socketio_thread.start()

    socketio.run(app, debug=True)
