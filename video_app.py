import os
import sqlite3
from flask import Flask, render_template_string, request, redirect, url_for, send_from_directory
from werkzeug.utils import secure_filename

app = Flask(__name__)

# फाइल के असली फोल्डर का पता लगाना (ताकि पथ की गलती न हो)
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
DB_PATH = os.path.join(BASE_DIR, 'videos.db')

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
ALLOWED_EXTENSIONS = {'mp4', 'webm', 'ogg', 'mkv', 'mov'}

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS videos 
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT, filename TEXT)''')
    conn.commit()
    conn.close()

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# वीडियो को सीधे स्ट्रीम करने के लिए अलग रूट
@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Video Streaming Platform</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 40px; background: #f0f2f5; }
        .container { max-width: 800px; margin: auto; background: white; padding: 25px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
        .video-card { margin-top: 20px; padding: 15px; border: 1px solid #ddd; border-radius: 8px; background: #fafafa; }
        video { width: 100%; max-height: 400px; background: black; border-radius: 5px; }
        input[type="text"] { padding: 10px; width: 45%; border: 1px solid #ccc; border-radius: 5px; }
        button { padding: 10px 18px; background: #007bff; color: white; border: none; border-radius: 5px; cursor: pointer; }
        button:hover { background: #0056b3; }
    </style>
</head>
<body>
<div class="container">
    <h2>🎬 Video Streaming Dashboard</h2>
    <form method="POST" enctype="multipart/form-data">
        <input type="text" name="title" placeholder="Enter Video Title" required>
        <input type="file" name="video" accept="video/*" required>
        <button type="submit">Upload Video</button>
    </form>
    <hr style="margin: 25px 0;">
    <h3>Uploaded Videos</h3>
    {% for video in videos %}
        <div class="video-card">
            <h4>{{ video[1] }}</h4>
            <video controls preload="metadata">
                <source src="{{ url_for('uploaded_file', filename=video[2]) }}" type="video/mp4">
                Your browser does not support the video tag.
            </video>
        </div>
    {% else %}
        <p style="color: gray;">No videos uploaded yet. Upload a video above!</p>
    {% endfor %}
</div>
</body>
</html>
"""

@app.route('/', methods=['GET', 'POST'])
def index():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    if request.method == 'POST':
        title = request.form['title']
        file = request.files['video']
        
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            c.execute("INSERT INTO videos (title, filename) VALUES (?, ?)", (title, filename))
            conn.commit()
            conn.close()
            return redirect(url_for('index'))

    c.execute("SELECT * FROM videos ORDER BY id DESC")
    videos = c.fetchall()
    conn.close()
    return render_template_string(HTML_TEMPLATE, videos=videos)

if __name__ == '__main__':
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    init_db()
    print("Server started! Open http://127.0.0.1:5000 in your browser.")
    app.run(debug=True, port=5000)