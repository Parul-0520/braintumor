from flask import Flask, render_template, request, redirect, url_for, session, flash, send_file
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
import os
from werkzeug.utils import secure_filename
from model import load_model, predict, get_description
import io
from fpdf import FPDF

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'  # Change this in production

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# Simple user class
class User(UserMixin):
    def __init__(self, id):
        self.id = id

@login_manager.user_loader
def load_user(user_id):
    return User(user_id)

# Load the model
model = load_model()

UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def home():
    return render_template('home.html')

@app.route('/mental-health')
def mental_health(): # This name must match url_for('mental_health')
    return render_template('mental_health.html')

@app.route('/detect', methods=['GET', 'POST'])
@login_required
def detect():
    if request.method == 'POST':
        if 'file' not in request.files:
            flash('No file part')
            return redirect(request.url)
        file = request.files['file']
        if file.filename == '':
            flash('No selected file')
            return redirect(request.url)
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            tumor_type, confidence = predict(filepath, model)
            description = get_description(tumor_type)
            session['result'] = {
                'tumor_type': tumor_type,
                'confidence': confidence,
                'description': description,
                'image_path': filepath
            }
            return redirect(url_for('results'))
    return render_template('detect.html')

@app.route('/results')
@login_required
def results():
    result = session.get('result')
    if not result:
        return redirect(url_for('detect'))
    return render_template('results.html', result=result)

@app.route('/download_report')
@login_required
def download_report():
    result = session.get('result')
    if not result:
        return redirect(url_for('detect'))
    
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    pdf.cell(200, 10, txt="Brain Tumor Detection Report", ln=True, align='C')
    pdf.cell(200, 10, txt=f"Tumor Type: {result['tumor_type']}", ln=True)
    pdf.cell(200, 10, txt=f"Confidence: {result['confidence']:.2f}", ln=True)
    pdf.cell(200, 10, txt=f"Description: {result['description']}", ln=True)
    
    buffer = io.BytesIO()
    pdf.output(buffer)
    buffer.seek(0)
    
    return send_file(buffer, as_attachment=True, download_name='report.pdf', mimetype='application/pdf')

@app.route('/hospital_finder')
@login_required
def hospital_finder():
    return render_template('hospital_finder.html')

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/contact')
def contact():
    return render_template('contact.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        # Simple check - in production, use proper authentication
        if username == 'admin' and password == 'password':
            user = User(username)
            login_user(user)
            return redirect(url_for('home'))
        else:
            flash('Invalid credentials')
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('home'))

if __name__ == '__main__':
    app.run(debug=True)