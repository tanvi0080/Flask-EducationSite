from flask import Flask, render_template,request,redirect,url_for,flash,session
from werkzeug.utils import secure_filename
import os
import pymysql
from pymysql.cursors import DictCursor

db = pymysql.connect(
    host="localhost",
    user="root",
    password="",
    database="db_educore"
)
cursor = db.cursor(pymysql.cursors.DictCursor)

app = Flask(__name__)
app.secret_key = "my_super_secret_key_123"

#home
@app.route('/',methods=['GET','POST'])
def index():
    if request.method == 'POST':
        em = request.form['txt_email']
        ps=request.form['txt_password']
        sql = "SELECT * FROM tbl_admin WHERE admin_email = %s AND admin_pass = %s"
        cursor.execute(sql, (em,ps))
        admin = cursor.fetchone()
        if admin:
            # Compare password
            if admin['admin_pass'] == ps:
                session['admin_id'] = admin['admin_id']
                session['admin_email'] = admin['admin_email']
                return redirect(url_for('dashboard'))
            else:
                flash("Invalid Password", "danger")
        else:
            flash("Admin Email Not Found", "danger")
    return render_template('index.html')

#dashboard
@app.route('/dashboard')
def dashboard():
    if 'admin_id' not in session:
        return redirect(url_for('index'))
   
    return render_template('dashboard.html')

#add category
@app.route('/addcategory',methods=['GET', 'POST'])
def addcategory():
    if request.method == 'POST':
        nm = request.form['txt_name']
        sql = "INSERT INTO tbl_category (category_name) VALUES (%s)"
        cursor.execute(sql,(nm,))
        db.commit()
        return "Add Category Successfully..!"
    return render_template('addcategory.html')

#add course
UPLOAD_FOLDER = os.path.join('static', 'image')
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

@app.route('/addcourse',methods=['GET', 'POST'])
def addcourse():
    cursor.execute("SELECT * FROM tbl_category")
    categories = cursor.fetchall()
    if request.method == 'POST':
        cao_nm = request.form['ddl_categoryname']
        cat_nm = request.form['txt_coursename']
        duration = request.form['txt_duration']
        fees = request.form['txt_fees']
        rating = request.form['txt_rating']
        details = request.form['txt_details']

        image = request.files['image']
        filename = secure_filename(image.filename)
        image.save(os.path.join(app.config['UPLOAD_FOLDER'],filename))

        sql = "INSERT INTO tbl_course (category_id,course_name,duration,fees,rating,details,image) VALUES (%s,%s,%s,%s,%s,%s,%s)"
        cursor.execute(sql,(cao_nm,cat_nm,duration,fees,rating,details,filename))
        db.commit()
        return "Add Course Successfully..!"
    return render_template('addcourse.html',cat=categories)

#manage category
@app.route('/managecategory')
def managecategory():

    per_page = 5# records per page
    page = request.args.get('page', 1, type=int)
    offset = (page - 1) * per_page

    cursor.execute("SELECT * FROM tbl_category LIMIT %s OFFSET %s",(per_page,offset))

    data = cursor.fetchall()
    # Total records
    cursor.execute("SELECT COUNT(*) AS total FROM tbl_category")
    total = cursor.fetchone()['total']
    total_pages = (total + per_page - 1) // per_page
    return render_template('managecategory.html',category=data,page=page,total_pages=total_pages)

#manage course
@app.route('/managecourse')
def managecourse():
    sql = """
        SELECT c.course_id, c.course_name, c.duration, c.fees, c.rating, c.details, c.image,
               cat.category_name
        FROM tbl_course c
        JOIN tbl_category cat ON c.category_id = cat.category_id
    """
    cursor.execute(sql)
    courses = cursor.fetchall()
    return render_template('managecourse.html',courses=courses)

#manage contact
@app.route('/managecontact')
def managecontact():
    cursor = db.cursor(DictCursor)
    cursor.execute("SELECT * FROM tbl_contact")
    data = cursor.fetchall()
    return render_template('managecontact.html',cnt=data)

#manage user
@app.route('/manageuser')
def manageuser():
    cursor = db.cursor(DictCursor)
    cursor.execute("SELECT * FROM tbl_register")
    data = cursor.fetchall()
    return render_template('manageuser.html',user=data)

#admin templates
@app.route('/admintemplate')
def admintemplate():
    return render_template('admintemplate.html')

#logout
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

#deletecategory
@app.route('/deletecategory/<int:id>')
def deletecategory(id):
    sql = "DELETE FROM tbl_category WHERE category_id = %s"
    cursor.execute(sql, (id,))
    db.commit()
    flash("Category deleted successfully!", "success")
    return redirect(url_for('managecategory'))

#deletecourse
@app.route('/deletecourse/<int:id>')
def deletecourse(id):
    sql = "DELETE FROM tbl_course WHERE course_id = %s"
    cursor.execute(sql, (id,))
    db.commit()
    flash("Course deleted successfully!", "success")
    return redirect(url_for('managecourse'))
#editcategory
@app.route('/editcategory/<int:id>')
def editcategory(id):
    sql = "SELECT * FROM tbl_category WHERE category_id = %s"
    cursor.execute(sql, (id,))
    category = cursor.fetchone()
    return render_template('editcategory.html', category=category)
#editcourse
@app.route('/editcourse/<int:id>')
def editcourse(id):
    sql = "SELECT * FROM tbl_course WHERE course_id = %s"
    cursor.execute(sql, (id,))
    course = cursor.fetchone()
    return render_template('editcourse.html', course=course)

#updatecategory
@app.route('/editcat/<int:id>', methods=['GET', 'POST'])
def editcat(id):
    # UPDATE category
    if request.method == 'POST':
        name = request.form['txt_name']
        sql = "UPDATE tbl_category SET category_name=%s WHERE category_id=%s"
        cursor.execute(sql, (name, id))
        db.commit()
        flash("Category updated successfully!", "success")
        return redirect(url_for('managecategory'))

 
ALLOWED_EXTENSIONS = {'jpg', 'jpeg', 'png'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS
@app.route('/editcor/<int:id>', methods=['GET', 'POST'])
def editcor(id):
    # Fetch course
    cursor.execute("SELECT * FROM tbl_course WHERE course_id=%s", (id,))
    course = cursor.fetchone()

    # Fetch all categories
    cursor.execute("SELECT * FROM tbl_category")
    categories = cursor.fetchall()

    if request.method == 'POST':
        cat_id = request.form['ddl_categoryname']  # <-- category ID
        course_name = request.form['txt_coursename']
        duration = request.form['txt_duration']
        fees = request.form['txt_fees']
        rating = request.form['txt_rating']
        details = request.form['txt_details']

        # Handle image upload
        image = request.files.get('image')
        if image and allowed_file(image.filename):
            filename = secure_filename(image.filename)
            image.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
        else:
            filename = course['image']  # keep old image

        sql = """
        UPDATE tbl_course
        SET category_id=%s,
            course_name=%s,
            duration=%s,
            fees=%s,
            rating=%s,
            details=%s,
            image=%s
        WHERE course_id=%s
        """
        cursor.execute(sql, (cat_id, course_name, duration, fees, rating, details, filename, id))
        db.commit()
        flash("Course updated successfully!", "success")
        return redirect(url_for('managecourse'))
    return render_template('editcourse.html', course=course, categories=categories)

if __name__ == '__main__':
    app.run(debug=True,port=2100)