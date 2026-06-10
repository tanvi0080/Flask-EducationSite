from flask import Flask, render_template,request,session,flash,redirect,url_for
import pymysql

#conncet db

db = pymysql.connect(
    host="localhost",
    user="root",
    password="",
    database="db_educore",
    cursorclass=pymysql.cursors.DictCursor
)
cursor = db.cursor()

app = Flask(__name__)
app.secret_key = "my_super_secret_key_123"

#home
@app.route('/')
def home():
    cursor.execute("""
    SELECT c.* ,cat.category_name
    FROM tbl_course c 
    INNER JOIN tbl_category cat ON c.category_id = cat.category_id""")
    courses = cursor.fetchall()
    cursor.execute("""SELECT cat.category_id,cat.category_name,
                    COUNT(c.category_id) AS total_courses
                FROM tbl_category cat
                LEFT JOIN tbl_course c ON cat.category_id = c.category_id
                GROUP BY cat.category_id, cat.category_name""")
    category = cursor.fetchall()
    return render_template('index.html',courses=courses,category=category)

#login
@app.route('/login',methods=['GET','POST'])
def login():
    if request.method == "POST":
        em = request.form['txt_email']
        ps = request.form['txt_password']
        sql = 'SELECT * FROM tbl_register WHERE email = %s'
        cursor.execute(sql,(em,))
        user = cursor.fetchone()
        print(user)
        if user:
            #compare password
            if user['password'] == ps:
                session['regi_id'] = user['regi_id']
                session['email'] = user['email']
                session['name'] = user['name']
                return redirect(url_for('home'))
            else:
                flash("Invalid Password","danger")
        else:
            flash("Email Not Found","danger")
    return render_template('login.html')

#course
@app.route('/course')
def course():
    cursor.execute("""
    SELECT c.* ,cat.category_name
    FROM tbl_course c 
    INNER JOIN tbl_category cat ON c.category_id = cat.category_id""")
    courses = cursor.fetchall()
    cursor.execute("""SELECT cat.category_id,cat.category_name,
                    COUNT(c.category_id) AS total_courses
                FROM tbl_category cat
                LEFT JOIN tbl_course c ON cat.category_id = c.category_id
                GROUP BY cat.category_id, cat.category_name""")
    category = cursor.fetchall()
    return render_template('course.html',courses=courses,category=category)

#register
@app.route('/registration')
def registration():
    if 'regi_id' not in session:
        return redirect(url_for('home'))
    return render_template('registration.html')

#contact
@app.route('/contact',methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        nm = request.form['txt_name']
        email = request.form['txt_email']
        phone = request.form['txt_phone']
        subject = request.form['txt_subject']
        message = request.form['txt_message']

        sql = "INSERT INTO tbl_contact (name, email,phone,subject,message) VALUES (%s, %s, %s,%s,%s)"
        cursor.execute(sql, (nm, email,phone,subject,message))
        db.commit()
        flash("Message inserted successfully!", "success")
        return redirect(url_for('contact'))

    return render_template('contact.html')
if __name__ == '__main__':
    app.run(debug=True,port=2200)
