import sqlite3
import pickle
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from werkzeug.security import generate_password_hash, check_password_hash

# ================= LOAD MODEL =================

dt_model = pickle.load(open('decision_tree_model.pkl','rb'))
rf_model = pickle.load(open('rf_model.pkl', 'rb'))
svm_model = pickle.load(open('svm_model2.pkl', 'rb'))
nlp_model = pickle.load(open('nlp_model.pkl', 'rb'))

# ONE VECTOR (used for all)
vectorizer = pickle.load(open('dt_vectorizer.pkl', 'rb'))
vectorizer_rf =pickle.load(open('vectorizer.pkl','rb'))
vectorizer_svm =pickle.load(open('vectorizer2.pkl','rb'))

# ================= FLASK APP =================

app = Flask(__name__)
app.secret_key = "supersecretkey"

# ================= DATABASE =================

def init_db():
    conn = sqlite3.connect("users.db")
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS login_history(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            login_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()

init_db()

# ================= PREDICTION =================

def get_prob(model, features):
    try:
        if hasattr(model, "predict_proba"):
            prob = model.predict_proba(features)[0]

            return {
                "phishing": float(prob[1]) * 100 if len(prob) > 1 else 0,
                "safe": float(prob[0]) * 100,
                "error": False
            }

        else:
            pred = model.predict(features)[0]
            pred_label = int(pred) if not isinstance(pred, str) else (1 if pred.lower() in ['phishing','bad','1'] else 0)

            return {
                "phishing": float(pred_label * 100),
                "safe": float((1 - pred_label) * 100),
                "error": False
            }

    except Exception as e:
        print("MODEL ERROR:", str(e))   # 🔥 DEBUG PRINT
        return {
            "error": True,
            "message": str(e),
            "phishing": 0,
            "safe": 0
        }


def predict_url(url):

    dt_features = vectorizer.transform([url])          # Decision Tree
    rf_features = vectorizer_rf.transform([url])       # Random Forest
    svm_features = vectorizer_svm.transform([url])     # SVM
    nlp_features = vectorizer.transform([url])         # NLP (if same as DT)


    return {
        "Decision Tree": get_prob(dt_model, dt_features),
        "Random Forest": get_prob(rf_model, rf_features),
        "SVM": get_prob(svm_model, svm_features),
        "NLP Model": get_prob(nlp_model, nlp_features)
    }

# ================= ROUTES =================

@app.route('/')
def home():
    if 'user' not in session:
        return redirect(url_for('login'))
    return render_template('home.html')

@app.route('/scan')
def scan():
    return render_template('scan_url-1.html')

@app.route('/resources')
def resources():
    return render_template('resources.html')

@app.route('/detection')
def detection():
    return render_template('Phishing_Detection.html')

@app.route('/reports')
def reports():
    return render_template('Detection_Reports.html')

@app.route('/scan', methods=['POST'])
def scan_api():
    try:
        data = request.get_json()
        url = data.get('url')

        if not url:
            return jsonify({"error": "No URL provided"}), 400

        result = predict_url(url)

        return jsonify({"prediction": result})

    except Exception as e:
        print("ERROR:", str(e))
        return jsonify({"error": "Server error"}), 500

@app.route('/predict', methods=['POST'])
def predict():
    try:
        data = request.get_json()
        url = data.get('url')

        result = predict_url(url)

        return jsonify({"prediction": result})

    except Exception as e:
        import traceback
        return jsonify({"error": traceback.format_exc()}), 500

@app.route('/about')
def about():
    return render_template('About-2.html')

# ================= LOGIN =================

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect("users.db")
        cur = conn.cursor()
        cur.execute("SELECT password FROM users WHERE username = ?", (username,))
        user = cur.fetchone()
        conn.close()

        if user and check_password_hash(user[0], password):

            conn = sqlite3.connect("users.db")
            cur = conn.cursor()
            cur.execute("INSERT INTO login_history (username) VALUES (?)", (username,))
            conn.commit()
            conn.close()

            session['user'] = username
            flash("Login Successful ✅")
            return redirect(url_for('home'))
        else:
            flash("Invalid Username or Password ❌")
            return redirect(url_for('login'))

    return render_template('login.html')

# ================= REGISTER =================

@app.route('/register', methods=['POST'])
def register():
    username = request.form['username']
    password = request.form['password']

    hashed_password = generate_password_hash(password)

    try:
        conn = sqlite3.connect("users.db")
        cur = conn.cursor()
        cur.execute("INSERT INTO users(username, password) VALUES(?, ?)", (username, hashed_password))
        conn.commit()
        conn.close()

        flash("Registration Successful! Please Login ✅")
        return redirect(url_for('login'))

    except sqlite3.IntegrityError:
        flash("Username already exists ❌")
        return redirect(url_for('login'))

# ================= LOGOUT =================

@app.route('/logout')
def logout():
    session.pop('user', None)
    flash("Logged out successfully")
    return redirect(url_for('home'))

# ================= RUN =================

if __name__ == '__main__':
    app.run(debug=True)