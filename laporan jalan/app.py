from flask import Flask, render_template, request, redirect
import mysql.connector
import os

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'static/uploads'


if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'])


def get_db_connection():
    conn = mysql.connector.connect(
        host='localhost',        
        user='root',             
        password='',             
        database='laporan_jalan' 
    )
    return conn

def init_db():
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('''
    CREATE TABLE IF NOT EXISTS laporan (
        id INT AUTO_INCREMENT PRIMARY KEY,
        nama VARCHAR(255),
        lokasi VARCHAR(255),
        latitude VARCHAR(50),
        longitude VARCHAR(50),
        deskripsi TEXT,
        foto VARCHAR(255),
        status VARCHAR(50) DEFAULT 'Menunggu'
    )
    ''')
    conn.commit()
    c.close()
    conn.close()

@app.route('/')
def index():
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM laporan ORDER BY id DESC")
    data = c.fetchall()
    c.close()
    conn.close()
    return render_template('index.html', data=data)

@app.route('/lapor', methods=['GET', 'POST'])
def lapor():
    if request.method == 'POST':
        nama = request.form['nama']
        lokasi = request.form['lokasi']
        deskripsi = request.form['deskripsi']
        latitude = request.form['latitude']
        longitude = request.form['longitude']
        foto = request.files['foto']

        foto_filename = None
        if foto and foto.filename != '':
            foto_filename = foto.filename
            foto_path = os.path.join(app.config['UPLOAD_FOLDER'], foto_filename)
            foto.save(foto_path)

        conn = get_db_connection()
        c = conn.cursor()
        c.execute("""
            INSERT INTO laporan (nama, lokasi, latitude, longitude, deskripsi, foto)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (nama, lokasi, latitude, longitude, deskripsi, foto_filename))
        conn.commit()
        c.close()
        conn.close()

        return redirect('/')

    return render_template('laporan.html')

if __name__ == '__main__':
    init_db()
    app.run(debug=True)