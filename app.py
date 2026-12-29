import os
import torch
import timm
import mysql.connector
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from PIL import Image
from torchvision import transforms
from flask import session

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your_generated_secret_key'
app.config['UPLOAD_FOLDER'] = 'uploads'

# --- Database Connection Helper ---
def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="", # Default XAMPP password
        database="plant_db"
    )

# --- Flask-Login Setup ---
login_manager = LoginManager(app)
login_manager.login_view = 'login'

class User(UserMixin):
    def __init__(self, id, username):
        self.id = id
        self.username = username

@login_manager.user_loader
def load_user(user_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM user WHERE id = %s", (user_id,))
    user = cursor.fetchone()
    cursor.close()
    conn.close()
    if user:
        return User(id=user['id'], username=user['username'])
    return None

# --- ViT Model Setup ---
classes = ['Blight', 'Common_Rust', 'Gray_Leaf_Spot', 'Healthy']
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
model = timm.create_model('vit_base_patch16_224', pretrained=False, num_classes=4)
model.load_state_dict(torch.load('vit_plant_model.pth', map_location=device))
model.to(device)
model.eval()

transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])

# --- Routes ---

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        hashed_pw = generate_password_hash(password)
        
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO user (username, password) VALUES (%s, %s)", (username, hashed_pw))
            conn.commit()
            return redirect(url_for('login'))
        except mysql.connector.Error:
            flash("Username already exists!")
        finally:
            cursor.close()
            conn.close()
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password_candidate = request.form['password']
        
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM user WHERE username = %s", (username,))
        user_data = cursor.fetchone()
        cursor.close()
        conn.close()
        
        if user_data and check_password_hash(user_data['password'], password_candidate):
            user_obj = User(id=user_data['id'], username=user_data['username'])
            login_user(user_obj)
            return redirect(url_for('predict'))
        flash("Invalid credentials")
    return render_template('login.html')

@app.route('/predict', methods=['GET', 'POST'])
@login_required
def predict():
    prediction = None
    if request.method == 'POST':
        file = request.files['file']
        if file:
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
            file.save(filepath)
            img = Image.open(filepath).convert('RGB')
            img_tensor = transform(img).unsqueeze(0).to(device)
            
            with torch.no_grad():
                outputs = model(img_tensor)
                _, pred = torch.max(outputs, 1)
                prediction = classes[pred.item()]
            
            # Save result to MySQL
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("INSERT INTO prediction (result, user_id) VALUES (%s, %s)", (prediction, current_user.id))
            conn.commit()
            cursor.close()
            conn.close()

    # Fetch History
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT result, date_posted FROM prediction WHERE user_id = %s ORDER BY date_posted DESC", (current_user.id,))
    history = cursor.fetchall()
    cursor.close()
    conn.close()

    return render_template('predict.html', prediction=prediction, history=history)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('home'))


            


@app.route('/admin-logout')
def admin_logout():
    session.pop('is_admin', None)
    return redirect(url_for('home'))

# Add this above your existing admin routes
@app.route('/admin-dashboard/<section>')
def admin_section(section):
    if not session.get('is_admin'):
        return redirect(url_for('admin_login'))
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # 1. Fetch Global Counts for the Header
    cursor.execute("SELECT COUNT(*) as total FROM user")
    user_count = cursor.fetchone()['total']
    
    cursor.execute("SELECT COUNT(*) as total FROM prediction")
    pred_count = cursor.fetchone()['total']
    
    counts = {'users': user_count, 'predictions': pred_count}
    data = {}

    # 2. Fetch specific data based on the section
    if section == 'dashboard':
        cursor.execute("SELECT result, COUNT(*) as count FROM prediction GROUP BY result")
        data['stats'] = cursor.fetchall()
    
    elif section == 'users':
            conn = get_db_connection()
            cursor = conn.cursor(dictionary=True)
            
            # Query to get all registered users
            cursor.execute("SELECT id, username FROM user ORDER BY id ASC")
            data['list'] = cursor.fetchall()
            
            cursor.close()
            conn.close()
            template = 'admin_users.html'
        
    elif section == 'predictions':
        cursor.execute("SELECT p.*, u.username FROM prediction p JOIN user u ON p.user_id = u.id ORDER BY p.date_posted DESC")
        data['list'] = cursor.fetchall()

    elif section == 'emergencies':
        # Assumes you have the emergency_reports table created previously
        cursor.execute("SELECT * FROM emergency_reports ORDER BY date_created DESC")
        data['list'] = cursor.fetchall()

    elif section == 'informations':
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM plant_info ORDER BY date_updated DESC")
        data['info_list'] = cursor.fetchall()

    cursor.close()
    conn.close()
    
    return render_template(f'admin_{section}.html', section=section, counts=counts, data=data)

# Update your admin-login redirect
@app.route('/admin-login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        if request.form['username'] == 'admin' and request.form['password'] == 'admin':
            session['is_admin'] = True
            return redirect(url_for('admin_section', section='dashboard')) # Redirect to dashboard
        else:
            flash("Invalid Credentials")
    return render_template('admin_login.html')

@app.route('/update-emergency', methods=['POST'])
def update_emergency():
    if not session.get('is_admin'):
        return redirect(url_for('admin_login'))

    message = request.form['message']
    
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        # We use REPLACE or UPDATE to ensure only one active emergency message exists
        # Alternatively, insert a new one and we will fetch the 'latest'
        cursor.execute("INSERT INTO emergency_reports (description, title) VALUES (%s, %s)", 
                       (message, "ADMIN ALERT"))
        conn.commit()
        flash("Emergency alert updated for all users!")
    except mysql.connector.Error as err:
        flash(f"Error: {err}")
    finally:
        cursor.close()
        conn.close()
    
    return redirect(url_for('admin_section', section='emergencies'))


@app.route('/save-info', methods=['POST'])
def save_info():
    if not session.get('is_admin'):
        return redirect(url_for('admin_login'))

    title = request.form['title']
    content = request.form['content']
    
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO plant_info (title, content) VALUES (%s, %s)", (title, content))
    conn.commit()
    cursor.close()
    conn.close()
    flash("Information successfully published!")
    return redirect(url_for('admin_section', section='informations'))

if __name__ == '__main__':
    os.makedirs('uploads', exist_ok=True)
    app.run(debug=True, port=5000)