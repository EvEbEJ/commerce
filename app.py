from flask import Flask, jsonify, request, redirect, url_for, render_template, make_response, session
from flask_session import Session
from werkzeug.security import check_password_hash, generate_password_hash
import sqlite3

TEMPLATES_AUTO_RELOAD = True

import re
import random
import string

FORBIDDEN_USERNAMES = [
    "John Doe", "Anonymous"
]
MIN_COMMENT_LEN = 15
MIN_COMMENT_WORDS = 4

# SQLite query returns dicts instead of tuples
def dict_factory(cursor, row):
    d = {}
    for idx, col in enumerate(cursor.description):
        d[col[0]] = row[idx]
    return d

# connect SQL Database
con = sqlite3.connect("database.db", check_same_thread=False)
con.row_factory = dict_factory

def renewCursor(cur):
    cur.close()
    cur = con.cursor()

app = Flask(__name__)


# Configure session to use filesystem (instead of signed cookies)
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

@app.errorhandler(404)
def page_not_found(error):
    return render_template('404.html'), 404

# Home Page
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/me", methods=["GET", "POST"])
def me():
    if request.method == 'POST':
        name = request.form.get('name')
        room_id = request.form.get('room')
        # create room
        if name:
            # generate random passcode
            passcode = ''.join(random.choice(string.ascii_letters) for i in range(8))
            # generate random 6-dig code
            code = random.randint(100000, 999999)
            # create room on database
            cur = con.cursor()
            cur.execute(
                "INSERT INTO rooms (name, code, passcode) VALUES (?, ?, ?)",
                (name, code, passcode)
            )
            con.commit()
            cur.close()
            # create new manager obj (for future support of multiple admins)
            cur = con.cursor()
            cur.execute(
                "SELECT * FROM rooms WHERE code = ?",
                (code,)
            )
            room = cur.fetchone()
            cur.close()
            cur = con.cursor()
            cur.execute(
                "INSERT INTO managers (user_id, room_id, key, permissions) VALUES (?, ?, ?, ?)",
                (session['user_id'], room['id'], random.randint(0, 10000000), 'all')
            )
            con.commit()
            cur.close()
            return redirect('/me')
        # delete room
        elif room_id:
            # first see if user has admin permissions
            cur = con.cursor()
            cur.execute(
                "SELECT * FROM managers WHERE user_id = ? AND room_id = ?",
                (session['user_id'], room_id)
            )
            admin = cur.fetchone()
            if not admin:
                return redirect('/me')
            cur.close()
            # delete admins
            cur = con.cursor()
            cur.execute(
                "DELETE FROM managers WHERE room_id = ?",
                (room_id,)
            )
            con.commit()
            # delete comments
            cur = con.cursor()
            cur.execute(
                "DELETE FROM comments WHERE room_id = ?",
                (room_id,)
            )
            con.commit()
            # delete room on database
            cur.execute(
                "DELETE FROM rooms WHERE id = ?",
                (room_id,)
            )
            con.commit()
            cur.close()
            return redirect('/me')
        else:
            return redirect('/me')
    # query for user
    try:
        cur = con.cursor()
        cur.execute(
            "SELECT * FROM user WHERE id = ?",
            (session["user_id"],)
        )
        user = cur.fetchone()
        if not user:
            cur.close()
            return render_template('login.html', error='Not Logged In')
    except KeyError:
        return redirect('/login?error=Not Logged in')
    # rooms where user is an admin
    cur.execute(
        "SELECT * FROM rooms WHERE id IN (SELECT room_id FROM managers WHERE user_id = ?) ORDER BY id DESC",
        (session["user_id"],)
    )
    rooms = cur.fetchall()
    print(rooms)
    cur.close()
    return render_template("userpage.html", user=user, rooms=rooms)

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        # validate sub
        if not username or not password:
            return redirect('/login?error=Username or password not provided')
        try:
            # query for user
            cur = con.cursor()
            cur.execute(
                "SELECT * FROM user WHERE username = ?",
                (username,)
            )
            user = cur.fetchone()
            cur.close()
            # set cookie
            if user and check_password_hash(user["password"], password):
                session["user_id"] = user["id"]
                print(session)
                return redirect('/me')
            else:
                return redirect('/login?error=Wrong username and password combination')
        except sqlite3.IntegrityError:
            return redirect('/login?error=Wrong username and password combination')
        except sqlite3.OperationalError:
            return redirect('/login?error=Something is wrong with the database. Please contact Support to continue.')
    else:
        # user logged in already
        if "user_id" in session:
            return redirect('/me')
        # error
        error = request.args.get("error")
        # user not logged in
        return render_template("auth/login.html", error=error)

# Logout
@app.route("/logout", methods=["GET", "POST"])
def logout():
    session.clear()
    return redirect('/')

# QA Room
@app.route("/room", methods=["GET", "POST"])
def room():
    if request.method == "POST":
        room_code = request.form.get("room")
        passcode = request.form.get("pass")
        text = request.form.get("text")
        name = request.form.get("name")
        # check if user is trying to access room
        if room_code and passcode:
            # query for room
            cur = con.cursor()
            cur.execute(
                "SELECT * FROM rooms WHERE code = ? and passcode = ? and status = 'open'",
                (room_code, passcode)
            )
            room = cur.fetchone()
            cur.close()
            print(room)
            # if room matches password
            if room:
                session["room_id"] = room["id"]
                print(session)
                return redirect('/room')
            else:
                # redirect to homepage
                return redirect('/')
        # check if user is trying to post comment
        if text and name:
            # validate submission
            clean = re.sub(r'[^\w\s]', '', text)
            if "room_id" not in session or not name or not text or len(text) <= MIN_COMMENT_LEN or len(clean.split()) <= MIN_COMMENT_WORDS:
                return redirect('/room')

            # name for comment
            if name == "Anonymous" or "user_id" not in session or not session["user_id"]:
                user_id = None
            else:
                user_id = session["user_id"]
            # make id
            while True:
                new_id = random.randint(0,10000000)
                cur = con.cursor()
                cur.execute(
                    "SELECT * FROM comments WHERE id = ?",
                    (new_id,)
                )
                matches = cur.fetchone()
                cur.close()
                if not matches or matches == []:
                    break

            # make new comment
            cur = con.cursor()
            cur.execute(
                "INSERT INTO comments (id, user_id, room_id, content) VALUES (?, ?, ?, ?)",
                (new_id, user_id, session["room_id"], text)
            )
            con.commit()
            cur.close()
            return redirect(f'/room#{new_id}')
        else:
            return redirect('/room')
    # GET method, user's already submitted form, now trying to access room
    else:
        try:
            # try to find room in cookie
            cur = con.cursor()
            cur.execute(
                "SELECT * FROM rooms WHERE id = ? and status = 'open'",
                (session["room_id"],)
            )
            room = cur.fetchone()
            cur.close()
            print(room)
        except KeyError:
            return redirect("/")
        if not room:
            return redirect('/')
        # query for comments
        cur = con.cursor()
        cur.execute(
            "SELECT * FROM comments WHERE room_id = ? ORDER BY time DESC",
            (room['id'],)
        )
        # fetch comments
        comments = cur.fetchall()
        print(comments)
        for comment in comments:
            cur.execute(
                "SELECT username FROM user WHERE id = ?",
                (comment['user_id'],)
            )
            user = cur.fetchone()
            if user:
                comment["username"] = user["username"]
        # fetch current user, if exists
        if "user_id" in session:
            cur.execute(
                "SELECT username FROM user WHERE id = ?",
                (session['user_id'],)
            )
            user = cur.fetchone()
            cur.close()
        else:
            user = None
        return render_template("room.html", room=room, comments=comments, user=user)

# Password
@app.route("/passcode", methods=['POST'])
def get_room():
    # find room from code
    room_code = request.form.get("room")
    cur = con.cursor()
    cur.execute(
        "SELECT * FROM rooms WHERE code = ? and status = 'open'",
        (room_code,)
    )
    room = cur.fetchone()
    print(room, cur.fetchone())
    cur.close()
    # if room exists, render template
    if room:
        return render_template("passcode.html", code=room_code)
    else:
        return redirect('/')

@app.route('/register', methods=('GET', 'POST'))
def register():
    # check if user is logged in
    if "user_id" in session:
        return redirect('/me')

    if request.method == 'POST':
        # validate form
        username = request.form['username']
        password = request.form['password']
        confirm = request.form['confirm']

        if not username or not password or not confirm:
            return redirect('/register?error=Missing Fields')
        elif username in FORBIDDEN_USERNAMES:
            return redirect('/register?error=Forbidden Username')
        elif not username.isalnum():
            return redirect('/register?error=Please enter a username with only alphabetical and/or numeric characters.')
        elif password != confirm:
            return redirect('/register?error=Passwords don\'t match')
        try:
            # create user
            hash_password = generate_password_hash(password)
            cur = con.cursor()
            cur.execute(
                "INSERT INTO user (username, password) VALUES (?, ?)",
                (username, hash_password)
            )
            con.commit()
            cur.close()
            return redirect('/login')
        # error: not unique username
        except sqlite3.IntegrityError:
            return redirect('/register?error=Username already in use')
        # error: internal server error
        except sqlite3.OperationalError:
            print(sqlite3.OperationalError)
            return redirect('/register?error=Something is wrong with the server. Please contact Support to continue.')
    else:
        # if redirected from submission
        error = request.args.get("error")
        if error:
            return render_template('auth/register.html', error=error)
        return render_template('auth/register.html')


# search for usernames
@app.route("/haystack")
def user_search():
    name = request.args.get('q')
    if name:
        cur = con.cursor()
        cur.execute(
            "SELECT username FROM user WHERE upper(username) = ?",
            (name.upper(),)
        )
        user_match = cur.fetchone()
        cur.close()
        if not user_match:
            user_match = []
    else:
        user_match = []
    return jsonify(user_match)
