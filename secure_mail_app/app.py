from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = 'your_super_secret_key_here'  # Change this in production!

# Initialize Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message_category = "warning"

# Mock Database (Email as key, hashed password as value)
# Default Login: admin@example.com / password123
users_db = {
    "admin@example.com": {
        "password_hash": generate_password_hash("password123"),
        "name": "System Admin"
    }
}

class User(UserMixin):
    def __init__(self, email):
        self.id = email
        self.name = users_db[email]['name']

@login_manager.user_loader
def load_user(user_id):
    if user_id in users_db:
        return User(user_id)
    return None

@app.route('/', methods=['GET', 'POST'])
@app.route('/login', methods=['GET', 'POST'])
def login():
    # Redirect if already logged in
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        user_record = users_db.get(email)

        # Check if user exists and password is correct
        if user_record and check_password_hash(user_record['password_hash'], password):
            user = User(email)
            login_user(user)
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid email or password. Please try again.', 'danger')

    return render_template('login.html')

@app.route('/dashboard')
@login_required
def dashboard():
    # Mock email data to display in the UI
    emails = [
        {"sender": "HR Department", "subject": "Quarterly Review Setup", "time": "10:30 AM", "unread": True},
        {"sender": "IT Support", "subject": "System Maintenance Notice", "time": "Yesterday", "unread": False},
        {"sender": "Client A", "subject": "Project Deliverables Updated", "time": "Oct 12", "unread": False}
    ]
    return render_template('dashboard.html', emails=emails)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been successfully logged out.', 'success')
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True)