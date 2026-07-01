from flask import Flask, request, render_template, redirect, url_for, flash,jsonify,session,send_file
import smtplib
import uuid
import string
import random
import bcrypt
from flask.cli import routes_command
import pyodbc
import json
import re
import pdfkit
from datetime import datetime, timedelta
import base64
import pandas as pd
#from flask_mail import Mail, Message
# from apscheduler.schedulers.background import BackgroundScheduler
import atexit
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import requests
import hashlib
from datetime import datetime
import os            
from bs4 import BeautifulSoup, Tag
server_url = "http://10.9.142.119:8084/ws/v1/signpdf"  
api_key = "EVMOFKIQ"
pfxid = 'lnt01'  
pfxpwd = 'Tc%9pxL76d3Kn1J0LYbGpkofKy22PQ=='
app = Flask(__name__)
app.secret_key = 'your_secret_key_here'  # Replace with your own secret key
app.config['SECRET_KEY'] = '0279'
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(days=30)
app.config['SESSION_COOKIE_HTTPONLY'] = False
conn=pyodbc.connect('DRIVER={SQL Server};SERVER=LTVLCL62751\SQLEXPRESS;DATABASE=Sample;')
cursor = conn.cursor()
SMTP_SERVER = 'appmail.larsentoubro.com'
SMTP_PORT = 25

SMTP_USERNAME = 'noreply.das@lntvalves.com'
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

def check_pending_approvals():
    with app.app_context():
        conn=pyodbc.connect('DRIVER={SQL Server};SERVER=LTVLCL62751\SQLEXPRESS;DATABASE=Sample;')
        cursor = conn.cursor()
        cursor.execute("select * from approved_policy_records")
        records=cursor.fetchall()
        currently_with_number=[]
        currently_with_list=[]
        createdon=[]
        refno_list=[]
        for r in range(len(records)):
            level_number=int(records[r][18])
            level1_number=int(records[r][48])
            level1_1name=records[r][34]
            level1_2name=records[r][35]
            level1_3name=records[r][36]
            level1_4name=records[r][37]
            level1_5name=records[r][38]
            level1_6name=records[r][39]
            level1_7name=records[r][40]
            level2_name=records[r][14]
            level3_name=records[r][15]
            level4_name=records[r][16]
            level5_name=records[r][17]
            createdon.append(records[r][26])
            refno_list.append(records[r][2])
            sublevel_names=[level1_1name,level1_2name,level1_3name,level1_4name,level1_5name,level1_6name,level1_7name]
            level_names=[level2_name,level3_name,level4_name,level5_name]
            sublevels_approval=[records[r][27],records[r][28],records[r][29],records[r][30],records[r][31],records[r][32],records[r][33]]
            levels_approval=[records[r][9],records[r][10],records[r][11],records[r][12]]
            currently_with_list.append([])
            flag=0
            for i in range(level_number):
                if i==0:
                    for j in range(level1_number):
                        if sublevels_approval[j]==None:
                            #currently_with_number.append(1)
                            currently_with_list[r].append(sublevel_names[j])
                            flag=1
                        '''elif sublevels_approval[j]=='Declined':
                            currently_with_list[r]=[]
                            currently_with_list[r].append(name)
                            flag=1
                            break'''
                else:
                    if flag==1:
                        currently_with_number.append(1)
                        break
                    else:
                        if levels_approval[i-1]==None:
                            currently_with_number.append(i+1)
                            currently_with_list[r].append(level_names[i-1])
                            break
                        '''elif levels_approval[i-1]=='Declined':
                            currently_with_number.append(i+1)
                            currently_with_list[r].append(name)
                            break'''
        
        cursor.execute("select name,email from users")
        user_details=cursor.fetchall()
        user_dic=dict(user_details)
        cursor.execute("select name,email from users_external")
        user_external_details=cursor.fetchall()
        user_external_dic=(dict(user_external_details))
        user_dic.update(user_external_dic)
        
        currently_with_mail=[]
        for i in range(len(currently_with_list)):
            currently_with_mail.append([])
            for j in range(len(currently_with_list[i])):
                currently_with_mail[i].append(user_dic[currently_with_list[i][j]])
       
        current_date = datetime.now().date()
        for i in range(len(currently_with_mail)):
            for j in range(len(currently_with_mail[i])):
                if currently_with_mail[i][j]:
                    print(currently_with_mail[i][j])
                    created_date = datetime.strptime(createdon[i], '%d/%m/%Y %H:%M:%S').date()
                    days_pending = (current_date - created_date).days
                    if days_pending >= 2 and days_pending <3:
                        send_reminder_email1(currently_with_mail[i][j],refno_list[i],days_pending)
                    if days_pending>=3:
                        send_reminder_email2(currently_with_mail[i][j],refno_list[i],days_pending)
        
                
        
        
        
def send_reminder_email1(user_email, approval_id, days_pending):
    subject = "Pending Approval Reminder - DAS"
    body = (f"Your approval request with Reference Number '{approval_id}' has been pending for {days_pending} days. "
            f"Please Login to the System and take necessary action.\n\n"
            f"Note: This is a system generated e-mail. Please do not reply to this mail.")

    msg = MIMEMultipart()
    msg['From'] = SMTP_USERNAME
    msg['To'] = user_email
    msg['Subject'] = subject

    msg.attach(MIMEText(body, 'plain'))
    try:
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)

        # Enable STARTTLS if supported
        try:
            server.starttls()
        except smtplib.SMTPNotSupportedError:
            print("STARTTLS extension not supported by server.")

        # Since the account does not require password authentication, the login step is skipped

        # Convert message to a string and send
        text = msg.as_string()
        server.sendmail(SMTP_USERNAME, user_email, text)

    except Exception as e:
        print(f"Error sending OTP email: {e}")

    finally:
        # Quit the server
        server.quit()

def send_reminder_email2(user_email, approval_id, days_pending):
    subject = "Pending Approval Reminder"
    body = (f"Your approval request with Reference Number '{approval_id}' has been pending for more than {days_pending} days. "
            f"Please Login to the System and take necessary action.\n\n"
            f"Note: This is a system generated e-mail. Please do not reply to this mail.")

    msg = MIMEMultipart()
    msg['From'] = SMTP_USERNAME
    msg['To'] = user_email
    msg['Subject'] = subject

    msg.attach(MIMEText(body, 'plain'))

    try:
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)

        # Enable STARTTLS if supported
        try:
            server.starttls()
        except smtplib.SMTPNotSupportedError:
            print("STARTTLS extension not supported by server.")

        # Since the account does not require password authentication, the login step is skipped

        # Convert message to a string and send
        text = msg.as_string()
        server.sendmail(SMTP_USERNAME, user_email, text)

    except Exception as e:
        print(f"Error sending OTP email: {e}")

    finally:
        # Quit the server
        server.quit()
#scheduler = BackgroundScheduler()
#scheduler.add_job(func=check_pending_approvals, trigger="interval", hours=24)
#scheduler.start()

# Run `check_pending_approvals` immediately upon startup
#check_pending_approvals()

# Shut down the scheduler when exiting the app
#atexit.register(lambda: scheduler.shutdown())
def send_otp_email(to_email, otp):
    # SMTP server configuration
    SMTP_SERVER = 'appmail.larsentoubro.com'
    SMTP_PORT = 25
    SMTP_USERNAME = 'noreply.das@lntvalves.com'

    # Create MIME email message
    msg = MIMEMultipart()
    msg['From'] = SMTP_USERNAME
    msg['To'] = to_email
    msg['Subject'] = "OTP Verification"

    # Email body
    body = f"Your OTP for signup: {otp}"
    msg.attach(MIMEText(body, 'plain'))

    # Initialize SMTP server
    try:
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)

        # Enable STARTTLS if supported
        try:
            server.starttls()
        except smtplib.SMTPNotSupportedError:
            print("STARTTLS extension not supported by server.")

        # Since the account does not require password authentication, the login step is skipped

        # Convert message to a string and send
        text = msg.as_string()
        server.sendmail(SMTP_USERNAME, to_email, text)

    except Exception as e:
        print(f"Error sending OTP email: {e}")

    finally:
        # Quit the server
        server.quit()


# Dummy database for storing tokens
user_tokens = {}

def fetch_departments_from_database():
    # Connect to the database (replace 'your_database.db' with your actual database)
    conn=pyodbc.connect('DRIVER={SQL Server};SERVER=LTVLCL62751\SQLEXPRESS;DATABASE=Sample;')
    cursor = conn.cursor()

    # Execute a query to fetch departments from the dept_master table
    cursor.execute("SELECT dept FROM dept_master")
    
    # Fetch all rows and close the connection
    departments = cursor.fetchall()
    conn.close()

    # Return the list of departments
    return [dept[0] for dept in departments]

@app.route('/', methods=['GET', 'POST'])
def index():
    return render_template("index.html")

@app.route('/request_reference')
def requestreference():
    employee_id=session.get('employee_id')
    dept=session.get('dept')
    print(dept)
    person=findperson(employee_id)
    return render_template("request_reference.html",dept=dept,employee_id=employee_id,person=person)

@app.route('/fetch_level_data',methods=['post'])
def fetch_level_data():
    policy=request.form['policy']
    cursor.execute('select level_number,level1_number,level1_1,level1_2,level1_3,level1_4,level1_5,level1_6,level1_7,level2,level3,level4,level5 from policy_master where policy=?',(policy))
    q=cursor.fetchone()
    level_data={}
    level_data['levels']=q[0]
    level_data['numsub']=q[1]
    level_data['level1_1']=get_user_mergeddata(q[2])
    level_data['level1_2']=get_user_mergeddata(q[3])
    level_data['level1_3']=get_user_mergeddata(q[4])
    level_data['level1_4']=get_user_mergeddata(q[5])
    level_data['level1_5']=get_user_mergeddata(q[6])
    level_data['level1_6']=get_user_mergeddata(q[7])
    level_data['level1_7']=get_user_mergeddata(q[8])
    level_data['level2']=get_user_mergeddata(q[9])
    level_data['level3']=get_user_mergeddata(q[10])
    level_data['level4']=get_user_mergeddata(q[11])
    level_data['level5']=get_user_mergeddata(q[12])
    employee_id=session.get('employee_id')
    cursor.execute("select name,dept,employee_id from users where status='Active' and employee_id <> ?",(employee_id))
    data = ['^'.join([str(row[0] or ''), str(row[1] or ''), str(row[2] or '')]) for row in cursor.fetchall()]
    
    cursor.execute("select name,category,external_id from users_external where status = 'Active'")
    external_users = ['^'.join([str(row[0] or ''), str(row[1] or ''), str(row[2] or '')]) for row in cursor.fetchall()]
    data.extend(external_users)
    level_data['users']=data
    return jsonify(level_data)


@app.route('/checkcategory',methods=['post'])
def checkcategory():
    #employee=request.form.get('employee_id')
    category=request.form['categoryname']
   
    cursor.execute("select * from category where category_name=?",(category))
    #cursor.execute("select * from category_master where name=? or level1=? or level2=? or level3=? or level4=? or level5=?",(name,name,name,name,name,name))
    q=cursor.fetchone()
    if q:
        return jsonify({'found':'1'})
    else:
        return jsonify({'found':'0'})
@app.route('/checkcategory1',methods=['post'])
def checkcategory1():
    #employee=request.form.get('employee_id')
    category=request.form['category']
   
    cursor.execute("select * from category where category_name=?",(category))
    #cursor.execute("select * from category_master where name=? or level1=? or level2=? or level3=? or level4=? or level5=?",(name,name,name,name,name,name))
    q=cursor.fetchone()
    if q:
        return jsonify({'found':'1'})
    else:
        return jsonify({'found':'0'})

@app.route('/request_policy')
def request_policy():
    if validate_token(session.get('employee_id'), session.get('token')):
        employee_id=session.get('employee_id')
        dept=session.get('dept')
        print(dept)
        person=findperson(employee_id)
        admin=findadmin(employee_id)
        q,p_count=penapp()
        update_count_cm()
        count1=session.get('count1')
        emps=userStat(employee_id)
        cursor.execute("select * from admin where employee_id=?",(employee_id))
        records2=cursor.fetchall()
        return render_template('create_policy.html',records2=records2,admins=admin,emps=emps,p_count=p_count,q=q,count1=count1,dept=dept,employee_id=employee_id,counts=admin,person=person)
    else:
        flash('Session expired. Please log in again.', 'error')
        return render_template("create_policy.html",show_expiry=True)
    
@app.route('/category_creation')
def category_creation():
    employee_id=session.get('employee_id')
    dept=session.get('dept')
    admin=findadmin(employee_id)
    person=findperson(employee_id)
    q,p_count=penapp()
    update_count_cm()
    count1=session.get('count1')
    emps=userStat(employee_id)
    return render_template('create_category.html',admins=admin,emps=emps,p_count=p_count,q=q,count1=count1)

@app.route('/hod_raised_req2',methods=['POST'])
def hod_raised_req2():
    category=request.form.get('category')
    employee_id=session.get('employee_id')
    dept=session.get('dept')
    cursor.execute('select * from category_master where dept=? and category=?',dept,category)
    record=cursor.fetchone()
    return render_template("hod_raised_req.html",dept=dept,employee_id=employee_id,category=category,record=record)


@app.route('/hod_raised_req')
def hod_raised_req():
    category='hi'
    record=()
    employee_id=session.get('employee_id')
    dept=session.get('dept')
    return render_template("hod_raised_req.html",dept=dept,employee_id=employee_id,category=category,record=record)

@app.route('/hod_raised_policy_req')   
def hod_raised_policy_req():
    dept=session.get('dept')
    cursor.execute("SELECT DISTINCT policy FROM policy_master WHERE dept = ? and stat=?", (dept,'Approved',))
    policies = [row[0] for row in cursor.fetchall()]
    cursor.execute("select distinct category_name from category where dept=? and stat=?",(dept,'Approved',))
    categories=[row[0] for row in cursor.fetchall()]
    print(categories)
    employee_id=session.get('employee_id')
    admin=findadmin(employee_id) 
    q,p_count=penapp()
    update_count_cm()
    count1=session.get('count1')
    emps=userStat(employee_id)
    return render_template('hod_select_policy.html',categories=categories,policies=policies,counts=admin,admins=admin,emps=emps,p_count=p_count,q=q,count1=count1)


@app.route('/hod_raised_policy_req2',methods=['POST'])
def hod_raised_policy_req2():
    policy=request.form.get('policy')
    print(policy)
    employee_id=session.get('employee_id')
    dept=session.get('dept')
    cursor.execute('select * from policy_master where dept=? and policy=?',dept,policy)
    record=cursor.fetchone()
    return render_template("hod_raised_policy_req.html",dept=dept,employee_id=employee_id,policy=policy,record=record)

@app.route('/myprofile')
def myprofile():
    if validate_token(session.get('employee_id'), session.get('token')):
        employee_id=session.get('employee_id')
        cursor.execute("Select * from users where employee_id=?",(employee_id))
        records=cursor.fetchall()
        cursor.execute("select ISps from users where employee_id=?",(employee_id))
        ISps=cursor.fetchone()[0]
        cursor.execute("select name from users where employee_id=?",(ISps))
        ISname=cursor.fetchone()[0]
        print(ISname)
        person=findperson(employee_id)
        admin=findadmin(employee_id) 
        q,p_count=penapp()
        update_count_cm()
        count1=session.get('count1')
        emps=userStat(employee_id)
        cursor.execute("select * from admin where employee_id=?",(employee_id))
        records2=cursor.fetchall()
        return render_template('myprofile.html',ISname=ISname,records2=records2,records=records,person=person,admins=admin,emps=emps,p_count=p_count,q=q,count1=count1)
    else:
        flash('Session expired. Please log in again.', 'error')
        return render_template("login.html", show_expiry=True)
def findadmin(employee_id):
    cursor.execute("select * from admin where employee_id=?",(employee_id))    
    admin= cursor.fetchall()
    print(admin)
    return admin
@app.route('/set_active_item', methods=['POST'])
def set_active_item():
    data = request.get_json()
    session['activeSidebarItem'] = data['activeItem']
    return jsonify(success=True)

@app.route('/get_active_item', methods=['GET'])
def get_active_item():
    return jsonify(activeItem=session.get('activeSidebarItem', None))

def userStat(employee_id):
    cursor.execute("select * from users where employee_id=?",(employee_id))
    emps=cursor.fetchall()
    return emps
@app.route('/logout')
def logout():
    print(session)
    if 'employee_id' in session:
        employee_id = session['employee_id']
        # Update token expiry time by moving it back by one hour
        cursor.execute("UPDATE users SET token_expiry = DATEADD(hour, -3, token_expiry) WHERE employee_id = ?", (employee_id,))
        conn.commit()
        session.clear()
    if 'activeSidebarItem' in session:
        session['activeSidebarItem']='home'
    return redirect(url_for('login'))
@app.route('/logout1')
def logout1():
    print(session)
    if 'email' in session:
        email = session['email']
        # Update token expiry time by moving it back by one hour
        cursor.execute("UPDATE users_external SET token_expiry = DATEADD(hour, -3, token_expiry) WHERE email = ?", (email,))
        conn.commit()
        session.clear()
    if 'activeSidebarItem' in session:
        session['activeSidebarItem']='home'
    return redirect(url_for('Others'))
@app.route('/home1')
def home1():
    if validate_token1(session.get('email'), session.get('token1')): 
        active_item='home'
        return render_template('external_users.html', active_item=active_item)
    else:
        flash('Session expired. Please log in again.', 'error')
        cursor.execute("SELECT category FROM category_external")
        categories=[row[0] for row in cursor.fetchall()]
        return render_template("Others.html", show_expiry=True,active_form='login',categories=categories)    
@app.route('/home')
def home():
    if validate_token(session.get('employee_id'), session.get('token')):
        employee_id=session.get('employee_id')
        print(employee_id)
        conn=pyodbc.connect('DRIVER={SQL Server};SERVER=LTVLCL62751\SQLEXPRESS;DATABASE=Sample;')
        cursor = conn.cursor()
        cursor.execute('select ishod, isIS from users where employee_id=?',(employee_id))
        #print(cursor.fetchone())
        q=cursor.fetchone()
        print(q)
        ishod=q[0]
        isIS=q[1]
        active_item= 'home'
        is_logged_in=session['employee_id']
        if ishod == 'yes' and isIS == 'yes':
            return redirect(url_for('hod_login',active_item=active_item,is_logged_in=is_logged_in))  # Redirect to HOD page

        elif ishod == 'no' and isIS == 'yes':
            return redirect(url_for('is_login',active_item=active_item))   # Redirect to IS page
        else:
            return redirect(url_for('emp_login',active_item=active_item))  # Redirect to Employee page
    else:
        flash('Session expired. Please log in again.', 'error')
        return render_template("login.html", show_expiry=True)
@app.route('/Others')
def Others():
    active_form = request.args.get('active', default='login')
    cursor.execute("SELECT category FROM category_external")
    #categories = cursor.fetchall()
    categories=[row[0] for row in cursor.fetchall()]
    # Render the signup form template with the categories
    if 'email' in session and 'token1' in session:
        returned_item=validate_token1(session.get('email'), session.get('token1'))
        print(returned_item)
        if returned_item:
            return redirect(url_for('external_users')) 
    print(categories)
    return render_template('Others.html',categories=categories,active_form=active_form)
@app.route('/external_users')
def external_users():
    if validate_token1(session.get('email'), session.get('token1')): 
        active_item='home'
        cursor.execute('select external_id,email from users_external where email=?',(session.get('email')))
        rec=cursor.fetchone()
        if rec:
            session['external_id']=rec[0]
        return render_template('external_users.html', active_item=active_item)
    else:
        flash('Session expired. Please log in again.', 'error')
        cursor.execute("SELECT category FROM category_external")
        categories=[row[0] for row in cursor.fetchall()]
        return render_template("Others.html", show_expiry=True,active_form='login',categories=categories)
@app.route('/hod_login')
def hod_login():
    if validate_token(session.get('employee_id'), session.get('token')):
        active_item = 'home'
        employee_id = session.get('employee_id')
        admin = findadmin(employee_id)
        if admin:
            if admin[0][1]=='1':
                session['role']='1'
            else:
                session['role']='0'
        else:
            session['role'] = ''
        q, p_count = penapp()
        update_count_cm()
        count1 = session.get('count1')
        emps = userStat(employee_id)
        cursor.execute("select * from admin where employee_id=?", (employee_id,))
        records2 = cursor.fetchall()
        return render_template('index1.html', active_item=active_item, admins=admin, emps=emps, p_count=p_count, q=q, count1=count1, records2=records2)
    else:
        flash('Session expired. Please log in again.', 'error')
        return render_template("login.html", show_expiry=True)

@app.route('/is_login')
def is_login():
    if validate_token(session.get('employee_id'), session.get('token')):
        active_item= 'home'
        employee_id=session.get('employee_id')
        admin=findadmin(employee_id) 
        if admin:
            if admin[0][1]=='1':
                session['role']='1'
            else:
                session['role']='0'
        else:
            session['role'] = ''
        cursor.execute("Select * from admin where employee_id=?",(employee_id,))
        counts= cursor.fetchall()
        count1=session.get('count1')
        update_count()
        emps=userStat(employee_id)
        cursor.execute("select * from admin where employee_id=?",(employee_id))
        records2=cursor.fetchall()
        return render_template('index1.html',records2=records2,admins=admin,emps=emps,count1=count1,active_item=active_item)
    else:
        flash('Session expired. Please log in again.', 'error')
        return render_template("login.html", show_expiry=True)
@app.route('/emp_login')
def emp_login():
    if validate_token(session.get('employee_id'), session.get('token')):
        active_item= 'home'
        employee_id=session.get('employee_id')
        admin=findadmin(employee_id) 
        if admin:
            if admin[0][1]=='1':
                session['role']='1'
            else:
                session['role']='0'
        else:
            session['role'] = ''
        cursor.execute("Select * from admin where employee_id=?",(employee_id,))
        counts= cursor.fetchall()
        emps=userStat(employee_id)
        cursor.execute("select * from admin where employee_id=?",(employee_id))
        records2=cursor.fetchall()
        return render_template('index1.html',active_item=active_item,records2=records2,admins=admin,counts=counts,emps=emps)
    else:
        flash('Session expired. Please log in again.', 'error')
        return render_template("login.html", show_expiry=True)
def validate_token1(email, token):
    
    if not email or not token:
        return False

    cursor.execute("SELECT token, token_expiry FROM users_external WHERE email = ?", (email,))
    l=cursor.fetchone()
    print(l)
    if l:
        stored_token, token_expiry_str = l
   
        token_expiry = datetime.strptime(token_expiry_str, '%b %d %Y %I:%M%p')  # Parse string to datetime
        print('stored')
        print(stored_token)
    
        print(token)
        if stored_token != token or token_expiry < datetime.now():
            return False

    return True
def validate_token(employee_id, token):
    if not employee_id or not token:
        return False

    cursor.execute("SELECT token, token_expiry FROM users WHERE employee_id = ?", (employee_id,))
    stored_token, token_expiry_str = cursor.fetchone()

    token_expiry = datetime.strptime(token_expiry_str, '%b %d %Y %I:%M%p')  # Parse string to datetime

    if stored_token != token or token_expiry < datetime.now():
        return False

    return True


@app.route('/check_user_exists')
def check_user_exists():
    employee_id = request.args.get('employee_id')
    email = request.args.get('email')

    # Check if the employee ID exists
    cursor.execute("SELECT COUNT(*) FROM users WHERE employee_id = ?", (employee_id,))
    employee_id_exists = cursor.fetchone()[0] > 0

    # Check if the email exists
    cursor.execute("SELECT COUNT(*) FROM users WHERE email = ?", (email,))
    email_exists = cursor.fetchone()[0] > 0

    # Return the result as JSON
    return jsonify({
        'existsID': employee_id_exists,
        'existsEmail': email_exists
    })

@app.route('/check_email_exists')
def check_email_exists():
    employee_id = request.args.get('employee_id')
    email = request.args.get('email')

    # Check if the new email exists for a different user
    cursor.execute("SELECT COUNT(*) FROM users WHERE email = ? AND employee_id != ?", (email, employee_id))
    email_exists = cursor.fetchone()[0] > 0
    print(email_exists)
    # Return the result as JSON
    return jsonify({
        'existsEmail': email_exists
    })
@app.route('/login_external', methods=['POST'])
def login_external():
    error_message1=None
    error_message2=None
    print("in login_external")
    
    print(session)
    
    if 'email' in session and 'token1' in session:
        returned_item=validate_token1(session.get('email'), session.get('token1'))
        print(returned_item)
        if returned_item:
            return redirect(url_for('external_users')) 
    
    if request.method == 'POST': 
        email = request.form['email']
        password = request.form['password1']
        print(email)
        print(password)
        conn=pyodbc.connect('DRIVER={SQL Server};SERVER=LTVLCL62751\SQLEXPRESS;DATABASE=Sample;')
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users_external WHERE email = ?", (email,))
        user = cursor.fetchone()
        cursor.execute("SELECT category FROM category_external")
    #categories = cursor.fetchall()
        categories=[row[0] for row in cursor.fetchall()]
        if user and user[5]=='Active':
            print("hai hai hii")
            stored_password_hash = user[4]
            if bcrypt.checkpw(password.encode('utf-8'), stored_password_hash):
                # Generate a unique token
                token = str(uuid.uuid4())
                expiry = datetime.now() + timedelta(hours=2)
                print(expiry)
                print(token)
                # Store token in the database
                conn=pyodbc.connect('DRIVER={SQL Server};SERVER=LTVLCL62751\SQLEXPRESS;DATABASE=Sample;')
                cursor = conn.cursor()
                cursor.execute("UPDATE users_external SET token = ?, token_expiry = ? WHERE email = ?", (token, expiry, email))
                conn.commit()
                conn.close()
                # Set session data
                session['email'] = email
                session['token1'] = token
                
                session['name'] = user[1]
                session['category_ext'] = user[0]
                session.permanent=True

                # Redirect to Employee page
                return redirect(url_for('external_users')) 
            else:
                error_message1 = "Invalid user/password."
                error_message2="Please check your credentials."
                
        else:
            error_message1 = "Invalid user/password."
            error_message2="Please check your credentials."
            
        return render_template("Others.html", error_message1=error_message1,error_message2=error_message2,active_form="login",categories=categories)
@app.route('/signup_external', methods=['GET','POST'])
def signup_external():
    # Get the form data
    error_message=None
    cursor.execute("SELECT category FROM category_external")
    #categories = cursor.fetchall()
    categories=[row[0] for row in cursor.fetchall()]
    if request.method == 'POST':
        category = request.form['selected_category']
        name = request.form['name']
        email = request.form['email1']
        mobile = request.form['mobile']
        password = request.form['password']
        if not is_strong_password(password):
            error_message = "Password is not strong enough. Please choose a stronger password."
            return render_template("Others.html", show_email=True,active_form='signup',categories=categories)
    # Insert the data into the database
        otp = str(random.randint(1000, 9999))
        session['email']=email
        print(otp)
        session['otp'] = otp  # Store OTP in session for verification
        print(session)
        send_otp_email(email, otp)
        print("hello")
        return render_template("otp_verification1.html", name=name, email=email,  password=password, mobile=mobile,category=category)

        #cursor.execute("INSERT INTO users_external (category, name, email, mobile, password) VALUES (?, ?, ?, ?, ?)", (category, name, email, phone_number, password))
        #conn.commit()
 
    # Redirect to the login form
    error_message1="Error in creating a new account"
    return render_template("Others.html",error_message1=error_message1,active_form='login',categories=categories)
@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'employee_id' in session and 'token' in session:
        if validate_token(session.get('employee_id'), session.get('token')):
            cursor.execute("select isHod, isIS from users where employee_id=?",(session['employee_id']))
            user_data1=cursor.fetchone()
            isHod=user_data1[0]
            isIS=user_data1[1]
            if isHod == 'yes' and isIS == 'yes':
                return redirect(url_for('hod_login'))  # Redirect to HOD page
            elif isHod == 'no' and isIS == 'yes':
                return redirect(url_for('is_login'))   # Redirect to IS page
            else:
                return redirect(url_for('emp_login'))

    error_message = None
    if request.method == 'POST':
        employee_id = request.form['employee_id']
        password = request.form['password']

        cursor.execute("SELECT * FROM users WHERE employee_id = ?", (employee_id,))
        user_data = cursor.fetchone()

        if user_data and user_data[9] == 'Active':
            stored_password_hash = user_data[4]
            if bcrypt.checkpw(password.encode('utf-8'), stored_password_hash):
                # Generate a unique token
                token = str(uuid.uuid4())
                expiry = datetime.now() + timedelta(days=30)

                # Store token in the database
                cursor.execute("UPDATE users SET token = ?, token_expiry = ? WHERE employee_id = ?", (token, expiry, employee_id))
                conn.commit()

                # Set session data
                session['employee_id'] = employee_id
                session['token'] = token
                session['emailid'] = user_data[2]
                session['name'] = user_data[1]
                session['dept'] = user_data[8]
                session['ISps'] = user_data[7]
                session.permanent = True

                if user_data[5] == 'yes' and user_data[6] == 'yes':
                    return redirect(url_for('hod_login'))  # Redirect to HOD page
                elif user_data[5] == 'no' and user_data[6] == 'yes':
                    return redirect(url_for('is_login'))   # Redirect to IS page
                else:
                    return redirect(url_for('emp_login'))  # Redirect to Employee page
            else:
                error_message = "Invalid user/password. Please check your credentials."
        else:
            error_message = "Your status is currently Inactive. Please contact Admin for more details."

    return render_template("login.html", error_message=error_message)

@app.route('/adminmoduser',methods=['post'])
def adminmoduser():
    if validate_token(session.get('employee_id'), session.get('token')):
 
        employee_id=request.form.get('employee_id')
        name=request.form.get('name')
        email=request.form.get('email')
        mobile=request.form.get('mobile')
        dept=request.form.get('dept')
        ishod=request.form.get('HOD')
        isIS=request.form.get('IS')
        isps=request.form.get('ISPS')
        newad=request.form.get('newad')
        cursor.execute("select employee_id from admin where employee_id=?",(employee_id))
        q=cursor.fetchone()
        if newad=='Yes'and not q:
            cursor.execute('Insert into admin(employee_id) values(?)',(employee_id))
            conn.commit()
        cursor.execute("update users set name=?,email=?,mobile=?,dept=?,ishod=?,isIS=?,ISps=? where employee_id=?",(name,email,mobile,dept,ishod,isIS,isps,employee_id))
        conn.commit()
        employee=session.get('employee_id')
        cursor.execute("select * from admin where employee_id=?",(employee))
        employee_id1=session.get('employee_id')
        cursor.execute("select * from admin where employee_id=?",(employee_id1))
 
        update_count_cm()
 
        return render_template("moduser1.html", show_popup=True,id=employee_id)
    else:
        flash('Session expired. Please log in again.', 'error')
        return render_template('moduser1.html',show_expiry=True)
    
@app.route('/newuser',methods=['POST'])
def newuser():
    if validate_token(session.get('employee_id'), session.get('token')):
        employee_id=request.form.get('employee_id')
        name=request.form.get('name')
        email=request.form.get('email')
        mobile=request.form.get('mobile')
        dept=request.form.get('department')
        ishod=request.form.get('HOD')
        isIS=request.form.get('IS')
        isps=request.form.get('ISPS')
        newad=request.form.get('newad')
        conn=pyodbc.connect('DRIVER={SQL Server};SERVER=LTVLCL62751\SQLEXPRESS;DATABASE=Sample;')
 
        cursor = conn.cursor()
        if newad=='Yes':
            cursor.execute('Insert into admin(employee_id) values(?)',(employee_id))
            conn.commit()
        cursor.execute('Insert into users(employee_id,name,email,mobile,password,ishod,isIS,dept,ISps) values(?,?,?,?,?,?,?,?,?)',(employee_id,name,email,mobile,None,ishod,isIS,dept,isps))
        conn.commit()
        employee_id1=session.get('employee_id')
        cursor.execute("select * from admin where employee_id=?",(employee_id1))
        return render_template("newuser.html", show_popup=True)
    else:
        flash('Session expired. Please log in again.', 'error')
        return render_template('newuser.html',show_expiry=True)
@app.route('/add_new_user')
def add_new_user():
    if validate_token(session.get('employee_id'), session.get('token')):
        r=session.get('role')
        if r=='0' or r=='1':
            employee_id=session.get('employee_id')
            person=findperson(session['employee_id'])
            admin=findadmin(session['employee_id'])
            q,p_count=penapp()
            update_count_cm()
            count1=session.get('count1')
            emps=userStat(employee_id)
            departments = fetch_departments_from_database()
            cursor.execute("select * from admin where employee_id=?",(employee_id))
            records2=cursor.fetchall()
            return render_template('newuser.html',records2=records2,person=person,counts=admin,admins=admin,emps=emps,p_count=p_count,q=q,count1=count1,departments=departments)
        else:
            active_item = 'home'
            employee_id=session.get('employee_id')
            person=findperson(session['employee_id'])
            admin=findadmin(session['employee_id'])
            q, p_count = penapp()
            update_count_cm()
            count1 = session.get('count1')
            emps = userStat(employee_id)
            cursor.execute("select * from admin where employee_id=?", (employee_id,))
            records2 = cursor.fetchall()
            return render_template('index1.html',show_adminpopup=True,active_item=active_item, admins=admin, emps=emps, p_count=p_count, q=q, count1=count1, records2=records2,person=person)
    else:
        flash('Session expired. Please log in again.', 'error')
        return render_template('login.html',show_expiry=True)
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ['xlsx', 'xls']
 
@app.route('/upload_bulk_users', methods=['POST'])
def upload_bulk_users():
    if 'file' not in request.files:
        flash('No file part', 'error')
        return redirect(request.url)
 
    file = request.files['file']
 
    if file.filename == '':
        flash('No selected file', 'error')
        return redirect(request.url)
 
    if file and allowed_file(file.filename):
        df = pd.read_excel(file)
        conn = pyodbc.connect('DRIVER={SQL Server};SERVER=LTVLCL62751\SQLEXPRESS;DATABASE=Sample;')
        cursor = conn.cursor()
 
        for index, row in df.iterrows():
            emp_id = int(row['Employee ID'])
            employee_id=str(emp_id)
            cursor.execute('SELECT COUNT(*) FROM users WHERE employee_id = ?', (employee_id,))
            if cursor.fetchone()[0] > 0:
                # Employee with this employee_id already exists, skip insertion
                continue
            name = row['Name']
            email = row['Email']
            mobile = row['Mobile']
           
            if pd.notna(mobile):  # Check if mobile is not NaN
                mobile = str(int(float(mobile)))
            dept = row['Department']
            ishod = row['Is HOD']
            isIS = row['Is IS']
            try:
                isp = int(row['IS PS No'])  # Convert to integer if not NaN
                isps=str(isp)
            except ValueError:
                isps = None  # Set to None (NULL) if NaN
            newad = row['Make Admin?'] if 'newad' in df.columns else 'No'  # Default to 'No' if column not found
 
            cursor.execute('INSERT INTO users (employee_id, name, email, mobile, ishod, isIS, dept, ISps, password) VALUES (?, ?, ?, ?, ?, ?, ?, ?, NULL)',
               (str(employee_id), str(name), str(email), str(mobile), str(ishod), str(isIS), str(dept), str(isps)))
            conn.commit()
           
            if newad == 'Yes':
                cursor.execute('Insert into admin(employee_id) values(?)',(employee_id))
                conn.commit()
 
        conn.close()
        flash('File uploaded successfully', 'success')
        return redirect(url_for('add_new_user'))
    else:
        flash('Invalid file format', 'error')
        return redirect(request.url)
@app.route('/adminpage')
def adminpage():
    employee_id=session.get('employee_id')
    cursor.execute("select * from admin where employee_id=?",(employee_id))
    records=cursor.fetchall()
    person=findperson(employee_id)
    admin=findadmin(employee_id)
    q,p_count=penapp()
    update_count_cm()
    count1=session.get('count1')
    emps=userStat(employee_id)
    return render_template('adminindex.html',records=records,person=person,counts=admin,admins=admin,emps=emps,p_count=p_count,q=q,count1=count1)
@app.route('/resetpwd')
def resetpwd():
    name=session.get('name')
    cursor.execute("select name from users_external where status='Active'")
    data=[row[0] for row in cursor.fetchall()]
    print(data)
    if name in data:
        if validate_token1(session.get('email'), session.get('token1')):
            isexternal='yes'
            admin=[]
            q,p_count=penapp()
            update_count_cm()
            count1=session.get('count1')
            emps=[]
            return render_template('resetpwd.html',isexternal=isexternal,counts=admin,admins=admin,emps=emps,p_count=p_count,q=q,count1=count1)
        else:
            flash('Session expired. Please log in again.', 'error')
            cursor.execute("SELECT category FROM category_external")
            categories=[row[0] for row in cursor.fetchall()]
            return render_template("Others.html", show_expiry=True,active_form='login',categories=categories)
    else:
        if validate_token(session.get('employee_id'), session.get('token')):
            employee_id=session['employee_id']
            person=findperson(employee_id)
            admin=findadmin(employee_id)
            q,p_count=penapp()
            update_count_cm()
            count1=session.get('count1')
            emps=userStat(employee_id)
            cursor.execute("select * from admin where employee_id=?",(employee_id))
            records2=cursor.fetchall()
            q=cursor.execute("SELECT * FROM users WHERE employee_id=?", (employee_id,))
            r=q.fetchone()
            ishod= r[5]
            isIS=r[6]
            isexternal='no'
            return render_template('resetpwd.html',isexternal=isexternal,ishod=ishod,isIS=isIS,records2=records2,counts=admin,person=person,admins=admin,emps=emps,p_count=p_count,q=q,count1=count1)
        else:
            flash('Session expired. Please log in again.', 'error')
            return render_template("login.html", show_expiry=True)
@app.route('/resetpwd1', methods= ['POST'])
def resetpwd1():
    name=session.get('name')
    cursor.execute("select name from users_external where status='Active'")
    data=[row[0] for row in cursor.fetchall()]
    print(data)
    if name in data:
        if validate_token1(session.get('email'), session.get('token1')):
            isexternal='yes'
            email=session.get('email')
            cursor.execute("select password from users_external where email=?",(email,))
            password=cursor.fetchone()[0]
            pwd=request.form.get('current_password')
            newpwd=request.form.get('new_password')
            hashed_password = bcrypt.hashpw(newpwd.encode('utf-8'), bcrypt.gensalt())
            repwd=request.form.get('repassword')
            if bcrypt.checkpw(pwd.encode('utf-8'), password):
                if pwd != newpwd:
                    if newpwd==repwd:
                        cursor.execute("update users_external set password=? where email=?",(hashed_password,email,))
                        conn.commit()
                        return render_template("resetpwd.html",isexternal=isexternal, show_popup=True)
                    else:
                        return render_template("resetpwd.html", isexternal=isexternal,show_passwordmatch=True)
                else:
                    return render_template("resetpwd.html",isexternal=isexternal,show_same=True)
            else:
                return render_template("resetpwd.html",isexternal=isexternal,show_oldpassword=True)
        else:
            flash('Session expired. Please log in again.', 'error')
            cursor.execute("SELECT category FROM category_external")
            categories=[row[0] for row in cursor.fetchall()]
            return render_template("Others.html", show_expiry=True,active_form='login',categories=categories) 
                
    else:
        if validate_token(session.get('employee_id'), session.get('token')):
            isexternal='no'
            employee_id=session.get('employee_id')
            dept=session.get('dept')
            cursor.execute("select password from users where employee_id=?",(employee_id,))
            password=cursor.fetchone()[0]
            pwd=request.form.get('current_password')
            newpwd=request.form.get('new_password')
            hashed_password = bcrypt.hashpw(newpwd.encode('utf-8'), bcrypt.gensalt())
            repwd=request.form.get('repassword')
            print(employee_id)
            print(password)
            print(pwd)
            print(hashed_password)
            print(newpwd)
            print(repwd)
            if bcrypt.checkpw(pwd.encode('utf-8'), password):
                if pwd != newpwd:
                    if newpwd==repwd:
                        cursor.execute("update users set password=? where employee_id=?",(hashed_password,employee_id,))
                        conn.commit()
                        q=cursor.execute("SELECT * FROM users WHERE employee_id=?", (employee_id,))
                        r=q.fetchone()
        
                        # Fetch the HOD email for the selected department
                        p=cursor.execute('SELECT email FROM users WHERE ishod = ? AND dept = ?', ('yes', dept))
                        hod_email = p.fetchone()
                        ishod= r[5]
                        isIS=r[6]
                        return render_template("resetpwd.html",isexternal=isexternal, show_popup=True)
                    else:
                        return render_template("resetpwd.html",isexternal=isexternal, show_passwordmatch=True)
                else:
                    return render_template("resetpwd.html",isexternal=isexternal,show_same=True)
            else:
                return render_template("resetpwd.html",isexternal=isexternal,show_oldpassword=True)
            '''if bcrypt.checkpw(pwd.encode('utf-8'), password) and newpwd==repwd:
                cursor.execute("update users set password=? where employee_id=?",(hashed_password,employee_id,))
                conn.commit()
                q=cursor.execute("SELECT * FROM users WHERE employee_id=?", (employee_id,))
                r=q.fetchone()
    
            # Fetch the HOD email for the selected department
                p=cursor.execute('SELECT email FROM users WHERE ishod = ? AND dept = ?', ('yes', dept))
                hod_email = p.fetchone()
                ishod= r[5]
                isIS=r[6]
                return render_template("resetpwd.html", show_popup=True)
            else:
                flash("wrong credentials entered")
                q=cursor.execute("SELECT * FROM users WHERE employee_id=?", (employee_id,))
                r=q.fetchone()
    
            # Fetch the HOD email for the selected department
                p=cursor.execute('SELECT email FROM users WHERE ishod = ? AND dept = ?', ('yes', dept))
                hod_email = p.fetchone()
                ishod= r[5]
                isIS=r[6]
                if ishod == 'yes' and isIS == 'yes':
                    return redirect(url_for('hod_login'))  
                elif ishod == 'no' and isIS == 'yes':
                    return redirect(url_for('is_login'))  
                else:
                    return redirect(url_for('emp_login'))'''
        else:
            flash('Session expired. Please log in again.', 'error')
            return render_template("login.html", show_expiry=True)        

def penapp():
    dept = session.get('dept')
    q=0
    p_count=0
    return q, p_count

def update_count_cm():
    session['count']=0
def generate_reference_number():
   
    while True:
 
   
        # Get the current datetime in the desired format
       current_datetime = datetime.now().strftime("%Y%m%d%H%M%S")
       
        # Create the reference number in the format "DAS_departmentname_PSNo_Datetime"
       reference_number = f"DAS_{session.get('dept')}_{session.get('employee_id')}_{current_datetime}"
       
       cursor.execute("SELECT COUNT(*) FROM approved_records WHERE refno = ?", (reference_number,))
 
 
 
       count = cursor.fetchone()[0]
 
       if count == 0:
            return reference_number
       
@app.route('/Hod_policy_submit',methods=['POST'])
def Hod_policy_submit():
    employee_id = session.get('employee_id')
    policy = request.form.get('policy')
    category = request.form.get('category')
    subject = request.form.get('subject')
    body = request.form.get('body')
    cost = request.form.get('cost')
    travel = request.form.get('travel')
    dept=session.get('dept')
    name=session.get('name')
    levels = int(request.form['levels'])
    level_values = [request.form['level' + str(i + 1)] for i in range(levels)]
    level_values += [''] * (5 - levels)
    level_number=levels
    refno=generate_reference_number()
    conn=pyodbc.connect('DRIVER={SQL Server};SERVER=LTVLCL62751\SQLEXPRESS;DATABASE=Sample;')

    cursor = conn.cursor()
    
    cursor.execute('SELECT COUNT(*) FROM policy_master')
    count_result = cursor.fetchone()
    count = count_result[0]  # Extract the count from the result
    print(count)

    if count != 0:
        cursor.execute("select policy from policy_master where policy=? and dept=?",(policy,dept))
        print(policy,dept)
        q=cursor.fetchall()
        print(q)
        if policy not in q:
            conn=pyodbc.connect('DRIVER={SQL Server};SERVER=LTVLCL62751\SQLEXPRESS;DATABASE=Sample;')
            cursor = conn.cursor()
            cursor.execute('INSERT INTO policy_master (employee_id, policy, dept, name, level_number, level1, level2, level3, level4, level5) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
                    (employee_id, policy, dept, name,level_number) + tuple(level_values))

            conn.commit()
            cursor.execute("select category_name from category where category_name=?",(category))
            p=cursor.fetchall()
            if category not in p:
                cursor.execute('INSERT INTO category (employee_id, category_name, dept) VALUES (?, ?, ?)',(employee_id, category, dept))
                conn.commit()
            now = datetime.now()
            dt_string = now.strftime("%d/%m/%Y %H:%M:%S")
            cursor.execute('INSERT INTO approved_policy_records (refno, employee_id, policy,category, dept, name, level_number, subject, body, cost, travel, createdon,level1, level2, level3, level4, level5) VALUES (?, ?,?,?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?,?)',
                                (refno, employee_id, policy,category, dept, name, level_number, subject, body, cost, travel,dt_string) + tuple(level_values))
            conn.commit()
    
            return redirect(url_for('hod_raised_policy_req'))
        else:
            flash("existing record found")
            now = datetime.now()
            dt_string = now.strftime("%d/%m/%Y %H:%M:%S")
            cursor.execute('INSERT INTO approved_policy_records (refno, employee_id, policy,category, dept, name, level_number, subject, body, cost, travel,createdon,level1, level2, level3, level4, level5) VALUES (?, ?, ?,?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?,?)',
                                (refno, employee_id, policy,category, dept, name, level_number, subject, body, cost, travel,dt_string) + tuple(level_values))
            conn.commit()
            return redirect(url_for('hod_raised_policy_req'))
    else:
        conn=pyodbc.connect('DRIVER={SQL Server};SERVER=LTVLCL62751\SQLEXPRESS;DATABASE=Sample;')

        cursor = conn.cursor()
        cursor.execute('INSERT INTO policy_master (employee_id, policy, dept, name, level_number, level1, level2, level3, level4, level5) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
                    (employee_id, policy, dept, name,level_number) + tuple(level_values))

        conn.commit()
        cursor.execute("select category_name from category where category_name=?",(category))
        p=cursor.fetchone()
        if category not in p:
            cursor.execute('INSERT INTO category (employee_id, category_name, dept) VALUES (?, ?, ?)',(employee_id, category, dept))
            conn.commit()
        now = datetime.now()
        dt_string = now.strftime("%d/%m/%Y %H:%M:%S")

        cursor.execute('INSERT INTO approved_policy_records (refno, employee_id, policy,category, dept, name, level_number, subject, body, cost, travel,createdon,level1, level2, level3, level4, level5,createdon) VALUES (?, ?, ?,?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?,?)',
                                (refno, employee_id, policy,category, dept, name, level_number, subject, body, cost, travel,dt_string) + tuple(level_values))
        conn.commit()
        return redirect(url_for('hod_raised_policy_req'))
    
@app.route('/fetch_category_data',methods=['POST'])
def fetch_category_data():
    category=request.form.get('category')
    q=()
    cursor.execute("select category from category_master where category=?",(category))
    q=cursor.fetchone()
    print(q)
    if q is not None:
        if category in q:
        
            return jsonify({'cat':1})
    else:
        return jsonify({'cat':0})
       
@app.route('/fetch_policy_data',methods=['POST'])
def fetch_policy_data():
    policy=request.form.get('policy')
    q=()
    cursor.execute("select policy,level_number,level1,level2,level3,level4,level5 from policy_master where policy=?",(policy))
    q=cursor.fetchone()
    print(q)
    if q is not None:
        if policy in q:
            
            return jsonify({'pol':1,'level_number':q[1],'Level1':q[2],'Level2':q[3],'Level3':q[4],'Level4':q[5],'Level5':q[6]})
    else:
        return jsonify({'pol':0})
       
@app.route('/Hod_submit',methods=['POST'])
def Hod_submit():
    employee_id = session.get('employee_id')
    category = request.form.get('category')
    subject = request.form.get('subject')
    body = request.form.get('body')
    cost = request.form.get('cost')
    travel = request.form.get('travel')
    dept=session.get('dept')
    name=session.get('name')
    levels = int(request.form['levels'])
    level_values = [request.form['level' + str(i + 1)] for i in range(levels)]
    level_values += [''] * (5 - levels)
    level_number=levels
    refno=generate_reference_number()
    conn=pyodbc.connect('DRIVER={SQL Server};SERVER=LTVLCL62751\SQLEXPRESS;DATABASE=Sample;')

    cursor = conn.cursor()
    
    cursor.execute('SELECT COUNT(*) FROM category_master')
    count_result = cursor.fetchone()
    count = count_result[0]  # Extract the count from the result
    print(count)

    if count != 0:
        cursor.execute("select category from category_master where category=? and dept=?",(category,dept))
        q=cursor.fetchone()
        if category not in q:
            conn=pyodbc.connect('DRIVER={SQL Server};SERVER=LTVLCL62751\SQLEXPRESS;DATABASE=Sample;')

            cursor = conn.cursor()
            cursor.execute('INSERT INTO category_master (employee_id, category, dept, name, level_number, level1, level2, level3, level4, level5) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
                    (employee_id, category, dept, name,level_number) + tuple(level_values))
            conn.commit()

            cursor.execute('INSERT INTO approved_records (refno, employee_id, category, dept, name, level_number, subject, body, cost, travel, level1, level2, level3, level4, level5) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
                                (refno, employee_id, category, dept, name, level_number, subject, body, cost, travel) + tuple(level_values))
            conn.commit()
    
            return redirect(url_for('hod_login'))
        else:
            cursor.execute('INSERT INTO approved_records (refno, employee_id, category, dept, name, level_number, subject, body, cost, travel, level1, level2, level3, level4, level5) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
                                (refno, employee_id, category, dept, name, level_number, subject, body, cost, travel) + tuple(level_values))
            conn.commit()
            return redirect(url_for('hod_login'))
    else:
        conn=pyodbc.connect('DRIVER={SQL Server};SERVER=LTVLCL62751\SQLEXPRESS;DATABASE=Sample;')

        cursor = conn.cursor()

        cursor.execute('INSERT INTO approved_records (refno, employee_id, category, dept, name, level_number, subject, body, cost, travel, level1, level2, level3, level4, level5) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
                                (refno, employee_id, category, dept, name, level_number, subject, body, cost, travel) + tuple(level_values))
        conn.commit()
        return redirect(url_for('hod_login'))

@app.route('/checkstatus',methods=['post'])
def checkstatus():
    #employee=request.form.get('employee_id')
    employee=request.form['employee_id']
    print(employee)
    cursor.execute("select name from users where employee_id=?",(employee))
    p=cursor.fetchone()
    print(p)
    name=p[0]
    cursor.execute("select * from category_master where name=? or level1=? or level2=? or level3=? or level4=? or level5=?",(name,name,name,name,name,name))
    q=cursor.fetchone()
    if q:
        return jsonify({'found':'yes'})
    else:
        return jsonify({'found':'no'})
    
@app.route('/category_submit',methods=['POST'])
def category_submit():
    employee_id=session['employee_id']
    cursor.execute('select * from users where employee_id=?',(employee_id))
    r=cursor.fetchone()
    dept=session['dept']
    name=session['name']
    category=request.form['categoryname']
    cursor.execute('SELECT COUNT(*) FROM category')
    count_result = cursor.fetchone()
    count = count_result[0]  # Extract the count from the result
    print(count)
    cursor.execute('Insert into category(employee_id,category_name,dept,name) values (?,?,?,?)',(employee_id,category,dept,name))
    conn.commit()
    return redirect("/category_creation")
    
@app.route('/submit', methods=['POST'])
def submit():
    employee_id = session.get('employee_id')
    category = request.form['category']
    dept=session.get('dept')
    name=session.get('name')
    levels = int(request.form['levels'])
    level_values = [request.form['level' + str(i + 1)] for i in range(levels)]
    level_values += [''] * (5 - levels)
    level_number=levels

    cursor.execute('SELECT COUNT(*) FROM category_master')
    count_result = cursor.fetchone()
    count = count_result[0]  # Extract the count from the result
    print(count)

    if count != 0:
        cursor.execute('Select category from category_master where category=? and dept=? ',(category,dept))
        q=cursor.fetchone()
        print(q)
        if q is None:
        

            # Insert data into the employees table
            cursor.execute('INSERT INTO category_master (employee_id, category, dept, name, level_number, level1, level2, level3, level4, level5) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
                    (employee_id, category, dept, name,level_number) + tuple(level_values))

            conn.commit()

            q=cursor.execute("SELECT * FROM users WHERE employee_id=?", (employee_id,))
            r=q.fetchone()

            # Fetch the HOD email for the selected department
            p=cursor.execute('SELECT email FROM users WHERE ishod = ? AND dept = ?', ('yes', dept))
            hod_email = p.fetchone()
    
            if hod_email:
                send_email(hod_email[0],employee_id, category, dept)
        
            ishod= r[5]
            isIS=r[6]
            if ishod == 'yes' and isIS == 'yes':
                return redirect(url_for('hod_login'))  # Redirect to HOD page
            elif ishod == 'no' and isIS == 'yes':
                return redirect(url_for('is_login'))   # Redirect to IS page
            else:
                return redirect(url_for('emp_login'))  # Redirect to Employee page
        else:
            flash("Existing category found")
            return render_template('login.html')

    else:
        cursor.execute('INSERT INTO category_master (employee_id, category, dept, name, level_number, level1, level2, level3, level4, level5) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
                    (employee_id, category, dept, name,level_number) + tuple(level_values))

        conn.commit()

        q=cursor.execute("SELECT * FROM users WHERE employee_id=?", (employee_id,))
        r=q.fetchone()

        # Fetch the HOD email for the selected department
        p=cursor.execute('SELECT email FROM users WHERE ishod = ? AND dept = ?', ('yes', dept))
        hod_email = p.fetchone()
    
        if hod_email:
            send_email(hod_email[0],employee_id, category, dept)
        
        ishod= r[5]
        isIS=r[6]
        if ishod == 'yes' and isIS == 'yes':
            return redirect(url_for('hod_login'))  # Redirect to HOD page
        elif ishod == 'no' and isIS == 'yes':
            return redirect(url_for('is_login'))   # Redirect to IS page
        else:
            return redirect(url_for('emp_login'))
@app.route('/policy_submit', methods=['POST'])
def policy_submit():
    if validate_token(session.get('employee_id'), session.get('token')):
    # Extract data from the form fields
        route= request.form['policy']
        dept = request.form['department']
        employee_id = session.get('employee_id')
        name=session.get('name')
        levels = int(request.form['levels'])
        now = datetime.now()
        dt_string = now.strftime("%d/%m/%Y %H:%M:%S")
   
    # Extract data for each level and sub-level
        level_data = []
        for i in range(1, levels + 1):
            level = request.form.get('level{}'.format(i))
            print(level)
            if i==1:
                sub_levels = request.form['numsub']
                sub_levels=int(sub_levels)
                sub_level_data = []
                for j in range(1, sub_levels + 1):
                    if i==1:
                        sub_level = request.form.get('sublevel{}SubLevel{}'.format(i, j))
                        sub_level_data.append(sub_level)
           
            else:
                level_data.append(level)
 
    # Now you can use the extracted data as needed
    # For example, you can print it or store it in a database
        print(sub_levels)
        print(sub_level_data)
        level_data += [''] * (5 - levels)
        sub_level_data += [''] * (7 - sub_levels)
        print(level_data)
        print(sub_level_data)
        
        nresult=level_data+sub_level_data

        result=list(filter(None,nresult))
        set_result=set(result)
        if len(result)!=len(set(result)):
            return render_template('create_policy.html',show_dup=True)
  
        level_data = [row.split('^')[2] if len(row.split('^')) > 2 else '' for row in level_data]
        sub_level_data=[row.split('^')[2] if len(row.split('^')) > 2 else '' for row in sub_level_data]
        cursor.execute('insert into policy_master (employee_id,name,dept,policy,createdon,level_number,level1_number,level2,level3,level4,level5) values (?,?,?,?,?,?,?,?,?,?,?)',(employee_id,name,dept,route,dt_string,levels,sub_levels)+tuple(level_data))
        cursor.commit()
        cursor.execute('update policy_master set level1_1=?,level1_2=?,level1_3=?,level1_4=?,level1_5=?,level1_6=?,level1_7=?  where policy=? and employee_id =?',tuple(sub_level_data) + (route,employee_id))
        cursor.commit()
        return render_template('create_policy.html',show_popup=True)
    else:
        flash('Session expired. Please log in again.', 'error')
        return render_template('login.html', show_expiry=True)
    
config = pdfkit.configuration(wkhtmltopdf=r'D:\wkhtmltopdf\bin\wkhtmltopdf.exe')
        
@app.route('/category_master_history')
def category_master_history():
    employee_id = session.get('employee_id')
    dept = session.get('dept')
    cursor.execute("SELECT * FROM category WHERE dept = ? and stat is not null", (dept,))
    records = cursor.fetchall()
    admin=findadmin(employee_id)
    q,p_count=penapp()
    update_count_cm()
    count1=session.get('count1')
    emps=userStat(employee_id)
    cursor.execute("select * from admin where employee_id=?",(employee_id))
    records2=cursor.fetchall()
    return render_template('category_master_history.html',records2=records2,records=records,counts=admin,admins=admin,emps=emps,p_count=p_count,q=q,count1=count1)
@app.route('/check_route',methods=['post'])
def check_route():
    policy=request.form['policy']
    conn=pyodbc.connect('DRIVER={SQL Server};SERVER=LTVLCL62751\SQLEXPRESS;DATABASE=Sample;')
    cursor = conn.cursor()
    employee_id = session['employee_id']
    cursor.execute("select * from policy_master where policy=? and employee_id=?",(policy,employee_id))
    q=cursor.fetchall()
    print(q)
    if q:
        return jsonify({'found':'1'})
    else:
        return jsonify({'found':'0'})
    
@app.route('/policy_master_history')
def policy_master_history():
    employee_id = session.get('employee_id')
    dept=session.get('dept')
    cursor.execute("SELECT * FROM policy_master WHERE(dept = ? or employee_id=? ) and stat is not null", (dept,employee_id) )
    records = cursor.fetchall()
    admin=findadmin(employee_id)
    q,p_count=penapp()
    update_count_cm()
    count1=session.get('count1')
    emps=userStat(employee_id)
    return render_template('policy_master_history.html',records=records,counts=admin,admins=admin,emps=emps,p_count=p_count,q=q,count1=count1)


@app.route('/download_approved_records',methods=['POST'])
def download_approved_records():
    name=session.get('name')
    cursor.execute("select name from users_external where status='Active'")
    data=[row[0] for row in cursor.fetchall()]
    print(data)
    if name in data:
        if validate_token1(session.get('email'), session.get('token1')):
            cursor.execute("select level1_1,level1_2,level1_3,level1_4,level1_5,level1_6,level1_7,level2,level3,level4,level5, L1_1A, L1_2A, L1_3A, L1_4A, L1_5A, L1_6A, L1_7A, L2A, L3A, L4A, L5A,refno,employee_id,name,category,policy,subject,dept from approved_policy_records")
            records=cursor.fetchall()
            name=session.get('name')
            rec=[]
            count=0
            for record in records:
                level1_1=record[0]
                level1_2=record[1]
                level1_3=record[2]
                level1_4=record[3]
                level1_5=record[4]
                level1_6=record[5]
                level1_7=record[6]
                level2=record[7]
                level3=record[8]
                level4=record[9]
                level5=record[10]
                L1_1A=record[11]
                L1_2A=record[12]
                L1_3A=record[13]
                L1_4A=record[14]
                L1_5A=record[15]
                L1_6A=record[16]
                L1_7A=record[17]
                L2_A=record[18]
                L3_A=record[19]
                L4_A=record[20]
                L5_A=record[21]
                if (name==level1_1) and (L1_1A=='Approved'):
                    temp=[record[22],record[23],record[24],record[25],record[26],record[27],record[28]]
                    rec.append(temp)
                elif (name==level1_2) and (L1_2A=='Approved'):
                    temp=[record[22],record[23],record[24],record[25],record[26],record[27],record[28]]
                    rec.append(temp)
                elif (name==level1_3) and (L1_3A=='Approved'):
                    temp=[record[22],record[23],record[24],record[25],record[26],record[27],record[28]]
                    rec.append(temp)
                elif (name==level1_4) and (L1_4A=='Approved'):
                    temp=[record[22],record[23],record[24],record[25],record[26],record[27],record[28]]
                    rec.append(temp)
                elif (name==level1_5) and (L1_5A=='Approved'):
                    temp=[record[22],record[23],record[24],record[25],record[26],record[27],record[28]]
                    rec.append(temp)
                elif (name==level1_6) and (L1_6A=='Approved'):
                    temp=[record[22],record[23],record[24],record[25],record[26],record[27],record[28]]
                    rec.append(temp)
                elif (name==level1_7) and (L1_7A=='Approved'):
                    temp=[record[22],record[23],record[24],record[25],record[26],record[27],record[28]]
                    rec.append(temp)
                elif (name==level2) and (L2_A=='Approved'):
                    temp=[record[22],record[23],record[24],record[25],record[26],record[27],record[28]]
                    rec.append(temp)
                elif (name==level3) and (L3_A=='Approved'):
                    temp=[record[22],record[23],record[24],record[25],record[26],record[27],record[28]]
                    rec.append(temp)
                elif (name==level4) and (L4_A=='Approved'):
                    temp=[record[22],record[23],record[24],record[25],record[26],record[27],record[28]]
                    rec.append(temp)
                elif (name==level5) and (L5_A=='Approved'):
                    temp=[record[22],record[23],record[24],record[25],record[26],record[27],record[28]]
                    rec.append(temp)
                count+=1
            html_content=render_template('view_approved_records1.html',rec=rec)   
            pdfkit.from_string(html_content,'output.pdf',configuration=config)
            return send_file('output.pdf', as_attachment=True) 
        else:
            flash('Session expired. Please log in again.', 'error')
            cursor.execute("SELECT category FROM category_external")
            categories=[row[0] for row in cursor.fetchall()]
            return render_template("Others.html", show_expiry=True,active_form='login',categories=categories)
    else:
        if validate_token(session.get('employee_id'), session.get('token')):
            cursor.execute("select level1_1,level1_2,level1_3,level1_4,level1_5,level1_6,level1_7,level2,level3,level4,level5, L1_1A, L1_2A, L1_3A, L1_4A, L1_5A, L1_6A, L1_7A, L2A, L3A, L4A, L5A from approved_policy_records")
            records=cursor.fetchall()
            employee_id=session.get('employee_id')
            name=session.get('name')
            rec=[]
            count=0
            for record in records:
                level1_1=record[0]
                level1_2=record[1]
                level1_3=record[2]
                level1_4=record[3]
                level1_5=record[4]
                level1_6=record[5]
                level1_7=record[6]
                level2=record[7]
                level3=record[8]
                level4=record[9]
                level5=record[10]
                L1_1A=record[11]
                L1_2A=record[12]
                L1_3A=record[13]
                L1_4A=record[14]
                L1_5A=record[15]
                L1_6A=record[16]
                L1_7A=record[17]
                L2_A=record[18]
                L3_A=record[19]
                L4_A=record[20]
                L5_A=record[21]
                if (name==level1_1) and (L1_1A=='Approved'):
                    temp=[record[22],record[23],record[24],record[25],record[26],record[27],record[28]]
                    rec.append(temp)
                elif (name==level1_2) and (L1_2A=='Approved'):
                    temp=[record[22],record[23],record[24],record[25],record[26],record[27],record[28]]
                    rec.append(temp)
                elif (name==level1_3) and (L1_3A=='Approved'):
                    temp=[record[22],record[23],record[24],record[25],record[26],record[27],record[28]]
                    rec.append(temp)
                elif (name==level1_4) and (L1_4A=='Approved'):
                    temp=[record[22],record[23],record[24],record[25],record[26],record[27],record[28]]
                    rec.append(temp)
                elif (name==level1_5) and (L1_5A=='Approved'):
                    temp=[record[22],record[23],record[24],record[25],record[26],record[27],record[28]]
                    rec.append(temp)
                elif (name==level1_6) and (L1_6A=='Approved'):
                    temp=[record[22],record[23],record[24],record[25],record[26],record[27],record[28]]
                    rec.append(temp)
                elif (name==level1_7) and (L1_7A=='Approved'):
                    temp=[record[22],record[23],record[24],record[25],record[26],record[27],record[28]]
                    rec.append(temp)
                elif (name==level2) and (L2_A=='Approved'):
                    temp=[record[22],record[23],record[24],record[25],record[26],record[27],record[28]]
                    rec.append(temp)
                elif (name==level3) and (L3_A=='Approved'):
                    temp=[record[22],record[23],record[24],record[25],record[26],record[27],record[28]]
                    rec.append(temp)
                elif (name==level4) and (L4_A=='Approved'):
                    temp=[record[22],record[23],record[24],record[25],record[26],record[27],record[28]]
                    rec.append(temp)
                elif (name==level5) and (L5_A=='Approved'):
                    temp=[record[22],record[23],record[24],record[25],record[26],record[27],record[28]]
                    rec.append(temp)
                count+=1
            html_content=render_template('view_approved_records1.html',rec=rec)   
            pdfkit.from_string(html_content,'output.pdf',configuration=config)
            return send_file('output.pdf', as_attachment=True) 

        else:
            flash('Session expired. Please log in again.', 'error')
            return render_template('login.html', show_expiry=True)
        

@app.route('/download_all_records',methods=['POST'])
def download_all_records():
    employee_id = session.get('employee_id')
    cursor.execute("select dept from users where employee_id=?",(employee_id,))
    q = cursor.fetchone()
    dept = q[0]
    cursor.execute("SELECT * FROM category WHERE dept = ? and stat is not null", (dept,))
    records = cursor.fetchall()
    
    html_content = render_template('category_master_history1.html',records=records)
    pdfkit.from_string(html_content,'output.pdf',configuration=config)
    return send_file('output.pdf', as_attachment=True)

@app.route('/download_all_policy_records',methods=['POST'])
def download_all_policy_records():
    employee_id = session.get('employee_id')
    cursor.execute("select dept from users where employee_id=?",(employee_id,))
    q = cursor.fetchone()
    dept = q[0]
    cursor.execute("SELECT * FROM policy_master WHERE dept = ?", (dept,))
    records = cursor.fetchall()
    html_content = render_template('policy_master_history1.html',records=records)
    pdfkit.from_string(html_content,'output.pdf',configuration=config)
    return send_file('output.pdf', as_attachment=True)

@app.route('/download_cm/<string:reference_number>',methods=['POST'])
def download_cm(reference_number):
    session['reference_number']=reference_number
    cursor.execute("select * from approved_records where refno=?",(reference_number,))
    records=cursor.fetchall()
    html_content=render_template('download_category.html',records=records)
    pdfkit.from_string(html_content,'test.pdf',configuration=config)
    return send_file('test.pdf', as_attachment=True)

from PyPDF2 import PdfReader, PdfWriter
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
import io

def add_footer(input_pdf, output_pdf):
    # Read the PDF file
    reader = PdfReader(input_pdf)
    writer = PdfWriter()
    num_pages = len(reader.pages)
    
    # Create a temporary PDF with footers
    packet = io.BytesIO()
    can = canvas.Canvas(packet, pagesize=letter)
    
    for i in range(num_pages):
        can.setFont("Helvetica", 10)
        can.drawString(500, 10, f"Page {i+1} of {num_pages}")
        can.showPage()
    
    can.save()
    packet.seek(0)
    
    footer_pdf = PdfReader(packet)
    
    # Add footer to each page
    for i in range(num_pages):
        page = reader.pages[i]
        footer_page = footer_pdf.pages[i]
        page.merge_page(footer_page)
        writer.add_page(page)
    
    # Write the output PDF
    with open(output_pdf, "wb") as out_file:
        writer.write(out_file)

def generate_timestamp_and_checksum(api_key):
    timestamp = datetime.now().strftime("%d%m%Y%H:%M:%S")
    checksum_str = hashlib.md5((api_key + timestamp).encode()).hexdigest()
    checksum = checksum_str[:16]
    return timestamp, checksum
   

 
def send_signed_pdf(pdf_path, signannotation):
    timestamp, checksum = generate_timestamp_and_checksum(api_key)
    # Set signloc to only sign on the last page (use proper coordinates if needed)
     # Example: this places the signature on the last page at coordinates [100]
    payload = {
        'pfxid': pfxid,
        'pfxpwd': pfxpwd,
        'signloc': '[57:60]',  # Modify if needed
        'signannotation': signannotation,
        'timestamp': timestamp,
        'checksum': checksum,
    }
 
    files = [
        ('uploadfile', (os.path.basename(pdf_path), open(pdf_path, 'rb'), 'application/pdf'))
    ]
 
    response = requests.post(server_url, data=payload, files=files)
 
    if response.status_code == 200:
        # Get the original filename from the response headers and append "_signed"
        original_filename = response.headers.get('Content-Disposition', 'filename="response.pdf"').split('filename=')[-1].strip('"')
        signed_filename = f"{os.path.splitext(original_filename)[0]}_signed.pdf"
       
        # Ensure the signed file is saved in a writable directory
        signed_pdf_path = os.path.join(os.getcwd(), signed_filename)
 
        # Handle file permission issues by ensuring file is closed before writing
        try:
            with open(signed_pdf_path, 'wb') as f:
                f.write(response.content)
            print(f"PDF saved successfully as {signed_pdf_path}")
            return signed_pdf_path  # Return the path of the signed file
        except PermissionError as e:
            print(f"Failed to write signed PDF due to permission error: {e}")
            return None
    else:
        print(f"Failed to sign PDF. Status code: {response.status_code}")
        print(f"Response: {response.text}")
        return None
 
 
@app.route('/download_cm_policy/<string:reference_number>',methods=['POST'])
def download_cm_policy(reference_number):
    if validate_token(session.get('employee_id'), session.get('token')):
        session['reference_number']=reference_number
        current_date = datetime.now().strftime('%d.%m.%Y')
        cursor.execute("update approved_policy_records set download_date=? where refno=?",(current_date,reference_number))
        cursor.execute("select * from approved_policy_records where refno=?",(reference_number,))
        records=cursor.fetchall()
        cursor.execute('select * from approved_policy_records where refno=?',(reference_number))
        record = cursor.fetchone()
        levels=[]
        levels.append(get_user_info(record[34]))
        levels.append(get_user_info(record[35]))
        levels.append(get_user_info(record[36]))
        levels.append(get_user_info(record[37]))
        levels.append(get_user_info(record[38]))
        levels.append(get_user_info(record[39]))
        levels.append(get_user_info(record[40]))
        levels.append(get_user_info(record[14]))
        levels.append(get_user_info(record[15]))
        levels.append(get_user_info(record[16]))
        levels.append(get_user_info(record[17]))
        combined_contents = []
        for record in records:
            body_content = record[6]
            print("body_content:",body_content)
            soup = BeautifulSoup(body_content,'html.parser')
            print("soup:",soup)
            print("contents:",soup.contents)
            combined_content = ""
            for element in soup.contents:
                if isinstance(element, Tag) and element.name == 'div':
                    for child in element.children:
                        if isinstance(child, Tag) and child.name == 'table':
                            header_cells = True
                            combined_content += '<table style="border-collapse: collapse; border: 1px solid black;">'
                            for tr in child.find_all('tr'):
                                combined_content += '<tr>'
                                for cell in tr.find_all(['td', 'th']):
                                    if header_cells:
                                        combined_content += f'<th style="font-weight: bold; border: 1px solid black;">{cell.get_text(strip=True)}</th>'
                                    else:
                                        combined_content += f'<td style="border: 1px solid black;">{cell.get_text(strip=True)}</td>'
                                combined_content += '</tr>'
                                header_cells = False
                            combined_content += '</table>'
                        else:
                            combined_content += str(child)
                else:
                    combined_content += str(element)
            combined_contents.append(combined_content)
        cursor.execute("select level_name, comments, timestamp from history where refno=?",(reference_number))
        records1=cursor.fetchall()
        conn.commit()
        cursor.execute("select supporting_doc_path from approved_policy_records where refno=?",(reference_number))
        ps=cursor.fetchone()
        path_string=ps[0]
        if path_string:
            path_list=path_string.split(';')
            path_count=len(path_list)
        else:
            path_list=None
            path_count=0
       
        cursor.execute("select doc_remarks,timestamp,level_name from history where refno=?",(reference_number))
        remarks=cursor.fetchall()
        result=[[] for i in range(path_count)]
        for i in range(len(remarks)):
            temp=remarks[i]
            if temp[0]:
                s=temp[0].split('^')
                for j in range(len(s)):
                    t=[]
                    t.append(s[j])
                    t.append(temp[1])
                    t.append(temp[2])
                    result[j].append(t)
       
       
        html_content=render_template('download_policy.html',combined_contents=combined_contents,combined_content=combined_content,levels=levels,result=result,records=records,records1=records1)
        pdfkit.from_string(html_content,'test.pdf',configuration=config)
        add_footer('test.pdf', 'final_policy_with_footer.pdf')
        # Make sure the file returned is the signed PDF
        pdf_filename = 'final_policy_with_footer.pdf'
        output_filename = f"{reference_number}.pdf"
       
        # Prepare signannotation based on the levels list
        # signannotation = "Approved by " +"; ".join([level for level in levels if level != ''])  # Create a string from the list of approvers
        signannotation = "Approved by " +"; ".join(levels[-1])
        # Call the digital signing API
        signed_pdf_filename = send_signed_pdf(pdf_filename, signannotation)
 
        # Check if the signed PDF was successfully created
        if signed_pdf_filename:
            # Return the signed PDF file for download
            return send_file(signed_pdf_filename, as_attachment=True, download_name=output_filename)
        else:
            # If the signing process failed, handle it here
            flash('Failed to sign the PDF. Please try again.', 'error')
            return render_template('error_page.html')  # Render an error page or flash a message
    else:
        flash('Session expired. Please log in again.', 'error')
        return render_template("login.html", show_expiry=True)
print("PDF with footer created successfully.")
        
@app.route('/view_blogs')
def view_blogs():
    employee_id = session.get('employee_id')
    cursor.execute("select * from category where employee_id=?",(employee_id,))
    records=cursor.fetchall()
    person=findperson(employee_id)
    print(person)
    cursor.execute("select name from users where employee_id=?",(employee_id,))
    name=cursor.fetchone()[0]
    admin=findadmin(employee_id)
    q,p_count=penapp()
    update_count_cm()
    count1=session.get('count1')
    emps=userStat(employee_id)
    return render_template('view_blogs.html',records=records,count=len(records),person=person,name=name,counts=admin,admins=admin,emps=emps,p_count=p_count,q=q,count1=count1)
def findperson(id):
    cursor.execute("select ishod,isIS from users where employee_id=?",(id))
    temp=cursor.fetchone()
    ishod,isIS=temp[0],temp[1]
    if ishod=='yes' and isIS=='yes':
        return 'hod'
    elif isIS=='yes':
        return 'is'
    else:
        return 'emp'
@app.route('/view_blogs_policy')
def view_blogs_policy():
    employee_id = session.get('employee_id')
    cursor.execute("select * from policy_master where employee_id=?",(employee_id,))
    records=cursor.fetchall()
    print(records)
    admin=findadmin(employee_id)
    person=findperson(employee_id)
    q,p_count=penapp()
    update_count_cm()
    count1=session.get('count1')
    emps=userStat(employee_id)
    return render_template('view_blogs_policy.html',records=records,count=len(records),counts=admin,person=person,admins=admin,emps=emps,p_count=p_count,q=q,count1=count1)
@app.route('/modify_details/<string:reference_number>',methods = ['POST'])
def modify_details(reference_number):
    session['reference_number']=reference_number
    cursor.execute('select * from approved_records where refno=?',(reference_number))
    records = cursor.fetchall()
    person=findperson(session['employee_id'])
    return render_template('new_raise_approval.html',records=records,person=person)
@app.route('/view_details_policy/<string:reference_number>',methods = ['POST','GET'])
def view_details_policy(reference_number):
    name=session.get('name')
    cursor.execute("select name from users_external where status='Active'")
    data=[row[0] for row in cursor.fetchall()]
    print(data)
    if name in data:
        if validate_token1(session.get('email'), session.get('token1')):
            isexternal='yes'
            session['reference_number']=reference_number
            cursor.execute('select * from approved_policy_records where refno=?',(reference_number))
            records = cursor.fetchall()
            cursor.execute('select * from approved_policy_records where refno=?',(reference_number))
            record = cursor.fetchone()
            levels=[]
            levels.append(get_user_info(record[34]))
            levels.append(get_user_info(record[35]))
            levels.append(get_user_info(record[36]))
            levels.append(get_user_info(record[37]))
            levels.append(get_user_info(record[38]))
            levels.append(get_user_info(record[39]))
            levels.append(get_user_info(record[40]))
            levels.append(get_user_info(record[14]))
            levels.append(get_user_info(record[15]))
            levels.append(get_user_info(record[16]))
            levels.append(get_user_info(record[17]))
            body_content = record.body
            print("body_content:",body_content)
            soup = BeautifulSoup(body_content,'html.parser')
            print("soup:",soup)
            print("contents:",soup.contents)
            combined_content = ""
            for element in soup.contents:
                if isinstance(element, Tag) and element.name == 'div':
                    for child in element.children:
                        if isinstance(child, Tag) and child.name == 'table':
                            # Found a table, let's process it
                            rows = []
                            for tr in child.find_all('tr'):
                                # Get the text of each cell
                                cells = [cell.get_text(strip=True) for cell in tr.find_all(['td', 'th'])]
                                rows.append(cells)
                
                            combined_content += '<table style="border-collapse: collapse; border: 1px solid black;">'
                            for row in rows:
                                combined_content += '<tr>'
                                for cell in row:
                                    combined_content += f'<td style="border: 1px solid black;">{cell}</td>'
                                combined_content += '</tr>'
                            combined_content += '</table>'
                        else:
                            # Append other content (text, other HTML tags)
                            combined_content += str(child)
                else:
                    # If not a div, append the content as it is
                    combined_content += str(element)
            cursor.execute("select supporting_doc_path from approved_policy_records where refno=?",(reference_number))
            ps=cursor.fetchone()
            path_string=ps[0]
            if path_string:
                path_list=path_string.split(';')
                path_count=len(path_list)
            else:
                path_list=None
                path_count=0
            admin=[]
            q,p_count=penapp()
            update_count_cm()
            count1=session.get('count1')
            emps=[]
            
            return render_template('view_policy_approval.html',combined_content=combined_content,levels=levels,isexternal=isexternal,path_list=path_list,path_count=path_count,records=records,counts=admin,admins=admin,emps=emps,p_count=p_count,q=q,count1=count1)
        else:
            flash('Session expired. Please log in again.', 'error')
            cursor.execute("SELECT category FROM category_external")
            categories=[row[0] for row in cursor.fetchall()]
            return render_template("Others.html", show_expiry=True,active_form='login',categories=categories)
    else:
    
        if validate_token(session.get('employee_id'), session.get('token')):
            isexternal='no'
            session['reference_number']=reference_number
            cursor.execute('select * from approved_policy_records where refno=?',(reference_number))
            records = cursor.fetchall()
            cursor.execute('select * from approved_policy_records where refno=?',(reference_number))
            record = cursor.fetchone()
            levels=[]
            levels.append(get_user_info(record[34]))
            levels.append(get_user_info(record[35]))
            levels.append(get_user_info(record[36]))
            levels.append(get_user_info(record[37]))
            levels.append(get_user_info(record[38]))
            levels.append(get_user_info(record[39]))
            levels.append(get_user_info(record[40]))
            levels.append(get_user_info(record[14]))
            levels.append(get_user_info(record[15]))
            levels.append(get_user_info(record[16]))
            levels.append(get_user_info(record[17]))
            body_content = record.body
            print("body_content:",body_content)
            soup = BeautifulSoup(body_content,'html.parser')
            print("soup:",soup)
            print("contents:",soup.contents)
            combined_content = ""
            for element in soup.contents:
                if isinstance(element, Tag) and element.name == 'div':
                    for child in element.children:
                        if isinstance(child, Tag) and child.name == 'table':
                            # Found a table, let's process it
                            rows = []
                            for tr in child.find_all('tr'):
                                # Get the text of each cell
                                cells = [cell.get_text(strip=True) for cell in tr.find_all(['td', 'th'])]
                                rows.append(cells)
                
                            combined_content += '<table style="border-collapse: collapse; border: 1px solid black;">'
                            for row in rows:
                                combined_content += '<tr>'
                                for cell in row:
                                    combined_content += f'<td style="border: 1px solid black;">{cell}</td>'
                                combined_content += '</tr>'
                            combined_content += '</table>'
                        else:
                            # Append other content (text, other HTML tags)
                            combined_content += str(child)
                else:
                    # If not a div, append the content as it is
                    combined_content += str(element)
            cursor.execute("select supporting_doc_path from approved_policy_records where refno=?",(reference_number))
            ps=cursor.fetchone()
            
            path_string=ps[0]
            if path_string:
                path_list=path_string.split(';')
                path_count=len(path_list)
            else:
                path_list=None
                path_count=0
            person=findperson(session['employee_id'])
            admin=findadmin(session['employee_id'])
            q,p_count=penapp()
            update_count_cm()
            count1=session.get('count1')
            emps=userStat(session['employee_id'])
            cursor.execute("select * from admin where employee_id=?",(session['employee_id']))
            records2=cursor.fetchall()
            return render_template('view_policy_approval.html',combined_content=combined_content,levels=levels,isexternal=isexternal,path_list=path_list,path_count=path_count,records2=records2,records=records,counts=admin,person=person,admins=admin,emps=emps,p_count=p_count,q=q,count1=count1)
        else:
            flash('Session expired. Please log in again.', 'error')
            return render_template('login.html',show_expiry=True)

@app.route('/modify_details_policy/<string:reference_number>',methods = ['POST','GET'])
def modify_details_policy(reference_number):
    if validate_token(session.get('employee_id'), session.get('token')):
        session['reference_number']=reference_number
        cursor.execute('select * from approved_policy_records where refno=?',(reference_number))
        records = cursor.fetchall()
        combined_contents = []
        for record in records:
            body_content = record[6]
            print("body_content:",body_content)
            soup = BeautifulSoup(body_content,'html.parser')
            print("soup:",soup)
            print("contents:",soup.contents)
            combined_content = ""
            for element in soup.contents:
                if isinstance(element, Tag) and element.name == 'div':
                    for child in element.children:
                        if isinstance(child, Tag) and child.name == 'table':
                            # Found a table, let's process it
                            rows = []
                            for tr in child.find_all('tr'):
                                # Get the text of each cell
                                cells = [cell.get_text(strip=True) for cell in tr.find_all(['td', 'th'])]
                                rows.append(cells)
                   
                            combined_content += '<table style="border-collapse: collapse; border: 1px solid black;">'
                            for row in rows:
                                combined_content += '<tr>'
                                for cell in row:
                                    combined_content += f'<td style="border: 1px solid black;">{cell}</td>'
                                combined_content += '</tr>'
                            combined_content += '</table>'
                        else:
                            # Append other content (text, other HTML tags)
                            combined_content += str(child)
                else:
                # If not a div, append the content as it is
                    combined_content += str(element)
            combined_contents.append(combined_content)
        cursor.execute('select * from approved_policy_records where refno=?',(reference_number))
        record = cursor.fetchone()
        levels=[]
        levels.append(get_user_info(record[34]))
        levels.append(get_user_info(record[35]))
        levels.append(get_user_info(record[36]))
        levels.append(get_user_info(record[37]))
        levels.append(get_user_info(record[38]))
        levels.append(get_user_info(record[39]))
        levels.append(get_user_info(record[40]))
        levels.append(get_user_info(record[14]))
        levels.append(get_user_info(record[15]))
        levels.append(get_user_info(record[16]))
        levels.append(get_user_info(record[17]))
        cursor.execute("select supporting_doc_path from approved_policy_records where refno=?",(reference_number))
        ps=cursor.fetchone()
        path_string=ps[0]
        if path_string:
            path_list=path_string.split(';')
            path_count=len(path_list)
        else:
            path_list=None
            path_count=0
        cursor.execute("select doc_remarks from history where refno=? ORDER BY CONVERT(datetime, timestamp, 103)",(reference_number))
        doc_remarks=cursor.fetchall()
        doc_remarks_string=doc_remarks[-1][0]
        if doc_remarks_string:
            doc_remarks_list=doc_remarks_string.split('^')
        else:
            doc_remarks_list=None
        print(doc_remarks_list)
        person=findperson(session['employee_id'])
        admin=findadmin(session['employee_id'])
        q,p_count=penapp()
        update_count_cm()
        count1=session.get('count1')
        emps=userStat(session['employee_id'])
        cursor.execute("select * from admin where employee_id=?",(session['employee_id']))
        records2=cursor.fetchall()
        return render_template('new_raise_policy_approval.html',combined_content=combined_content,combined_contents=combined_contents,levels=levels,doc_remarks_list=doc_remarks_list,path_list=path_list,path_count=path_count,records2=records2,records=records,counts=admin,person=person,admins=admin,emps=emps,p_count=p_count,q=q,count1=count1)
    else:
        flash('Session expired. Please log in again.', 'error')
        return render_template('login.html',show_expiry=True)

@app.route('/new_raise_approval',methods=['POST'])
def new_raise_approval():
    reference_number=session.get('reference_number')
    cursor.execute('select L1A,L2A,L3A,L4A,L5A from approved_records where refno=?',(reference_number))
    records=cursor.fetchone()
    if records[0]=='Declined':
        cursor.execute('update approved_records set L1A=? where refno=?',(None,reference_number))
        conn.commit()
    elif records[1]=='Declined':
        cursor.execute('update approved_records set L2A=? where refno=?',(None,reference_number))
        conn.commit()
    elif records[2]=='Declined':
        cursor.execute('update approved_records set L3A=? where refno=?',(None,reference_number))
        conn.commit()
    elif records[3]=='Declined':
        cursor.execute('update approved_records set L4A=? where refno=?',(None,reference_number))
        conn.commit()
    elif records[4]=='Declined':
        cursor.execute('update approved_records set L5A=? where refno=?',(None,reference_number))
        conn.commit()
    subject=request.form.get('subject')
    body=request.form.get('body')
    cost=request.form.get('cost')
    travel=request.form.get('travel')
    cursor.execute("update approved_records set subject=?,body=?,cost=?,travel=?,Remarks=? where refno=?",(subject,body,cost,travel,None,reference_number))
    conn.commit()
    return redirect("/tracking_flow")

@app.route('/new_raise_policy_approval',methods=['POST'])
def new_raise_policy_approval():
    reference_number=session['reference_number']
    cursor.execute('select * from approved_policy_records where refno=?',(reference_number))
    records = cursor.fetchall()
    person=findperson(session['employee_id'])
    admin=findadmin(session['employee_id'])
    q,p_count=penapp()
    update_count_cm()
    count1=session.get('count1')
    emps=userStat(session['employee_id'])
   
    cursor.execute("select * from admin where employee_id=?",(session['employee_id']))
    records2=cursor.fetchall()
   
   
    if validate_token(session.get('employee_id'), session.get('token')):
        reference_number=session.get('reference_number')
        cursor.execute('select * from approved_policy_records where refno=?',(reference_number))
        record = cursor.fetchone()
        levels=[]
        levels.append(get_user_info(record[34]))
        levels.append(get_user_info(record[35]))
        levels.append(get_user_info(record[36]))
        levels.append(get_user_info(record[37]))
        levels.append(get_user_info(record[38]))
        levels.append(get_user_info(record[39]))
        levels.append(get_user_info(record[40]))
        levels.append(get_user_info(record[14]))
        levels.append(get_user_info(record[15]))
        levels.append(get_user_info(record[16]))
        levels.append(get_user_info(record[17]))
        selected_option = request.form.get('option')
        if selected_option == 'option1':
            cursor.execute('select L1_1A,L1_2A,L1_3A,L1_4A,L1_5A,L1_6A,L1_7A,L2A,L3A,L4A,L5A from approved_policy_records where refno=?',(reference_number))
            records=cursor.fetchone()
            if records[0]=='Declined':
                cursor.execute('update approved_policy_records set L1_1A=?,L1_1timestamp=?,status=? where refno=?',(None,None,None,reference_number))
                conn.commit()
            elif records[1]=='Declined':
                cursor.execute('update approved_policy_records set L1_2A=?,L1_2timestamp=?,status=? where refno=?',(None,None,None,reference_number))
                conn.commit()
            elif records[2]=='Declined':
                cursor.execute('update approved_policy_records set L1_3A=?,L1_3timestamp=?,status=? where refno=?',(None,None,None,reference_number))
                conn.commit()
            elif records[3]=='Declined':
                cursor.execute('update approved_policy_records set L1_4A=?,L1_4timestamp=?,status=? where refno=?',(None,None,None,reference_number))
                conn.commit()
            elif records[4]=='Declined':
                cursor.execute('update approved_policy_records set L1_5A=?,L1_5timestamp=?,status=? where refno=?',(None,None,None,reference_number))
                conn.commit()
            elif records[5]=='Declined':
                cursor.execute('update approved_policy_records set L1_6A=?,L1_6timestamp=?,status=? where refno=?',(None,None,None,reference_number))
                conn.commit()
            elif records[6]=='Declined':
                cursor.execute('update approved_policy_records set L1_7A=?,L1_7timestamp=?,status=? where refno=?',(None,None,None,reference_number))
                conn.commit()
            elif records[7]=='Declined':
                cursor.execute('update approved_policy_records set L2A=?,L2timestamp=?,status=? where refno=?',(None,None,None,reference_number))
                conn.commit()
            elif records[8]=='Declined':
                cursor.execute('update approved_policy_records set L3A=?,L3timestamp=?,status=? where refno=?',(None,None,None,reference_number))
                conn.commit()
            elif records[9]=='Declined':
                cursor.execute('update approved_policy_records set L4A=?,L4timestamp=?,status=? where refno=?',(None,None,None,reference_number))
                conn.commit()
            elif records[10]=='Declined':
                cursor.execute('update approved_policy_records set L5A=?,L5timestamp=?,status=? where refno=?',(None,None,None,reference_number))
                conn.commit()
        elif selected_option == 'option2':
            cursor.execute('update approved_policy_records set L1_1A=null,L1_2A=null,L1_3A=null,L1_4A=null,L1_5A=null,L1_6A=null,L1_7A=null,L2A=null,L3A=null,L4A=null,L5A=null,L1_1timestamp=null,L1_2timestamp=null,L1_3timestamp=null,L1_4timestamp=null,L1_5timestamp=null,L1_6timestamp=null,L1_7timestamp=null,L2timestamp=null,L3timestamp=null,L4timestamp=null,L5timestamp=null,status=null where refno=?',(reference_number))
            conn.commit()
        subject=request.form.get('subject')
        body = request.form.get('editor_content')
        cost=request.form.get('cost')
        travel=request.form.get('travel')
        cursor.execute("select supporting_doc_path from approved_policy_records where refno=?",reference_number)
        temp=cursor.fetchone()
        original_path_string=temp[0]
        if original_path_string:
            original_path_list=original_path_string.split(';')
            path_count=len(original_path_list)
            print(path_count)
            for i in range(path_count):
                supporting_doc = request.files['supportingDoc'+str(i+1)]
                if supporting_doc:
                    filename = secure_filename(supporting_doc.filename)
                    supporting_doc_path = os.path.join(app.config['UPLOAD_FOLDER'], filename).replace('\\','/')
                    supporting_doc.save(supporting_doc_path)
                    temporary_list=[]
                    temporary_list.append(supporting_doc_path)
                    resultant_path_list= original_path_list[:i]+temporary_list+original_path_list[i+1:]
                    print(resultant_path_list)
                    resultant_string=';'.join(resultant_path_list)
                    original_path_list=resultant_path_list
            original_path_string=';'.join(original_path_list)
            print(original_path_string)
        
        
            cursor.execute('update approved_policy_records set supporting_doc_path=? where refno=?',(original_path_string,reference_number))
            conn.commit()
        supporting_docs = request.files.getlist('supportingDoc')
       
# Check if any files were uploaded
        if supporting_docs:
            uploaded_files=[]
            for file in supporting_docs:
                if file:
                    filename = secure_filename(file.filename)
                    supporting_doc_path = os.path.join(app.config['UPLOAD_FOLDER'], filename).replace('\\','/')
                    file.save(supporting_doc_path)
                    print(supporting_doc_path)
                    uploaded_files.append(supporting_doc_path)
                    flash(f"Supporting document {filename} uploaded successfully", "success")
        else:
            supporting_doc_path = None
        if uploaded_files:
            paths_string = ';'.join(uploaded_files)
            if original_path_string:
                overall_string=original_path_string+';'+paths_string
            else:
                overall_string=paths_string
            cursor.execute("update approved_policy_records set supporting_doc_path=? where refno=?",(overall_string,reference_number))
            conn.commit()
        else:
            paths_string = None
        cursor.execute("update approved_policy_records set subject=?,body=?,cost=?,travel=?,Remarks=? where refno=?",(subject,body,cost,travel,None,reference_number))
        conn.commit()
        cursor.execute("select category,policy,name,employee_id from approved_policy_records where refno=?",(reference_number))
        temp=cursor.fetchone()
        now = datetime.now()
        dt_string = now.strftime("%d/%m/%Y %H:%M:%S")
        cursor.execute("insert into history (refno,policy,category,level_number,level_name,status,comments,timestamp,employee_id)values(?,?,?,?,?,?,?,?,?)",(reference_number,temp[1],temp[0],'-',temp[2],'Modified','-',dt_string,temp[3]))
        conn.commit()
        return render_template('new_raise_policy_approval.html',levels=levels,show_popup=True,records2=records2,records=records,counts=admin,person=person,admins=admin,emps=emps,p_count=p_count,q=q,count1=count1)
    else:
        flash('Session expired. Please log in again.', 'error')
        return render_template("login.html", show_expiry=True)


    
@app.route('/tracking_flow')
def tracking_flow():
    employee_id = session.get('employee_id')
    cursor.execute("select * from approved_records where employee_id=?",(employee_id,))
    records=cursor.fetchall()
    person=findperson(employee_id)
    return render_template('tracking_flow.html',records=records,count=len(records),person=person)
@app.route('/tracking_flow_policy')
def tracking_flow_policy():
    if validate_token(session.get('employee_id'), session.get('token')):
        employee_id = session.get('employee_id')
        name=session.get('name')
        print('session')
        print(name)
        cursor.execute("select * from approved_policy_records where employee_id=?",(employee_id,))
        records=cursor.fetchall()
        print(records)
        currently_with_number=[]
        currently_with_list=[]
        for r in range(len(records)):
            level_number=int(records[r][18])
            level1_number=int(records[r][48])
            level1_1name=records[r][34]
            level1_2name=records[r][35]
            level1_3name=records[r][36]
            level1_4name=records[r][37]
            level1_5name=records[r][38]
            level1_6name=records[r][39]
            level1_7name=records[r][40]
            level2_name=records[r][14]
            level3_name=records[r][15]
            level4_name=records[r][16]
            level5_name=records[r][17]
            sublevel_names=[level1_1name,level1_2name,level1_3name,level1_4name,level1_5name,level1_6name,level1_7name]
            level_names=[level2_name,level3_name,level4_name,level5_name]
            print(level_names)
            sublevels_approval=[records[r][27],records[r][28],records[r][29],records[r][30],records[r][31],records[r][32],records[r][33]]
            levels_approval=[records[r][9],records[r][10],records[r][11],records[r][12]]
            currently_with_list.append([])
            flag=0
            for i in range(level_number):
                if i==0:
                    for j in range(level1_number):
                        if sublevels_approval[j]==None:
                            #currently_with_number.append(1)
                            currently_with_list[r].append(get_user_info(sublevel_names[j]))
                            #currently_with_list[r].append(sublevel_names[j])
                            
                            flag=1
                        elif sublevels_approval[j]=='Declined':
                            currently_with_list[r]=[]
                            currently_with_list[r].append(get_user_info(employee_id))
                            flag=1
                            break
                else:
                    if flag==1:
                        currently_with_number.append(1)
                        break
                    else:
                        if levels_approval[i-1]==None:
                            currently_with_number.append(i+1)
                            #currently_with_list[r].append(level_names[i-1])
                            currently_with_list[r].append(get_user_info(level_names[i-1]))
                            break
                        elif levels_approval[i-1]=='Declined':
                            currently_with_number.append(i+1)
                            #currently_with_list[r].append(name)
                            currently_with_list[r].append(get_user_info(employee_id))
                            break
        print(currently_with_list)
        
        print(currently_with_number)
        cursor.execute("select * from history where employee_id=? ORDER BY CONVERT(datetime, timestamp, 103)",(employee_id,))
        updates=cursor.fetchall()
        #update_count=len(updates)
        person=findperson(employee_id)
        admin=findadmin(employee_id)
        q,p_count=penapp()
        update_count_cm()
        count1=session.get('count1')
        emps=userStat(employee_id)
        current_date = datetime.now().strftime('%d/%m/%Y')
        cursor.execute("select * from admin where employee_id=?",(employee_id))
        records2=cursor.fetchall()
        combined_data = list(zip(records, currently_with_list))
        return render_template('tracking_flow_policy.html',combined_data=combined_data,records2=records2,records=records,count=len(records),person=person,counts=admin,updates=updates,admins=admin,emps=emps,p_count=p_count,q=q,count1=count1,current_date=current_date,datetime=datetime)
    else:
        flash('Session expired. Please log in again.', 'error')
        return render_template("login.html", show_expiry=True)
@app.route('/modiuser')
def modiuser():
    if validate_token(session.get('employee_id'), session.get('token')):
        r=session.get('role')
        if r=='0' or r=='1':
            conn=pyodbc.connect('DRIVER={SQL Server};SERVER=LTVLCL62751\SQLEXPRESS;DATABASE=Sample;')
            cursor = conn.cursor()
            employee_id=session.get('employee_id')
            cursor.execute("select * from users where employee_id not in(select employee_id from admin)")
            records=cursor.fetchall()
            cursor.execute("select * from employee_log")
            updates=cursor.fetchall()
            admin=findadmin(employee_id)
            print(records)
            q,p_count=penapp()
            update_count_cm()
            count1=session.get('count1')
            emps=userStat(employee_id)
            cursor.execute("select * from admin where employee_id=?",(employee_id))
            records2=cursor.fetchall()
            return render_template('modiuser.html',records2=records2,updates=updates,records=records,admins=admin,emps=emps,p_count=p_count,q=q,count1=count1)
        else:
            active_item = 'home'
            employee_id=session.get('employee_id')
            person=findperson(session['employee_id'])
            admin=findadmin(session['employee_id'])
            q, p_count = penapp()
            update_count_cm()
            count1 = session.get('count1')
            emps = userStat(employee_id)
            cursor.execute("select * from admin where employee_id=?", (employee_id,))
            records2 = cursor.fetchall()
            return render_template('index1.html',show_adminpopup=True,active_item=active_item, admins=admin, emps=emps, p_count=p_count, q=q, count1=count1, records2=records2,person=person)
    else:
        flash('Session expired. Please log in again.', 'error')
        return render_template("login.html", show_expiry=True)

@app.route('/modify_pending_policy_approvals')
def modify_pending_policy_approvals():
    employee_id = session.get('employee_id')
    cursor.execute("select * from policy_master where employee_id=?",(employee_id,))
    records = cursor.fetchall()
    cursor.execute("select level1_1,level1_2,level1_3,level1_4,level1_5,level1_6,level1_7,level2,level3,level4,level5 from policy_master where employee_id = ? ",(employee_id,))
    info = cursor.fetchall()
    user_info_list = []

# Iterate over the fetched records
    for record in info:
        for emp_id in record:
            user_info = get_user_info(emp_id)
            
            # If the user_info is empty, ensure it has a length of 11 characters
            if not user_info:
                user_info = " " * 11  # A string with 11 spaces
            
            user_info_list.append(user_info)
    print(user_info_list)
   

    paired_records = [(record, user_info_list[i*11:(i+1)*11]) for i, record in enumerate(records)]
    cursor.execute("select count(*) from policy_master where employee_id=? ",(employee_id,))
    count=cursor.fetchone()[0]
    print(count)
    person=findperson(employee_id)
    admin=findadmin(employee_id)
    q,p_count=penapp()
    update_count_cm()
    count1=session.get('count1')
    emps=userStat(employee_id)
    cursor.execute("select * from admin where employee_id=?",(employee_id))
    records2=cursor.fetchall()
    if validate_token(session.get('employee_id'), session.get('token')):
       
        return render_template('modify_pending_policy_approvals.html',paired_records=paired_records,records2=records2,records=records,count=count,person=person,counts=admin,admins=admin,emps=emps,p_count=p_count,q=q,count1=count1)
    else:
        flash('Session expired. Please log in again.', 'error')
        return render_template("login.html", show_expiry=True)
@app.route('/modify_pending_approvals')
def modify_pending_approvals():
    conn=pyodbc.connect('DRIVER={SQL Server};SERVER=LTVLCL62751\SQLEXPRESS;DATABASE=Sample;')
    cursor = conn.cursor()
    if validate_token(session.get('employee_id'), session.get('token')):
        employee_id = session.get('employee_id')
        cursor.execute("select * from category where employee_id=? ",(employee_id,))
        records = cursor.fetchall()
        cursor.execute("select count(*) from category where employee_id=? ",(employee_id,))
        count=cursor.fetchone()[0]
        person=findperson(employee_id)
        admin=findadmin(employee_id)
        q,p_count=penapp()
        update_count_cm()
        count1=session.get('count1')
        emps=userStat(employee_id)
        cursor.execute("select * from admin where employee_id=?",(employee_id))
        records2=cursor.fetchall()
        return render_template('modify_pending_approvals.html',records2=records2,records=records,count=count,person=person,admins=admin,emps=emps,p_count=p_count,q=q,count1=count1)
    else:
        flash('Session expired. Please log in again.', 'error')
        return render_template("login.html", show_expiry=True)
    
@app.route('/modify_1_policy/<string:policy>',methods=['GET','POST'])
def modify_1_policy(policy):  
    session['policy']=policy
    employee_id=session['employee_id']
    admin=findadmin(employee_id)
    person=findperson(employee_id)
    q,p_count=penapp()
    update_count_cm()
    count1=session.get('count1')
    emps=userStat(employee_id)
    conn=pyodbc.connect('DRIVER={SQL Server};SERVER=LTVLCL62751\SQLEXPRESS;DATABASE=Sample;')
    cursor = conn.cursor()
    cursor.execute("select * from admin where employee_id=?",(employee_id))
    records2=cursor.fetchall()
    if validate_token(session.get('employee_id'), session.get('token')):  
       
        if request.method == 'POST':
            # Fetch the record based on the reference number
           
            cursor.execute("SELECT * FROM policy_master WHERE policy = ?", (policy,))
            record = cursor.fetchone()
        action = request.form.get('action')
        if action == 'modify':
            return render_template('emp_modify_policy.html',records2=records2,record=record,counts=admin,person=person,admins=admin,emps=emps,p_count=p_count,q=q,count1=count1)
        elif action == 'delete':
            cursor.execute("delete from policy_master where policy=?",(policy,))
            conn.commit()
            return redirect('/modify_pending_policy_approvals')
    else:
        flash('Session expired. Please log in again.', 'error')
        return render_template("login.html", show_expiry=True)
@app.route('/modify_1/<string:category>',methods=['POST'])
def modify_1(category):  
    employee_id=session['employee_id']
    conn=pyodbc.connect('DRIVER={SQL Server};SERVER=LTVLCL62751\SQLEXPRESS;DATABASE=Sample;')
    cursor = conn.cursor()
    if validate_token(session.get('employee_id'), session.get('token')):
        session['category']=category
        employee_id=session['employee_id']
        admin=findadmin(employee_id)
        person=findperson(employee_id)
        q,p_count=penapp()
        update_count_cm()
        count1=session.get('count1')
        emps=userStat(employee_id)
        if request.method == 'POST':
            # Fetch the record based on the reference number
            cursor.execute("SELECT * FROM category WHERE category_name = ?", (category,))
            record = cursor.fetchone()
        action = request.form.get('action')
        if action == 'modify':
            return render_template('emp_modify.html',record=record,counts=admin,person=person,admins=admin,emps=emps,p_count=p_count,q=q,count1=count1)
        elif action == 'delete':
            cursor.execute("delete from category where category_name=?",(category,))
            conn.commit()
            cursor.execute("select * from category where employee_id=? ",(employee_id,))
            records = cursor.fetchall()
            cursor.execute("select count(*) from category where employee_id=? ",(employee_id,))
            count=cursor.fetchone()[0]
            cursor.execute("select * from admin where employee_id=?",(employee_id))
            records2=cursor.fetchall()
            return render_template('modify_pending_approvals.html',show_popup=True,c_name=category,records2=records2,records=records,count=count,person=person,admins=admin,emps=emps,p_count=p_count,q=q,count1=count1)
           
    else:
        return render_template("login.html", show_expiry=True)
    
@app.route('/modify_pending_policy/<string:policy>',methods=['POST'])
def modify_pending_policy(policy):    
    session['policy']=policy
    if request.method == 'POST':
        # Fetch the record based on the reference number
        conn=pyodbc.connect('DRIVER={SQL Server};SERVER=LTVLCL62751\SQLEXPRESS;DATABASE=Sample;')

        cursor = conn.cursor()
        cursor.execute("SELECT * FROM policy_master WHERE policy = ?", (policy,))
        record = cursor.fetchone()
    action = request.form.get('action')
    if action == 'modify':
        return render_template('emp_modify_policy.html',record=record)
    elif action == 'delete':
        cursor.execute("delete from policy_master where policy=?",(policy,))
        conn.commit()
        return redirect('/modify_pending_policy_approvals')
    
    
def send_email_to_hod(email,name,employee_id,category,dept,level_number1,level1,level2,level3,level4,level5):
    SMTP_SERVER = 'appmail.larsentoubro.com'
    SMTP_PORT = 25
    SMTP_USERNAME = 'noreply.das@lntvalves.com'

    subject = f"Modification of category: {category} in {dept} Department"
    message = f"Employee name: {name} with ID: {employee_id} has modified {category} as level_number:{level_number1}, level1:{level1}, level2:{level2}, level3:{level3}, level4:{level4}, level5:{level5}\n\nPlease login to approve."


    msg = MIMEMultipart()
    msg['From'] = SMTP_USERNAME
    msg['To'] = email
    msg['Subject'] = subject
    msg.attach(MIMEText(message, 'plain'))

    server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
    server.starttls()
    server.login(SMTP_USERNAME, SMTP_PASSWORD)
    text = msg.as_string()
    server.sendmail(SMTP_USERNAME, email, text)
    server.quit()
@app.route('/modify_2_policy/<string:policy>',methods=['POST'])
def modify_2_policy(policy):
    if validate_token(session.get('employee_id'), session.get('token')):
        route= request.form['policy']
    
        levels = int(request.form['levels'])
    
        # Extract data for each level and sub-level
        level_data = []
        for i in range(1, levels + 1):
            level = request.form.get('level{}'.format(i))
            print(level)
            if i==1:
                sub_levels = request.form['numsub']
                sub_levels=int(sub_levels)
                sub_level_data = []
                for j in range(1, sub_levels + 1):
                    if i==1:
                        sub_level = request.form.get('sublevel{}SubLevel{}'.format(i, j))
                        sub_level_data.append(sub_level)
            
            else:
                level_data.append(level)
    
        # Now you can use the extracted data as needed
        # For example, you can print it or store it in a database
        print(sub_levels)
        print(sub_level_data)
        level_data += [''] * (5 - levels)
        sub_level_data += [''] * (7 - sub_levels)
        print(level_data)
        print(sub_level_data)
        level_data = [row.split('^')[2] if len(row.split('^')) > 2 else '' for row in level_data]
        sub_level_data=[row.split('^')[2] if len(row.split('^')) > 2 else '' for row in sub_level_data]
        cursor.execute('update policy_master set level_number=?,level1_number=?,level2=?,level3=?,level4=?,level5=?,level1_1=?,level1_2=?,level1_3=?,level1_4=?,level1_5=?,level1_6=?,level1_7=?  where policy=? and employee_id = ?',(levels,sub_levels)+tuple(level_data)+tuple(sub_level_data) + (route,employee_id))
        cursor.commit()
    
        return redirect('/modify_pending_policy_approvals')
    else:
        flash('Session expired. Please log in again.', 'error')
        return render_template("login.html", show_expiry=True)

@app.route('/modify_2',methods=['POST'])
def modify_2():
    category=request.form['category']
    old_category=session['category']
    employee_id=session['employee_id']
   
    dept=session['dept']      
            # Update the record in the database
    cursor.execute('insert into category (employee_id,dept,category_name) values (?,?,?)',(employee_id,dept,category))
    cursor.commit()
    cursor.execute('delete from category where category_name=?',(old_category))
    cursor.commit()
   
    session['category']=category
    cursor.execute("select name,dept from users where employee_id=?",(employee_id))
    r=cursor.fetchone()
    name=r[0]
    dept=r[1]
    cursor.execute("select email from users where dept=? and (ishod=? and isIS=?)",(dept,'yes','yes'))
    q = cursor.fetchone()
    email=q[0]
    if email:
        send_email_to_hod1(email,name,employee_id,category,dept)
    flash("Record modified successfully", "success")
    return redirect('/modify_pending_approvals')

import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

def send_email_to_hod1(email, name, employee_id, category, dept):
    # SMTP server configuration
    SMTP_SERVER = 'appmail.larsentoubro.com'
    SMTP_PORT = 25
    SMTP_USERNAME = 'noreply.das@lntvalves.com'

    # Email subject and message
    subject = f"Modification of category: {category} in {dept} Department"
    message = (
        f"Employee name: {name} with ID: {employee_id} has modified {category}.\n\n"
        "Please log in to approve."
    )

    # Create MIME email message
    msg = MIMEMultipart()
    msg['From'] = SMTP_USERNAME
    msg['To'] = email
    msg['Subject'] = subject
    msg.attach(MIMEText(message, 'plain'))

    # Initialize SMTP server
    try:
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)

        # Enable STARTTLS if supported
        try:
            server.starttls()
        except smtplib.SMTPNotSupportedError:
            print("STARTTLS extension not supported by server.")

        # Since the account does not require password authentication, the login step is skipped

        # Convert message to a string and send
        text = msg.as_string()
        server.sendmail(SMTP_USERNAME, email, text)

    except Exception as e:
        print(f"Error sending email: {e}")

    finally:
        # Quit the server
        server.quit()


@app.route('/hod_requests')
def hod_requests():
    dept = session.get('dept')
    cursor.execute("SELECT * FROM category_master WHERE dept = ? AND (stat IS NULL OR stat = '')", (dept,))
    records = cursor.fetchall()
    cursor.execute("select count(*) from category_master where dept=? and (stat is null or stat = '')",(dept,))
    count=cursor.fetchone()[0]
    cursor.execute("select * from admin where employee_id=?",(employee_id))
    records2=cursor.fetchall()
    return render_template('hod_category_master.html', records2=records2,records=records,count=count)

@app.route('/hod_category_master')
def hod_category_master():
    dept = session.get('dept')
    cursor.execute("SELECT * FROM category WHERE dept = ? AND (stat IS NULL OR stat = '')", (dept,))
    records = cursor.fetchall()
    employee_id=session.get('employee_id')
    admin=findadmin(employee_id) 
    q,p_count=penapp()
    update_count_cm()
    count1=session.get('count1')
    emps=userStat(employee_id)
    cursor.execute("select count(*) from category where dept=? and (stat is null or stat = '')",(dept,))
    c=cursor.fetchone()
    count=c[0]
    cursor.execute("select * from admin where employee_id=?",(employee_id))
    records2=cursor.fetchall()
    return render_template('hod_category_master.html',records2=records2,records=records,count=count,admins=admin,emps=emps,p_count=p_count,q=q,count1=count1)
    

@app.route('/hod_policy_master')
def hod_policy_master():
    dept = session.get('dept')
    cursor.execute("SELECT * FROM policy_master WHERE dept = ? AND (stat IS NULL OR stat = '')", (dept,))
    records = cursor.fetchall()
    cursor.execute("SELECT count(*) FROM policy_master WHERE dept = ? AND (stat IS NULL OR stat = '')", (dept,))
    c=cursor.fetchone()
    count=c[0]
    employee_id=session.get('employee_id')
    admin=findadmin(employee_id) 
    q,p_count=penapp()
    update_count_cm()
    count1=session.get('count1')
    emps=userStat(employee_id)
    return render_template('hod_policy_master.html', records=records,count=count,counts=admin,admins=admin,emps=emps,p_count=p_count,q=q,count1=count1)

from datetime import datetime

@app.route('/approve_selected_records', methods=['POST'])
def approve_selected_records():
    selected_records = request.form.getlist('selected_records')

    if not selected_records:
        flash("No records selected", "error")
        return redirect('/hod_requests')

    # Update the "stat" column for the selected records to 'Approved'
    conn=pyodbc.connect('DRIVER={SQL Server};SERVER=LTVLCL62751\SQLEXPRESS;DATABASE=Sample;')

    cursor = conn.cursor()
    cursor.execute("UPDATE category_master SET stat = 'Approved', DTA = CURRENT_TIMESTAMP WHERE category IN ({})".format(','.join('?' * len(selected_records))), selected_records)
    conn.commit()

    for category in selected_records:
        cursor.execute("Select employee_id, category, stat from category_master where category = ?", (category,))
        p = cursor.fetchone()
        employee_id = p[0]
        category = p[1]
        stat = p[2]
        cursor.execute("Select email from users where employee_id = ?", (employee_id,))
        q = cursor.fetchone()
        email = q[0]
        if email:
            send_emp_email(email, category, stat)

    flash("Selected records approved successfully", "success")
    return redirect('/hod_requests')


@app.route('/for_pending_policy_requests')
def for_pending_policy_requests():
    name=session.get('name')
    cursor.execute("select name from users_external where status='Active'")
    data=[row[0] for row in cursor.fetchall()]
    print(data)
    
    if name in data:
        if validate_token1(session.get('email'), session.get('token1')):
            cursor.execute("select level1_1,level1_2,level1_3,level1_4,level1_5,level1_6,level1_7,level2,level3,level4,level5,L1_1A,L1_2A,L1_3A,L1_4A,L1_5A,L1_6A,L1_7A, L2A, L3A, L4A, L5A, Remarks,refno,level1_number,policy,name,category,dept,employee_id,createdon,subject from approved_policy_records")
            records=cursor.fetchall()
            print(name)
            rec=[]
            external_id=session.get('external_id')
            print(external_id)
            count=0
   
            for record in records:
                level1_1 = record[0]
                level1_2 = record[1]
                level1_3 = record[2]
                level1_4 = record[3]
                level1_5 = record[4]
                level1_6 = record[5]
                level1_7 = record[6]
                level2 = record[7]
                level3 = record[8]
                level4 = record[9]
                level5 = record[10]
                L1_1A = record[11]
                L1_2A = record[12]
                L1_3A = record[13]
                L1_4A = record[14]
                L1_5A = record[15]
                L1_6A = record[16]
                L1_7A = record[17]
                L2A = record[18]
                L3A = record[19]
                L4A = record[20]
                L5A = record[21]
                Remarks = record[22]
                reference=record[23]
                level1_number=record[24]
                policy=record[25]
                name1=record[26]
                category=record[27]
                dept=record[28]
                empid=record[29]
                createdon=record[30]
                subject=record[31]
                #print(level2,Remarks,level1_number,L1_1A,L1_2A)
                #print(policy,reference,empid,name,category,dept)
                if (external_id==level1_1 and Remarks==None) and (L1_1A==None and L2A==None and L3A ==None and L4A==None and L5A == None):
                    rec.append([policy,reference,empid,name1,category,dept,createdon,subject,1])
                elif (external_id == level1_2 and Remarks==None) and (L1_2A==None and L2A==None and L3A ==None and L4A==None and L5A == None):
                    rec.append([policy,reference,empid,name1,category,dept,createdon,subject,1])  
                elif (external_id == level1_3 and Remarks==None) and (L1_3A==None and L2A==None and L3A ==None and L4A==None and L5A == None):
                    rec.append([policy,reference,empid,name1,category,dept,createdon,subject,1])
                elif (external_id == level1_4 and Remarks==None) and (L1_4A==None and L2A==None and L3A ==None and L4A==None and L5A == None):
                    rec.append([policy,reference,empid,name1,category,dept,createdon,subject,1])
                elif (external_id == level1_5 and Remarks==None) and (L1_5A==None and L2A==None and L3A ==None and L4A==None and L5A == None):
                    rec.append([policy,reference,empid,name1,category,dept,createdon,subject,1])
                elif (external_id == level1_6 and Remarks==None) and (L1_6A==None and L2A==None and L3A ==None and L4A==None and L5A == None):
                    rec.append([policy,reference,empid,name1,category,dept,createdon,subject,1])
                elif (external_id == level1_7 and Remarks==None) and (L1_7A==None and L2A==None and L3A ==None and L4A==None and L5A == None):
                    rec.append([policy,reference,empid,name1,category,dept,createdon,subject,1])
                elif (external_id == level2 and Remarks==None and L2A==None) and ((level1_number =='1' and L1_1A=='Approved') or (level1_number=='2' and L1_1A=='Approved' and L1_2A=='Approved') or (level1_number=='3' and L1_1A=='Approved' and L1_2A=='Approved' and L1_3A== 'Approved') or (level1_number=='4' and L1_1A=='Approved' and L1_2A=='Approved' and L1_3A == 'Approved' and L1_4A == 'Approved') or (level1_number=='5' and L1_1A=='Approved' and L1_2A=='Approved' and L1_3A=='Approved' and L1_4A=='Approved' and L1_5A=='Approved') or (level1_number=='6' and L1_1A=='Approved'and L1_2A=='Approved' and L1_3A=='Approved' and L1_4A=='Appproved' and L1_5A=='Approved' and L1_6A=='Approved') or (level1_number=='7' and L1_1A=='Approved' and L1_2A=='Approved' and L1_3A=='Approved' and L1_4A=='Approved' and L1_5A=='Approved' and L1_6A=='Approved' and L1_7A=='Approved')):
                    rec.append([policy,reference,empid,name1,category,dept,createdon,subject,0])  
                elif (external_id == level3 and Remarks==None and L3A==None) and ((level1_number =='1' and L1_1A=='Approved') or (level1_number=='2' and L1_1A=='Approved' and L1_2A=='Approved') or (level1_number=='3' and L1_1A=='Approved' and L1_2A=='Approved' and L1_3A== 'Approved') or (level1_number=='4' and L1_1A=='Approved' and L1_2A=='Approved' and L1_3A == 'Approved' and L1_4A == 'Approved') or (level1_number=='5' and L1_1A=='Approved' and L1_2A=='Approved' and L1_3A=='Approved' and L1_4A=='Approved' and L1_5A=='Approved') or (level1_number=='6' and L1_1A=='Approved'and L1_2A=='Approved' and L1_3A=='Approved' and L1_4A=='Appproved' and L1_5A=='Approved' and L1_6A=='Approved') or (level1_number=='7' and L1_1A=='Approved' and L1_2A=='Approved' and L1_3A=='Approved' and L1_4A=='Approved' and L1_5A=='Approved' and L1_6A=='Approved' and L1_7A=='Approved')):
                    rec.append([policy,reference,empid,name1,category,dept,createdon,subject,0])  
                elif (external_id == level4 and Remarks==None and L4A==None) and ((level1_number =='1' and L1_1A=='Approved') or (level1_number=='2' and L1_1A=='Approved' and L1_2A=='Approved') or (level1_number=='3' and L1_1A=='Approved' and L1_2A=='Approved' and L1_3A== 'Approved') or (level1_number=='4' and L1_1A=='Approved' and L1_2A=='Approved' and L1_3A == 'Approved' and L1_4A == 'Approved') or (level1_number=='5' and L1_1A=='Approved' and L1_2A=='Approved' and L1_3A=='Approved' and L1_4A=='Approved' and L1_5A=='Approved') or (level1_number=='6' and L1_1A=='Approved'and L1_2A=='Approved' and L1_3A=='Approved' and L1_4A=='Appproved' and L1_5A=='Approved' and L1_6A=='Approved') or (level1_number=='7' and L1_1A=='Approved' and L1_2A=='Approved' and L1_3A=='Approved' and L1_4A=='Approved' and L1_5A=='Approved' and L1_6A=='Approved' and L1_7A=='Approved')):
                    rec.append([policy,reference,empid,name1,category,dept,createdon,subject,0])
                elif (external_id == level5 and Remarks==None and L5A==None) and ((level1_number =='1' and L1_1A=='Approved') or (level1_number=='2' and L1_1A=='Approved' and L1_2A=='Approved') or (level1_number=='3' and L1_1A=='Approved' and L1_2A=='Approved' and L1_3A== 'Approved') or (level1_number=='4' and L1_1A=='Approved' and L1_2A=='Approved' and L1_3A == 'Approved' and L1_4A == 'Approved') or (level1_number=='5' and L1_1A=='Approved' and L1_2A=='Approved' and L1_3A=='Approved' and L1_4A=='Approved' and L1_5A=='Approved') or (level1_number=='6' and L1_1A=='Approved'and L1_2A=='Approved' and L1_3A=='Approved' and L1_4A=='Appproved' and L1_5A=='Approved' and L1_6A=='Approved') or (level1_number=='7' and L1_1A=='Approved' and L1_2A=='Approved' and L1_3A=='Approved' and L1_4A=='Approved' and L1_5A=='Approved' and L1_6A=='Approved' and L1_7A=='Approved')):
                    rec.append([policy,reference,empid,name1,category,dept,createdon,subject,0])  
                count+=1
        #if rec is None and ishod=='yes' and isIS=='yes':
        #    return redirect(url_for('hod_login'))
        #elif rec is None and ishod=='no' and isIS=='yes':
        #    return redirect(url_for('is_login'))
        #else:
        #    print('hi')
            isexternal='yes'
            admin=[]
            q,p_count=penapp()
            update_count_cm()
            count1=session.get('count1')
            emps=[]
            current_date = datetime.now().strftime('%d/%m/%Y')
            return render_template('policy_requests.html', isexternal=isexternal, rec=rec,count=len(rec),counts=admin,admins=admin,emps=emps,p_count=p_count,q=q,count1=count1,current_date=current_date,datetime=datetime) 
            
        else:
            flash('Session expired. Please log in again.', 'error')
            cursor.execute("SELECT category FROM category_external")
            categories=[row[0] for row in cursor.fetchall()]
            return render_template("Others.html", show_expiry=True,active_form='login',categories=categories)
    else:
        if validate_token(session.get('employee_id'), session.get('token')):
            cursor.execute("select level1_1,level1_2,level1_3,level1_4,level1_5,level1_6,level1_7,level2,level3,level4,level5,L1_1A,L1_2A,L1_3A,L1_4A,L1_5A,L1_6A,L1_7A, L2A, L3A, L4A, L5A, Remarks,refno,level1_number,policy,name,category,dept,employee_id,createdon,subject from approved_policy_records")
            records=cursor.fetchall()
   
            employee_id=session.get('employee_id')
   
            cursor.execute("select name, ishod, isIS from users where employee_id=?",(employee_id,))
            p=cursor.fetchone()
            name=p[0]
            ishod= p[1]
            isIS=p[2]
            session['name']=name
            print(name)
            rec=[]
            count=0
   
            for record in records:
                level1_1 = record[0]
                level1_2 = record[1]
                level1_3 = record[2]
                level1_4 = record[3]
                level1_5 = record[4]
                level1_6 = record[5]
                level1_7 = record[6]
                level2 = record[7]
                level3 = record[8]
                level4 = record[9]
                level5 = record[10]
                L1_1A = record[11]
                L1_2A = record[12]
                L1_3A = record[13]
                L1_4A = record[14]
                L1_5A = record[15]
                L1_6A = record[16]
                L1_7A = record[17]
                L2A = record[18]
                L3A = record[19]
                L4A = record[20]
                L5A = record[21]
                Remarks = record[22]
                reference=record[23]
                level1_number=record[24]
                policy=record[25]
                name1=record[26]
                category=record[27]
                dept=record[28]
                empid=record[29]
                createdon=record[30]
                subject=record[31]
                #print(level2,Remarks,level1_number,L1_1A,L1_2A)
                #print(policy,reference,empid,name,category,dept)
                if (employee_id==level1_1 and Remarks==None) and (L1_1A==None and L2A==None and L3A ==None and L4A==None and L5A == None):
                    rec.append([policy,reference,empid,name1,category,dept,createdon,subject,1])
                elif (employee_id == level1_2 and Remarks==None) and (L1_2A==None and L2A==None and L3A ==None and L4A==None and L5A == None):
                    rec.append([policy,reference,empid,name1,category,dept,createdon,subject,1])  
                elif (employee_id == level1_3 and Remarks==None) and (L1_3A==None and L2A==None and L3A ==None and L4A==None and L5A == None):
                    rec.append([policy,reference,empid,name1,category,dept,createdon,subject,1])
                elif (employee_id == level1_4 and Remarks==None) and (L1_4A==None and L2A==None and L3A ==None and L4A==None and L5A == None):
                    rec.append([policy,reference,empid,name1,category,dept,createdon,subject,1])
                elif (employee_id == level1_5 and Remarks==None) and (L1_5A==None and L2A==None and L3A ==None and L4A==None and L5A == None):
                    rec.append([policy,reference,empid,name1,category,dept,createdon,subject,1])
                elif (employee_id == level1_6 and Remarks==None) and (L1_6A==None and L2A==None and L3A ==None and L4A==None and L5A == None):
                    rec.append([policy,reference,empid,name1,category,dept,createdon,subject,1])
                elif (employee_id == level1_7 and Remarks==None) and (L1_7A==None and L2A==None and L3A ==None and L4A==None and L5A == None):
                    rec.append([policy,reference,empid,name1,category,dept,createdon,subject,1])
                elif (employee_id == level2 and Remarks==None and L2A==None) and ((level1_number =='1' and L1_1A=='Approved') or (level1_number=='2' and L1_1A=='Approved' and L1_2A=='Approved') or (level1_number=='3' and L1_1A=='Approved' and L1_2A=='Approved' and L1_3A== 'Approved') or (level1_number=='4' and L1_1A=='Approved' and L1_2A=='Approved' and L1_3A == 'Approved' and L1_4A == 'Approved') or (level1_number=='5' and L1_1A=='Approved' and L1_2A=='Approved' and L1_3A=='Approved' and L1_4A=='Approved' and L1_5A=='Approved') or (level1_number=='6' and L1_1A=='Approved'and L1_2A=='Approved' and L1_3A=='Approved' and L1_4A=='Appproved' and L1_5A=='Approved' and L1_6A=='Approved') or (level1_number=='7' and L1_1A=='Approved' and L1_2A=='Approved' and L1_3A=='Approved' and L1_4A=='Approved' and L1_5A=='Approved' and L1_6A=='Approved' and L1_7A=='Approved')):
                    rec.append([policy,reference,empid,name1,category,dept,createdon,subject,0])  
                elif (employee_id == level3 and Remarks==None and L3A==None) and ((level1_number =='1' and L1_1A=='Approved') or (level1_number=='2' and L1_1A=='Approved' and L1_2A=='Approved') or (level1_number=='3' and L1_1A=='Approved' and L1_2A=='Approved' and L1_3A== 'Approved') or (level1_number=='4' and L1_1A=='Approved' and L1_2A=='Approved' and L1_3A == 'Approved' and L1_4A == 'Approved') or (level1_number=='5' and L1_1A=='Approved' and L1_2A=='Approved' and L1_3A=='Approved' and L1_4A=='Approved' and L1_5A=='Approved') or (level1_number=='6' and L1_1A=='Approved'and L1_2A=='Approved' and L1_3A=='Approved' and L1_4A=='Appproved' and L1_5A=='Approved' and L1_6A=='Approved') or (level1_number=='7' and L1_1A=='Approved' and L1_2A=='Approved' and L1_3A=='Approved' and L1_4A=='Approved' and L1_5A=='Approved' and L1_6A=='Approved' and L1_7A=='Approved')):
                    rec.append([policy,reference,empid,name1,category,dept,createdon,subject,0])  
                elif (employee_id == level4 and Remarks==None and L4A==None) and ((level1_number =='1' and L1_1A=='Approved') or (level1_number=='2' and L1_1A=='Approved' and L1_2A=='Approved') or (level1_number=='3' and L1_1A=='Approved' and L1_2A=='Approved' and L1_3A== 'Approved') or (level1_number=='4' and L1_1A=='Approved' and L1_2A=='Approved' and L1_3A == 'Approved' and L1_4A == 'Approved') or (level1_number=='5' and L1_1A=='Approved' and L1_2A=='Approved' and L1_3A=='Approved' and L1_4A=='Approved' and L1_5A=='Approved') or (level1_number=='6' and L1_1A=='Approved'and L1_2A=='Approved' and L1_3A=='Approved' and L1_4A=='Appproved' and L1_5A=='Approved' and L1_6A=='Approved') or (level1_number=='7' and L1_1A=='Approved' and L1_2A=='Approved' and L1_3A=='Approved' and L1_4A=='Approved' and L1_5A=='Approved' and L1_6A=='Approved' and L1_7A=='Approved')):
                    rec.append([policy,reference,empid,name1,category,dept,createdon,subject,0])
                elif (employee_id == level5 and Remarks==None and L5A==None) and ((level1_number =='1' and L1_1A=='Approved') or (level1_number=='2' and L1_1A=='Approved' and L1_2A=='Approved') or (level1_number=='3' and L1_1A=='Approved' and L1_2A=='Approved' and L1_3A== 'Approved') or (level1_number=='4' and L1_1A=='Approved' and L1_2A=='Approved' and L1_3A == 'Approved' and L1_4A == 'Approved') or (level1_number=='5' and L1_1A=='Approved' and L1_2A=='Approved' and L1_3A=='Approved' and L1_4A=='Approved' and L1_5A=='Approved') or (level1_number=='6' and L1_1A=='Approved'and L1_2A=='Approved' and L1_3A=='Approved' and L1_4A=='Appproved' and L1_5A=='Approved' and L1_6A=='Approved') or (level1_number=='7' and L1_1A=='Approved' and L1_2A=='Approved' and L1_3A=='Approved' and L1_4A=='Approved' and L1_5A=='Approved' and L1_6A=='Approved' and L1_7A=='Approved')):
                    rec.append([policy,reference,empid,name1,category,dept,createdon,subject,0])  
                count+=1
        #if rec is None and ishod=='yes' and isIS=='yes':
        #    return redirect(url_for('hod_login'))
        #elif rec is None and ishod=='no' and isIS=='yes':
        #    return redirect(url_for('is_login'))
        #else:
        #    print('hi')
            isexternal='no'
            person=findperson(employee_id)
            admin=findadmin(employee_id)
            q,p_count=penapp()
            update_count_cm()
            count1=session.get('count1')
            emps=userStat(employee_id)
            current_date = datetime.now().strftime('%d/%m/%Y')
            return render_template('policy_requests.html', isexternal=isexternal ,rec=rec,count=len(rec),person=person,counts=admin,admins=admin,emps=emps,p_count=p_count,q=q,count1=count1,current_date=current_date,datetime=datetime)
        else:
            flash('Session expired. Please log in again.', 'error')
            return render_template("login.html", show_expiry=True)
    
@app.route('/view_approved_requests')
def view_approved_requests():
    name=session.get('name')
    cursor.execute("select name from users_external where status='Active'")
    data=[row[0] for row in cursor.fetchall()]
    print(data)
    if name in data:
        if validate_token1(session.get('email'), session.get('token1')):
            cursor.execute("select level1_1,level1_2,level1_3,level1_4,level1_5,level1_6,level1_7,level2,level3,level4,level5, L1_1A, L1_2A, L1_3A, L1_4A, L1_5A, L1_6A, L1_7A, L2A, L3A, L4A, L5A,level_number,level1_number,refno,policy,category,name,employee_id,subject,dept,status from approved_policy_records")
            records=cursor.fetchall()
            name=session.get('name')
            rec=[]
            external_id=session.get('external_id')
            count=0
            currently_with_number=[]
            currently_with_list=[]
            r=0
            for record in records:
                level1_1=record[0]
                level1_2=record[1]
                level1_3=record[2]
                level1_4=record[3]
                level1_5=record[4]
                level1_6=record[5]
                level1_7=record[6]
                level2=record[7]
                level3=record[8]
                level4=record[9]
                level5=record[10]
                L1_1A=record[11]
                L1_2A=record[12]
                L1_3A=record[13]
                L1_4A=record[14]
                L1_5A=record[15]
                L1_6A=record[16]
                L1_7A=record[17]
                L2_A=record[18]
                L3_A=record[19]
                L4_A=record[20]
                L5_A=record[21]
                level_number=int(record[22])
                level1_number=int(record[23])
                refno=record[24]
                policy1=record[25]
                category1=record[26]
                name1=record[27]
                id1=record[28]
                subject=record[29]
                deptt=record[30]
                status=record[31]
                if (external_id==level1_1) and (L1_1A=='Approved'):
                    temp=[]
                    temp.extend([refno,id1,name1,category1,policy1,subject,deptt])
                    rec.append(temp)
                    sublevel_names=[level1_1,level1_2,level1_3,level1_4,level1_5,level1_6,level1_7]
                    level_names=[level2,level3,level4,level5]
                    sublevels_approval=[L1_1A,L1_2A,L1_3A,L1_4A,L1_5A,L1_6A,L1_7A]
                    levels_approval=[L2_A,L3_A,L4_A,L5_A]
                    currently_with_list.append([])
                    if status=='Approved':
                        currently_with_list[r].append('Approved')
                    elif status=='Declined':
                        currently_with_list[r].append('Declined')
                    else:
                        flag=0
                        for i in range(level_number):
                            if i==0:
                                for j in range(level1_number):
                                    if sublevels_approval[j]==None:
                                #currently_with_number.append(1)
                                        currently_with_list[r].append(get_user_info(sublevel_names[j]))
                                        flag=1
                                    elif sublevels_approval[j]=='Declined':
                                        currently_with_list[r]=[]
                                        currently_with_list[r].append(get_user_info(id1))
                                        flag=1
                                        break
                            else:
                                if flag==1:
                                    currently_with_number.append(1)
                                    break
                                else:
                                    if levels_approval[i-1]==None:
                                        currently_with_number.append(i+1)
                                        currently_with_list[r].append(get_user_info(level_names[j]))
                                        break
                                    elif levels_approval[i-1]=='Declined':
                                        currently_with_number.append(i+1)
                                        currently_with_list[r].append(get_user_info(id1))
                                        break
                    r+=1
                    print(currently_with_list)
                elif (external_id==level1_2) and (L1_2A=='Approved'):
                    temp=[]
                    temp.extend([refno,id1,name1,category1,policy1,subject,deptt])
                    rec.append(temp)
                    sublevel_names=[level1_1,level1_2,level1_3,level1_4,level1_5,level1_6,level1_7]
                    level_names=[level2,level3,level4,level5]
                    sublevels_approval=[L1_1A,L1_2A,L1_3A,L1_4A,L1_5A,L1_6A,L1_7A]
                    levels_approval=[L2_A,L3_A,L4_A,L5_A]
                    currently_with_list.append([])
                    if status=='Approved':
                        currently_with_list[r].append('Approved')
                    elif status=='Declined':
                        currently_with_list[r].append('Declined')
                    else:
                        flag=0
                        for i in range(level_number):
                            if i==0:
                                for j in range(level1_number):
                                    if sublevels_approval[j]==None:
                                #currently_with_number.append(1)
                                        currently_with_list[r].append(get_user_info(sublevel_names[j]))
                                        flag=1
                                    elif sublevels_approval[j]=='Declined':
                                        currently_with_list[r]=[]
                                        currently_with_list[r].append(get_user_info(id1))
                                        flag=1
                                        break
                            else:
                                if flag==1:
                                    currently_with_number.append(1)
                                    break
                                else:
                                    if levels_approval[i-1]==None:
                                        currently_with_number.append(i+1)
                                        currently_with_list[r].append(get_user_info(level_names[j]))
                                        break
                                    elif levels_approval[i-1]=='Declined':
                                        currently_with_number.append(i+1)
                                        currently_with_list[r].append(get_user_info(id1))
                                        break
                    r+=1
                    print(currently_with_list)

                elif (external_id==level1_3) and (L1_3A=='Approved'):
                    temp=[]
                    temp.extend([refno,id1,name1,category1,policy1,subject,deptt])
                    rec.append(temp)
                    sublevel_names=[level1_1,level1_2,level1_3,level1_4,level1_5,level1_6,level1_7]
                    level_names=[level2,level3,level4,level5]
                    sublevels_approval=[L1_1A,L1_2A,L1_3A,L1_4A,L1_5A,L1_6A,L1_7A]
                    levels_approval=[L2_A,L3_A,L4_A,L5_A]
                    currently_with_list.append([])
                    if status=='Approved':
                        currently_with_list[r].append('Approved')
                    elif status=='Declined':
                        currently_with_list[r].append('Declined')
                    else:
                        flag=0
                        for i in range(level_number):
                            if i==0:
                                for j in range(level1_number):
                                    if sublevels_approval[j]==None:
                                #currently_with_number.append(1)
                                        currently_with_list[r].append(get_user_info(sublevel_names[j]))
                                        flag=1
                                    elif sublevels_approval[j]=='Declined':
                                        currently_with_list[r]=[]
                                        currently_with_list[r].append(get_user_info(id1))
                                        flag=1
                                        break
                            else:
                                if flag==1:
                                    currently_with_number.append(1)
                                    break
                                else:
                                    if levels_approval[i-1]==None:
                                        currently_with_number.append(i+1)
                                        currently_with_list[r].append(get_user_info(level_names[j]))
                                        break
                                    elif levels_approval[i-1]=='Declined':
                                        currently_with_number.append(i+1)
                                        currently_with_list[r].append(get_user_info(id1))
                                        break
                    r+=1
                    print(currently_with_list)
                elif (external_id==level1_4) and (L1_4A=='Approved'):
                    temp=[]
                    temp.extend([refno,id1,name1,category1,policy1,subject,deptt])
                    rec.append(temp)
                    sublevel_names=[level1_1,level1_2,level1_3,level1_4,level1_5,level1_6,level1_7]
                    level_names=[level2,level3,level4,level5]
                    sublevels_approval=[L1_1A,L1_2A,L1_3A,L1_4A,L1_5A,L1_6A,L1_7A]
                    levels_approval=[L2_A,L3_A,L4_A,L5_A]
                    currently_with_list.append([])
                    if status=='Approved':
                        currently_with_list[r].append('Approved')
                    elif status=='Declined':
                        currently_with_list[r].append('Declined')
                    else:
                        flag=0
                        for i in range(level_number):
                            if i==0:
                                for j in range(level1_number):
                                    if sublevels_approval[j]==None:
                                #currently_with_number.append(1)
                                        currently_with_list[r].append(get_user_info(sublevel_names[j]))
                                        flag=1
                                    elif sublevels_approval[j]=='Declined':
                                        currently_with_list[r]=[]
                                        currently_with_list[r].append(get_user_info(id1))
                                        flag=1
                                        break
                            else:
                                if flag==1:
                                    currently_with_number.append(1)
                                    break
                                else:
                                    if levels_approval[i-1]==None:
                                        currently_with_number.append(i+1)
                                        currently_with_list[r].append(get_user_info(level_names[j]))
                                        break
                                    elif levels_approval[i-1]=='Declined':
                                        currently_with_number.append(i+1)
                                        currently_with_list[r].append(get_user_info(id1))
                                        break
                    r+=1
                    print(currently_with_list)
                elif (external_id==level1_5) and (L1_5A=='Approved'):
                    temp=[]
                    temp.extend([refno,id1,name1,category1,policy1,subject,deptt])
                    rec.append(temp)
                    sublevel_names=[level1_1,level1_2,level1_3,level1_4,level1_5,level1_6,level1_7]
                    level_names=[level2,level3,level4,level5]
                    sublevels_approval=[L1_1A,L1_2A,L1_3A,L1_4A,L1_5A,L1_6A,L1_7A]
                    levels_approval=[L2_A,L3_A,L4_A,L5_A]
                    currently_with_list.append([])
                    if status=='Approved':
                        currently_with_list[r].append('Approved')
                    elif status=='Declined':
                        currently_with_list[r].append('Declined')
                    else:
                        flag=0
                        for i in range(level_number):
                            if i==0:
                                for j in range(level1_number):
                                    if sublevels_approval[j]==None:
                                #currently_with_number.append(1)
                                        currently_with_list[r].append(get_user_info(sublevel_names[j]))
                                        flag=1
                                    elif sublevels_approval[j]=='Declined':
                                        currently_with_list[r]=[]
                                        currently_with_list[r].append(get_user_info(id1))
                                        flag=1
                                        break
                            else:
                                if flag==1:
                                    currently_with_number.append(1)
                                    break
                                else:
                                    if levels_approval[i-1]==None:
                                        currently_with_number.append(i+1)
                                        currently_with_list[r].append(get_user_info(level_names[j]))
                                        break
                                    elif levels_approval[i-1]=='Declined':
                                        currently_with_number.append(i+1)
                                        currently_with_list[r].append(get_user_info(id1))
                                        break
                    r+=1
                    print(currently_with_list)
                elif (external_id==level1_6) and (L1_6A=='Approved'):
                    temp=[]
                    temp.extend([refno,id1,name1,category1,policy1,subject,deptt])
                    rec.append(temp)
                    sublevel_names=[level1_1,level1_2,level1_3,level1_4,level1_5,level1_6,level1_7]
                    level_names=[level2,level3,level4,level5]
                    sublevels_approval=[L1_1A,L1_2A,L1_3A,L1_4A,L1_5A,L1_6A,L1_7A]
                    levels_approval=[L2_A,L3_A,L4_A,L5_A]
                    currently_with_list.append([])
                    if status=='Approved':
                        currently_with_list[r].append('Approved')
                    elif status=='Declined':
                        currently_with_list[r].append('Declined')
                    else:
                        flag=0
                        for i in range(level_number):
                            if i==0:
                                for j in range(level1_number):
                                    if sublevels_approval[j]==None:
                                #currently_with_number.append(1)
                                        currently_with_list[r].append(get_user_info(sublevel_names[j]))
                                        flag=1
                                    elif sublevels_approval[j]=='Declined':
                                        currently_with_list[r]=[]
                                        currently_with_list[r].append(get_user_info(id1))
                                        flag=1
                                        break
                            else:
                                if flag==1:
                                    currently_with_number.append(1)
                                    break
                                else:
                                    if levels_approval[i-1]==None:
                                        currently_with_number.append(i+1)
                                        currently_with_list[r].append(get_user_info(level_names[j]))
                                        break
                                    elif levels_approval[i-1]=='Declined':
                                        currently_with_number.append(i+1)
                                        currently_with_list[r].append(get_user_info(id1))
                                        break
                    r+=1
                    print(currently_with_list)
                elif (external_id==level1_7) and (L1_7A=='Approved'):
                    temp=[]
                    temp.extend([refno,id1,name1,category1,policy1,subject,deptt])
                    rec.append(temp)
                    sublevel_names=[level1_1,level1_2,level1_3,level1_4,level1_5,level1_6,level1_7]
                    level_names=[level2,level3,level4,level5]
                    sublevels_approval=[L1_1A,L1_2A,L1_3A,L1_4A,L1_5A,L1_6A,L1_7A]
                    levels_approval=[L2_A,L3_A,L4_A,L5_A]
                    currently_with_list.append([])
                    if status=='Approved':
                        currently_with_list[r].append('Approved')
                    elif status=='Declined':
                        currently_with_list[r].append('Declined')
                    else:
                        flag=0
                        for i in range(level_number):
                            if i==0:
                                for j in range(level1_number):
                                    if sublevels_approval[j]==None:
                                #currently_with_number.append(1)
                                        currently_with_list[r].append(get_user_info(sublevel_names[j]))
                                        flag=1
                                    elif sublevels_approval[j]=='Declined':
                                        currently_with_list[r]=[]
                                        currently_with_list[r].append(get_user_info(id1))
                                        flag=1
                                        break
                            else:
                                if flag==1:
                                    currently_with_number.append(1)
                                    break
                                else:
                                    if levels_approval[i-1]==None:
                                        currently_with_number.append(i+1)
                                        currently_with_list[r].append(get_user_info(level_names[j]))
                                        break
                                    elif levels_approval[i-1]=='Declined':
                                        currently_with_number.append(i+1)
                                        currently_with_list[r].append(get_user_info(id1))
                                        break
                    r+=1
                    print(currently_with_list)
                elif (external_id==level2) and (L2_A=='Approved'):
                    temp=[]
                    temp.extend([refno,id1,name1,category1,policy1,subject,deptt])
                    rec.append(temp)
                    sublevel_names=[level1_1,level1_2,level1_3,level1_4,level1_5,level1_6,level1_7]
                    level_names=[level2,level3,level4,level5]
                    sublevels_approval=[L1_1A,L1_2A,L1_3A,L1_4A,L1_5A,L1_6A,L1_7A]
                    levels_approval=[L2_A,L3_A,L4_A,L5_A]
                    currently_with_list.append([])
                    if status=='Approved':
                        currently_with_list[r].append('Approved')
                    elif status=='Declined':
                        currently_with_list[r].append('Declined')
                    else:
                        flag=0
                        for i in range(level_number):
                            if i==0:
                                for j in range(level1_number):
                                    if sublevels_approval[j]==None:
                                #currently_with_number.append(1)
                                        currently_with_list[r].append(get_user_info(sublevel_names[j]))
                                        flag=1
                                    elif sublevels_approval[j]=='Declined':
                                        currently_with_list[r]=[]
                                        currently_with_list[r].append(get_user_info(id1))
                                        flag=1
                                        break
                            else:
                                if flag==1:
                                    currently_with_number.append(1)
                                    break
                                else:
                                    if levels_approval[i-1]==None:
                                        currently_with_number.append(i+1)
                                        currently_with_list[r].append(get_user_info(level_names[j]))
                                        break
                                    elif levels_approval[i-1]=='Declined':
                                        currently_with_number.append(i+1)
                                        currently_with_list[r].append(get_user_info(id1))
                                        break
                    r+=1
                    print(currently_with_list)
                elif (external_id==level3) and (L3_A=='Approved'):
                    temp=[]
                    temp.extend([refno,id1,name1,category1,policy1,subject,deptt])
                    rec.append(temp)
                    sublevel_names=[level1_1,level1_2,level1_3,level1_4,level1_5,level1_6,level1_7]
                    level_names=[level2,level3,level4,level5]
                    sublevels_approval=[L1_1A,L1_2A,L1_3A,L1_4A,L1_5A,L1_6A,L1_7A]
                    levels_approval=[L2_A,L3_A,L4_A,L5_A]
                    currently_with_list.append([])
                    if status=='Approved':
                        currently_with_list[r].append('Approved')
                    elif status=='Declined':
                        currently_with_list[r].append('Declined')
                    else:
                        flag=0
                        for i in range(level_number):
                            if i==0:
                                for j in range(level1_number):
                                    if sublevels_approval[j]==None:
                                #currently_with_number.append(1)
                                        currently_with_list[r].append(get_user_info(sublevel_names[j]))
                                        flag=1
                                    elif sublevels_approval[j]=='Declined':
                                        currently_with_list[r]=[]
                                        currently_with_list[r].append(get_user_info(id1))
                                        flag=1
                                        break
                            else:
                                if flag==1:
                                    currently_with_number.append(1)
                                    break
                                else:
                                    if levels_approval[i-1]==None:
                                        currently_with_number.append(i+1)
                                        currently_with_list[r].append(get_user_info(level_names[j]))
                                        break
                                    elif levels_approval[i-1]=='Declined':
                                        currently_with_number.append(i+1)
                                        currently_with_list[r].append(get_user_info(id1))
                                        break
                    r+=1
                    print(currently_with_list)
                elif (external_id==level4) and (L4_A=='Approved'):
                    temp=[]
                    temp.extend([refno,id1,name1,category1,policy1,subject,deptt])
                    rec.append(temp)
                    sublevel_names=[level1_1,level1_2,level1_3,level1_4,level1_5,level1_6,level1_7]
                    level_names=[level2,level3,level4,level5]
                    sublevels_approval=[L1_1A,L1_2A,L1_3A,L1_4A,L1_5A,L1_6A,L1_7A]
                    levels_approval=[L2_A,L3_A,L4_A,L5_A]
                    currently_with_list.append([])
                    if status=='Approved':
                        currently_with_list[r].append('Approved')
                    elif status=='Declined':
                        currently_with_list[r].append('Declined')
                    else:
                        flag=0
                        for i in range(level_number):
                            if i==0:
                                for j in range(level1_number):
                                    if sublevels_approval[j]==None:
                                #currently_with_number.append(1)
                                        currently_with_list[r].append(get_user_info(sublevel_names[j]))
                                        flag=1
                                    elif sublevels_approval[j]=='Declined':
                                        currently_with_list[r]=[]
                                        currently_with_list[r].append(get_user_info(id1))
                                        flag=1
                                        break
                            else:
                                if flag==1:
                                    currently_with_number.append(1)
                                    break
                                else:
                                    if levels_approval[i-1]==None:
                                        currently_with_number.append(i+1)
                                        currently_with_list[r].append(get_user_info(level_names[j]))
                                        break
                                    elif levels_approval[i-1]=='Declined':
                                        currently_with_number.append(i+1)
                                        currently_with_list[r].append(get_user_info(id1))
                                        break
                    r+=1
                    print(currently_with_list)
                elif (external_id==level5) and (L5_A=='Approved'):
                    temp=[]
                    temp.extend([refno,id1,name1,category1,policy1,subject,deptt])
                    rec.append(temp)
                    sublevel_names=[level1_1,level1_2,level1_3,level1_4,level1_5,level1_6,level1_7]
                    level_names=[level2,level3,level4,level5]
                    sublevels_approval=[L1_1A,L1_2A,L1_3A,L1_4A,L1_5A,L1_6A,L1_7A]
                    levels_approval=[L2_A,L3_A,L4_A,L5_A]
                    currently_with_list.append([])
                    if status=='Approved':
                        currently_with_list[r].append('Approved')
                    elif status=='Declined':
                        currently_with_list[r].append('Declined')
                    else:
                        flag=0
                        for i in range(level_number):
                            if i==0:
                                for j in range(level1_number):
                                    if sublevels_approval[j]==None:
                                #currently_with_number.append(1)
                                        currently_with_list[r].append(get_user_info(sublevel_names[j]))
                                        flag=1
                                    elif sublevels_approval[j]=='Declined':
                                        currently_with_list[r]=[]
                                        currently_with_list[r].append(get_user_info(id1))
                                        flag=1
                                        break
                            else:
                                if flag==1:
                                    currently_with_number.append(1)
                                    break
                                else:
                                    if levels_approval[i-1]==None:
                                        currently_with_number.append(i+1)
                                        currently_with_list[r].append(get_user_info(level_names[j]))
                                        break
                                    elif levels_approval[i-1]=='Declined':
                                        currently_with_number.append(i+1)
                                        currently_with_list[r].append(get_user_info(id1))
                                        break
                    r+=1
                    print(currently_with_list)
                count+=1
                
            isexternal='yes'
            admin=[]
            q,p_count=penapp()
            update_count_cm()
            count1=session.get('count1')
            emps=[]
            combined_data = list(zip(rec, currently_with_list))
            return render_template('view_approved_records.html',combined_data=combined_data,rec=rec,count=len(rec),isexternal=isexternal,counts=admin,admins=admin,emps=emps,p_count=p_count,q=q,count1=count1)
        else:
            flash('Session expired. Please log in again.', 'error')
            cursor.execute("SELECT category FROM category_external")
            categories=[row[0] for row in cursor.fetchall()]
            return render_template("Others.html", show_expiry=True,active_form='login',categories=categories)
    else:
        if validate_token(session.get('employee_id'), session.get('token')):
            cursor.execute("select level1_1,level1_2,level1_3,level1_4,level1_5,level1_6,level1_7,level2,level3,level4,level5, L1_1A, L1_2A, L1_3A, L1_4A, L1_5A, L1_6A, L1_7A, L2A, L3A, L4A, L5A,level_number,level1_number,refno,policy,category,name,employee_id,subject,dept,status from approved_policy_records")
            records=cursor.fetchall()
            employee_id=session.get('employee_id')
            name=session.get('name')
            rec=[]
            count=0
            currently_with_number=[]
            currently_with_list=[]
            r=0
            for record in records:
                level1_1=record[0]
                level1_2=record[1]
                level1_3=record[2]
                level1_4=record[3]
                level1_5=record[4]
                level1_6=record[5]
                level1_7=record[6]
                level2=record[7]
                level3=record[8]
                level4=record[9]
                level5=record[10]
                L1_1A=record[11]
                L1_2A=record[12]
                L1_3A=record[13]
                L1_4A=record[14]
                L1_5A=record[15]
                L1_6A=record[16]
                L1_7A=record[17]
                L2_A=record[18]
                L3_A=record[19]
                L4_A=record[20]
                L5_A=record[21]
                level_number=int(record[22])
                level1_number=int(record[23])
                refno=record[24]
                policy1=record[25]
                category1=record[26]
                name1=record[27]
                id1=record[28]
                subject=record[29]
                deptt=record[30]
                status=record[31]
                id=session.get('employee_id')
                if (id==level1_1) and (L1_1A=='Approved'):
                    temp=[]
                    temp.extend([refno,id1,name1,category1,policy1,subject,deptt])
                    rec.append(temp)
                    sublevel_names=[level1_1,level1_2,level1_3,level1_4,level1_5,level1_6,level1_7]
                    level_names=[level2,level3,level4,level5]
                    sublevels_approval=[L1_1A,L1_2A,L1_3A,L1_4A,L1_5A,L1_6A,L1_7A]
                    levels_approval=[L2_A,L3_A,L4_A,L5_A]
                    currently_with_list.append([])
                    if status=='Approved':
                        currently_with_list[r].append('Approved')
                    elif status=='Declined':
                        currently_with_list[r].append('Declined')
                    else:
                        flag=0
                        for i in range(level_number):
                            if i==0:
                                for j in range(level1_number):
                                    if sublevels_approval[j]==None:
                                #currently_with_number.append(1)
                                        currently_with_list[r].append(get_user_info(sublevel_names[j]))
                                        flag=1
                                    elif sublevels_approval[j]=='Declined':
                                        currently_with_list[r]=[]
                                        currently_with_list[r].append(get_user_info(id1))
                                        flag=1
                                        break
                            else:
                                if flag==1:
                                    currently_with_number.append(1)
                                    break
                                else:
                                    if levels_approval[i-1]==None:
                                        currently_with_number.append(i+1)
                                        currently_with_list[r].append(get_user_info(level_names[j]))
                                        break
                                    elif levels_approval[i-1]=='Declined':
                                        currently_with_number.append(i+1)
                                        currently_with_list[r].append(get_user_info(id1))
                                        break
                    r+=1
                    print(currently_with_list)
                elif (id==level1_2) and (L1_2A=='Approved'):
                    temp=[]
                    temp.extend([refno,id1,name1,category1,policy1,subject,deptt])
                    rec.append(temp)
                    sublevel_names=[level1_1,level1_2,level1_3,level1_4,level1_5,level1_6,level1_7]
                    level_names=[level2,level3,level4,level5]
                    sublevels_approval=[L1_1A,L1_2A,L1_3A,L1_4A,L1_5A,L1_6A,L1_7A]
                    levels_approval=[L2_A,L3_A,L4_A,L5_A]
                    currently_with_list.append([])
                    if status=='Approved':
                        currently_with_list[r].append('Approved')
                    elif status=='Declined':
                        currently_with_list[r].append('Declined')
                    else:
                        flag=0
                        for i in range(level_number):
                            if i==0:
                                for j in range(level1_number):
                                    if sublevels_approval[j]==None:
                                #currently_with_number.append(1)
                                        currently_with_list[r].append(get_user_info(sublevel_names[j]))
                                        flag=1
                                    elif sublevels_approval[j]=='Declined':
                                        currently_with_list[r]=[]
                                        currently_with_list[r].append(get_user_info(id1))
                                        flag=1
                                        break
                            else:
                                if flag==1:
                                    currently_with_number.append(1)
                                    break
                                else:
                                    if levels_approval[i-1]==None:
                                        currently_with_number.append(i+1)
                                        currently_with_list[r].append(get_user_info(level_names[j]))
                                        break
                                    elif levels_approval[i-1]=='Declined':
                                        currently_with_number.append(i+1)
                                        currently_with_list[r].append(get_user_info(id1))
                                        break
                    r+=1
                    print(currently_with_list)
                elif (id==level1_3) and (L1_3A=='Approved'):
                    temp=[]
                    temp.extend([refno,id1,name1,category1,policy1,subject,deptt])
                    rec.append(temp)
                    sublevel_names=[level1_1,level1_2,level1_3,level1_4,level1_5,level1_6,level1_7]
                    level_names=[level2,level3,level4,level5]
                    sublevels_approval=[L1_1A,L1_2A,L1_3A,L1_4A,L1_5A,L1_6A,L1_7A]
                    levels_approval=[L2_A,L3_A,L4_A,L5_A]
                    currently_with_list.append([])
                    if status=='Approved':
                        currently_with_list[r].append('Approved')
                    elif status=='Declined':
                        currently_with_list[r].append('Declined')
                    else:
                        flag=0
                        for i in range(level_number):
                            if i==0:
                                for j in range(level1_number):
                                    if sublevels_approval[j]==None:
                                #currently_with_number.append(1)
                                        currently_with_list[r].append(get_user_info(sublevel_names[j]))
                                        flag=1
                                    elif sublevels_approval[j]=='Declined':
                                        currently_with_list[r]=[]
                                        currently_with_list[r].append(get_user_info(id1))
                                        flag=1
                                        break
                            else:
                                if flag==1:
                                    currently_with_number.append(1)
                                    break
                                else:
                                    if levels_approval[i-1]==None:
                                        currently_with_number.append(i+1)
                                        currently_with_list[r].append(get_user_info(level_names[j]))
                                        break
                                    elif levels_approval[i-1]=='Declined':
                                        currently_with_number.append(i+1)
                                        currently_with_list[r].append(get_user_info(id1))
                                        break
                    r+=1
                    print(currently_with_list)
                elif (id==level1_4) and (L1_4A=='Approved'):
                    temp=[]
                    temp.extend([refno,id1,name1,category1,policy1,subject,deptt])
                    rec.append(temp)
                    sublevel_names=[level1_1,level1_2,level1_3,level1_4,level1_5,level1_6,level1_7]
                    level_names=[level2,level3,level4,level5]
                    sublevels_approval=[L1_1A,L1_2A,L1_3A,L1_4A,L1_5A,L1_6A,L1_7A]
                    levels_approval=[L2_A,L3_A,L4_A,L5_A]
                    currently_with_list.append([])
                    if status=='Approved':
                        currently_with_list[r].append('Approved')
                    elif status=='Declined':
                        currently_with_list[r].append('Declined')
                    else:
                        flag=0
                        for i in range(level_number):
                            if i==0:
                                for j in range(level1_number):
                                    if sublevels_approval[j]==None:
                                #currently_with_number.append(1)
                                        currently_with_list[r].append(get_user_info(sublevel_names[j]))
                                        flag=1
                                    elif sublevels_approval[j]=='Declined':
                                        currently_with_list[r]=[]
                                        currently_with_list[r].append(get_user_info(id1))
                                        flag=1
                                        break
                            else:
                                if flag==1:
                                    currently_with_number.append(1)
                                    break
                                else:
                                    if levels_approval[i-1]==None:
                                        currently_with_number.append(i+1)
                                        currently_with_list[r].append(get_user_info(level_names[j]))
                                        break
                                    elif levels_approval[i-1]=='Declined':
                                        currently_with_number.append(i+1)
                                        currently_with_list[r].append(get_user_info(id1))
                                        break
                    r+=1
                    print(currently_with_list)
                elif (id==level1_5) and (L1_5A=='Approved'):
                    temp=[]
                    temp.extend([refno,id1,name1,category1,policy1,subject,deptt])
                    rec.append(temp)
                    sublevel_names=[level1_1,level1_2,level1_3,level1_4,level1_5,level1_6,level1_7]
                    level_names=[level2,level3,level4,level5]
                    sublevels_approval=[L1_1A,L1_2A,L1_3A,L1_4A,L1_5A,L1_6A,L1_7A]
                    levels_approval=[L2_A,L3_A,L4_A,L5_A]
                    currently_with_list.append([])
                    if status=='Approved':
                        currently_with_list[r].append('Approved')
                    elif status=='Declined':
                        currently_with_list[r].append('Declined')
                    else:
                        flag=0
                        for i in range(level_number):
                            if i==0:
                                for j in range(level1_number):
                                    if sublevels_approval[j]==None:
                                #currently_with_number.append(1)
                                        currently_with_list[r].append(get_user_info(sublevel_names[j]))
                                        flag=1
                                    elif sublevels_approval[j]=='Declined':
                                        currently_with_list[r]=[]
                                        currently_with_list[r].append(get_user_info(id1))
                                        flag=1
                                        break
                            else:
                                if flag==1:
                                    currently_with_number.append(1)
                                    break
                                else:
                                    if levels_approval[i-1]==None:
                                        currently_with_number.append(i+1)
                                        currently_with_list[r].append(get_user_info(level_names[j]))
                                        break
                                    elif levels_approval[i-1]=='Declined':
                                        currently_with_number.append(i+1)
                                        currently_with_list[r].append(get_user_info(id1))
                                        break
                    r+=1
                    print(currently_with_list)
                elif (id==level1_6) and (L1_6A=='Approved'):
                    temp=[]
                    temp.extend([refno,id1,name1,category1,policy1,subject,deptt])
                    rec.append(temp)
                    sublevel_names=[level1_1,level1_2,level1_3,level1_4,level1_5,level1_6,level1_7]
                    level_names=[level2,level3,level4,level5]
                    sublevels_approval=[L1_1A,L1_2A,L1_3A,L1_4A,L1_5A,L1_6A,L1_7A]
                    levels_approval=[L2_A,L3_A,L4_A,L5_A]
                    currently_with_list.append([])
                    if status=='Approved':
                        currently_with_list[r].append('Approved')
                    elif status=='Declined':
                        currently_with_list[r].append('Declined')
                    else:
                        flag=0
                        for i in range(level_number):
                            if i==0:
                                for j in range(level1_number):
                                    if sublevels_approval[j]==None:
                                #currently_with_number.append(1)
                                        currently_with_list[r].append(get_user_info(sublevel_names[j]))
                                        flag=1
                                    elif sublevels_approval[j]=='Declined':
                                        currently_with_list[r]=[]
                                        currently_with_list[r].append(get_user_info(id1))
                                        flag=1
                                        break
                            else:
                                if flag==1:
                                    currently_with_number.append(1)
                                    break
                                else:
                                    if levels_approval[i-1]==None:
                                        currently_with_number.append(i+1)
                                        currently_with_list[r].append(get_user_info(level_names[j]))
                                        break
                                    elif levels_approval[i-1]=='Declined':
                                        currently_with_number.append(i+1)
                                        currently_with_list[r].append(get_user_info(id1))
                                        break
                    r+=1
                    print(currently_with_list)
                elif (id==level1_7) and (L1_7A=='Approved'):
                    temp=[]
                    temp.extend([refno,id1,name1,category1,policy1,subject,deptt])
                    rec.append(temp)
                    sublevel_names=[level1_1,level1_2,level1_3,level1_4,level1_5,level1_6,level1_7]
                    level_names=[level2,level3,level4,level5]
                    sublevels_approval=[L1_1A,L1_2A,L1_3A,L1_4A,L1_5A,L1_6A,L1_7A]
                    levels_approval=[L2_A,L3_A,L4_A,L5_A]
                    currently_with_list.append([])
                    if status=='Approved':
                        currently_with_list[r].append('Approved')
                    elif status=='Declined':
                        currently_with_list[r].append('Declined')
                    else:
                        flag=0
                        for i in range(level_number):
                            if i==0:
                                for j in range(level1_number):
                                    if sublevels_approval[j]==None:
                                #currently_with_number.append(1)
                                        currently_with_list[r].append(get_user_info(sublevel_names[j]))
                                        flag=1
                                    elif sublevels_approval[j]=='Declined':
                                        currently_with_list[r]=[]
                                        currently_with_list[r].append(get_user_info(id1))
                                        flag=1
                                        break
                            else:
                                if flag==1:
                                    currently_with_number.append(1)
                                    break
                                else:
                                    if levels_approval[i-1]==None:
                                        currently_with_number.append(i+1)
                                        currently_with_list[r].append(get_user_info(level_names[j]))
                                        break
                                    elif levels_approval[i-1]=='Declined':
                                        currently_with_number.append(i+1)
                                        currently_with_list[r].append(get_user_info(id1))
                                        break
                    r+=1
                    print(currently_with_list)
                elif (id==level2) and (L2_A=='Approved'):
                    temp=[]
                    temp.extend([refno,id1,name1,category1,policy1,subject,deptt])
                    rec.append(temp)
                    sublevel_names=[level1_1,level1_2,level1_3,level1_4,level1_5,level1_6,level1_7]
                    level_names=[level2,level3,level4,level5]
                    sublevels_approval=[L1_1A,L1_2A,L1_3A,L1_4A,L1_5A,L1_6A,L1_7A]
                    levels_approval=[L2_A,L3_A,L4_A,L5_A]
                    currently_with_list.append([])
                    if status=='Approved':
                        currently_with_list[r].append('Approved')
                    elif status=='Declined':
                        currently_with_list[r].append('Declined')
                    else:
                        flag=0
                        for i in range(level_number):
                            if i==0:
                                for j in range(level1_number):
                                    if sublevels_approval[j]==None:
                                #currently_with_number.append(1)
                                        currently_with_list[r].append(get_user_info(sublevel_names[j]))
                                        flag=1
                                    elif sublevels_approval[j]=='Declined':
                                        currently_with_list[r]=[]
                                        currently_with_list[r].append(get_user_info(id1))
                                        flag=1
                                        break
                            else:
                                if flag==1:
                                    currently_with_number.append(1)
                                    break
                                else:
                                    if levels_approval[i-1]==None:
                                        currently_with_number.append(i+1)
                                        currently_with_list[r].append(get_user_info(level_names[j]))
                                        break
                                    elif levels_approval[i-1]=='Declined':
                                        currently_with_number.append(i+1)
                                        currently_with_list[r].append(get_user_info(id1))
                                        break
                    r+=1
                    print(currently_with_list)
                elif (id==level3) and (L3_A=='Approved'):
                    temp=[]
                    temp.extend([refno,id1,name1,category1,policy1,subject,deptt])
                    rec.append(temp)
                    sublevel_names=[level1_1,level1_2,level1_3,level1_4,level1_5,level1_6,level1_7]
                    level_names=[level2,level3,level4,level5]
                    sublevels_approval=[L1_1A,L1_2A,L1_3A,L1_4A,L1_5A,L1_6A,L1_7A]
                    levels_approval=[L2_A,L3_A,L4_A,L5_A]
                    currently_with_list.append([])
                    if status=='Approved':
                        currently_with_list[r].append('Approved')
                    elif status=='Declined':
                        currently_with_list[r].append('Declined')
                    else:
                        flag=0
                        for i in range(level_number):
                            if i==0:
                                for j in range(level1_number):
                                    if sublevels_approval[j]==None:
                                #currently_with_number.append(1)
                                        currently_with_list[r].append(get_user_info(sublevel_names[j]))
                                        flag=1
                                    elif sublevels_approval[j]=='Declined':
                                        currently_with_list[r]=[]
                                        currently_with_list[r].append(get_user_info(id1))
                                        flag=1
                                        break
                            else:
                                if flag==1:
                                    currently_with_number.append(1)
                                    break
                                else:
                                    if levels_approval[i-1]==None:
                                        currently_with_number.append(i+1)
                                        currently_with_list[r].append(get_user_info(level_names[j]))
                                        break
                                    elif levels_approval[i-1]=='Declined':
                                        currently_with_number.append(i+1)
                                        currently_with_list[r].append(get_user_info(id1))
                                        break
                    r+=1
                    print(currently_with_list)
                elif (id==level4) and (L4_A=='Approved'):
                    temp=[]
                    temp.extend([refno,id1,name1,category1,policy1,subject,deptt])
                    rec.append(temp)
                    sublevel_names=[level1_1,level1_2,level1_3,level1_4,level1_5,level1_6,level1_7]
                    level_names=[level2,level3,level4,level5]
                    sublevels_approval=[L1_1A,L1_2A,L1_3A,L1_4A,L1_5A,L1_6A,L1_7A]
                    levels_approval=[L2_A,L3_A,L4_A,L5_A]
                    currently_with_list.append([])
                    if status=='Approved':
                        currently_with_list[r].append('Approved')
                    elif status=='Declined':
                        currently_with_list[r].append('Declined')
                    else:
                        flag=0
                        for i in range(level_number):
                            if i==0:
                                for j in range(level1_number):
                                    if sublevels_approval[j]==None:
                                #currently_with_number.append(1)
                                        currently_with_list[r].append(get_user_info(sublevel_names[j]))
                                        flag=1
                                    elif sublevels_approval[j]=='Declined':
                                        currently_with_list[r]=[]
                                        currently_with_list[r].append(get_user_info(id1))
                                        flag=1
                                        break
                            else:
                                if flag==1:
                                    currently_with_number.append(1)
                                    break
                                else:
                                    if levels_approval[i-1]==None:
                                        currently_with_number.append(i+1)
                                        currently_with_list[r].append(get_user_info(level_names[j]))
                                        break
                                    elif levels_approval[i-1]=='Declined':
                                        currently_with_number.append(i+1)
                                        currently_with_list[r].append(get_user_info(id1))
                                        break
                    r+=1
                    print(currently_with_list)
                elif (id==level5) and (L5_A=='Approved'):
                    temp=[]
                    temp.extend([refno,id1,name1,category1,policy1,subject,deptt])
                    rec.append(temp)
                    sublevel_names=[level1_1,level1_2,level1_3,level1_4,level1_5,level1_6,level1_7]
                    level_names=[level2,level3,level4,level5]
                    sublevels_approval=[L1_1A,L1_2A,L1_3A,L1_4A,L1_5A,L1_6A,L1_7A]
                    levels_approval=[L2_A,L3_A,L4_A,L5_A]
                    currently_with_list.append([])
                    if status=='Approved':
                        currently_with_list[r].append('Approved')
                    elif status=='Declined':
                        currently_with_list[r].append('Declined')
                    else:
                        flag=0
                        for i in range(level_number):
                            if i==0:
                                for j in range(level1_number):
                                    if sublevels_approval[j]==None:
                                #currently_with_number.append(1)
                                        currently_with_list[r].append(get_user_info(sublevel_names[j]))
                                        flag=1
                                    elif sublevels_approval[j]=='Declined':
                                        currently_with_list[r]=[]
                                        currently_with_list[r].append(get_user_info(id1))
                                        flag=1
                                        break
                            else:
                                if flag==1:
                                    currently_with_number.append(1)
                                    break
                                else:
                                    if levels_approval[i-1]==None:
                                        currently_with_number.append(i+1)
                                        currently_with_list[r].append(get_user_info(level_names[j]))
                                        break
                                    elif levels_approval[i-1]=='Declined':
                                        currently_with_number.append(i+1)
                                        currently_with_list[r].append(get_user_info(id1))
                                        break
                    r+=1
                    print(currently_with_list)
                count+=1
            isexternal='no'
            person=findperson(employee_id)
            admin=findadmin(employee_id) 
            q,p_count=penapp()
            update_count_cm()
            count1=session.get('count1')
            emps=userStat(employee_id)
            combined_data = list(zip(rec, currently_with_list))
            return render_template('view_approved_records.html',combined_data=combined_data,rec=rec,count=len(rec),isexternal=isexternal,person=person,counts=admin,admins=admin,emps=emps,p_count=p_count,q=q,count1=count1)
        else:
            flash('Session expired. Please log in again.', 'error')
            return render_template("login.html", show_expiry=True)


@app.route('/for_pending_requests')
def pending_requests():
    cursor.execute("select level1,level2,level3,level4,level5,L1A, L2A, L3A, L4A, L5A, Remarks from approved_records")
    records=cursor.fetchall()
    print(records)
    employee_id=session.get('employee_id')
    print(employee_id)
    cursor.execute("select name, ishod, isIS from users where employee_id=?",(employee_id,))
    p=cursor.fetchone()
    name=p[0]
    ishod= p[1]
    isIS=p[2]
    session['name']=name
    print(name)
    rec=[]
    count=0
    for record in records:
        level1 = record[0]
        level2 = record[1]
        level3 = record[2]
        level4 = record[3]
        level5 = record[4]
        L1A = record[5]
        L2A = record[6]
        L3A = record[7]
        L4A = record[8]
        L5A = record[9]
        Remarks = record[10]
        print(level2)
        if (name == level1 and Remarks==None) and (L1A==None and L2A==None and L3A==None and L4A==None and L5A==None): 
            cursor.execute("select refno, employee_id, name, category, dept from approved_records where level1=? and L1A IS NULL AND L2A IS NULL AND L3A IS NULL AND L4A IS NULL AND L5A IS NULL and Remarks IS NULL",(name,))
            temp = cursor.fetchone()
            rec.append(temp)
            
        elif (name == level2 and Remarks==None) and (L1A=='Approved' and L2A==None and L3A==None and L4A==None and L5A==None): 
            cursor.execute("select refno, employee_id, name, category, dept from approved_records where level2=? and L1A=? AND L2A IS NULL AND L3A IS NULL AND L4A IS NULL AND L5A IS NULL and Remarks IS NULL",(name,'Approved',))
            temp= cursor.fetchone()
            print('hello')
            print(temp)
            rec.append(temp)
                        
        elif (name == level3 and Remarks==None) and (L1A=='Approved' and L2A=='Approved' and L3A==None and L4A==None and L5A==None): 
            cursor.execute("select refno, employee_id, name, category, dept from approved_records where level3=? and L1A=? AND L2A=? AND L3A IS NULL AND L4A IS NULL AND L5A IS NULL and Remarks IS NULL",(name,'Approved','Approved',))
            temp= cursor.fetchone()
            rec.append(temp)
        elif (name == level4 and Remarks==None) and (L1A=='Approved' and L2A=='Approved' and L3A=='Approved' and L4A==None and L5A==None): 
            cursor.execute("select refno, employee_id, name, category, dept from approved_records where level4=? and L1A=? AND L2A=? AND L3A=? AND L4A IS NULL AND L5A IS NULL and Remarks IS NULL",(name,'Approved','Approved','Approved',))
            temp= cursor.fetchone()
            rec.append(temp)
        elif (name == level5 and Remarks==None) and (L1A=='Approved' and L2A=='Approved' and L3A=='Approved' and L4A=='Approved' and L5A==None):
            cursor.execute("select refno, employee_id, name, category, dept from approved_records where level5=? and L1A=? AND L2A=? AND L3A=? AND L4A=? AND L5A IS NULL and Remarks IS NULL",(name,'Approved','Approved','Approved','Approved',))
            temp= cursor.fetchone()
            rec.append(temp)
        count+=1
    print(rec)
    #if rec is None and ishod=='yes' and isIS=='yes':
    #   return redirect(url_for('hod_login'))
    #elif rec is None and ishod=='no' and isIS=='yes':
    #    return redirect(url_for('is_login'))
    #else:
        #print('hi')
    person=findperson(employee_id)
    return render_template('emp_requests.html', rec=rec,count=len(rec),person=person)
    

@app.route('/modify_rec/<string:category>', methods=['POST'])
def modify_rec(category):
    session['category']=category
                # Handle the "Modify" action
    level_number = int(request.form['levels'])
    level_values = [request.form['level' + str(i + 1)] for i in range(level_number)]
    level_values += [''] * (5 - level_number)
    level_number = level_number

            
            # Update the record in the database
    cursor.execute('UPDATE category_master SET level_number=?, level1=?, level2=?, level3=?, level4=?, level5=? WHERE category=?',
               (level_number, *level_values, category))

    conn.commit()
    flash("Record modified successfully", "success")
    return redirect('/hod_requests')
@app.route('/modify_pol/<string:policy>', methods=['POST'])
def modify_pol(policy):
    session['policy']=policy
    employee_id = session.get('employee_id')
                # Handle the "Modify" action
    level_number = int(request.form['levels'])
    level_values = [request.form['level' + str(i + 1)] for i in range(level_number)]
    level_values += [''] * (5 - level_number)
    level_number = level_number

            
            # Update the record in the database
    cursor.execute('UPDATE policy_master SET level_number=?, level1=?, level2=?, level3=?, level4=?, level5=? WHERE policy=? and employee_id =?',
               (level_number, *level_values, policy,employee_id))

    conn.commit()
    flash("Record modified successfully", "success")
    return redirect('/hod_policy_master')


@app.route('/hod_search_req')   
def hod_search_req():
    dept=session.get('dept')
    cursor.execute("SELECT DISTINCT category FROM category_master WHERE dept = ? and stat=?", (dept,'Approved',))
    categories = [row[0] for row in cursor.fetchall()]
    print(categories)
    return render_template('hod_search_req.html',categories=categories)

@app.route('/hod_search_policy_req')   
def hod_search_policy_req():
    dept=session.get('dept')
    cursor.execute("SELECT DISTINCT policy FROM policy_master WHERE dept = ? and stat=?", (dept,'Approved',))
    policies = [row[0] for row in cursor.fetchall()]
    return render_template('hod_search_policy_req.html',policies=policies)

@app.route('/raise_approval_request')   
def raise_approval_request():
    dept=session.get('dept')
    cursor.execute("SELECT DISTINCT category FROM category_master WHERE dept = ? and stat=?", (dept,'Approved',))
    categories = [row[0] for row in cursor.fetchall()]
    print(categories)
    return render_template('searchref.html',categories=categories)
@app.route('/raise_policy')  
def raise_policy():
    if validate_token(session.get('employee_id'), session.get('token')):
        employee_id=session.get('employee_id')
        admin=findadmin(employee_id)
        person=findperson(employee_id)
        q,p_count=penapp()
        update_count_cm()
        count1=session.get('count1')
        emps=userStat(employee_id)
        cursor.execute("select name,dept,employee_id from users where status='Active'")
        users=[[row[0],row[1],row[2]] for row in cursor.fetchall()]
        cursor.execute("select * from admin where employee_id=?",(employee_id))
        records2=cursor.fetchall()
        records=[]
        cursor.execute("select * from policy_master where employee_id = ?",(employee_id))
        # cursor.execute("select * from policy_master")
        policies = cursor.fetchall()
        print(policies)
        return render_template('raise_policy_approval.html',policies=policies,records=records,records2=records2,users=users,counts=admin,person=person,admins=admin,emps=emps,p_count=p_count,q=q,count1=count1)
    else:
        flash('Session expired. Please log in again.', 'error')
        return render_template('login.html',show_expiry=True)

@app.route('/raise_policy_approval_request')  
def raise_policy_approval_request():
    if validate_token(session.get('employee_id'), session.get('token')):
        dept=session.get('dept')
        employee_id=session['employee_id']
        cursor.execute("SELECT DISTINCT policy FROM policy_master WHERE employee_id=?", (employee_id,))
        policies = [row[0] for row in cursor.fetchall()]
        cursor.execute("select distinct category_name from category where employee_id=?",(employee_id,))
        categories=[row[0] for row in cursor.fetchall()]
        print(categories)
        admin=findadmin(session['employee_id'])
        person=findperson(session['employee_id'])
        q,p_count=penapp()
        update_count_cm()
        count1=session.get('count1')
        emps=userStat(session['employee_id'])
        cursor.execute("select * from admin where employee_id=?",(employee_id))
        records2=cursor.fetchall()
        return render_template('searchpolicy.html',records2=records2,categories=categories,policies=policies,counts=admin,person=person,admins=admin,emps=emps,p_count=p_count,q=q,count1=count1)
    else:
        flash('Session expired. Please log in again.', 'error')
        return render_template('login.html',show_expiry=True)


@app.route('/search_reference', methods=['POST'])
def search_reference():
    refno=request.form['reference_number']
    session['reference_number']=refno
    cursor.execute("select * from category_master where refno=?",(refno,))
    records=cursor.fetchall()
    cursor.execute("select stat,category, dept from category_master where refno=?",(refno,))
    q=cursor.fetchone()
    stat=q[0]
    if stat=="Approved":
        return render_template('raise_approval.html',records=records)
    elif stat=="Declined":
        flash("Your request has been declined")
    elif stat==None:
        flash("Your request is still pending")
    else:    
        flash("Enter correct reference number")
        return render_template('searchref.html')



import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders

def send_email_levels(emails, employee_id, refno, category, level1_1, level1_2, level1_3, level1_4, level1_5, level1_6, level1_7, level2, level3, level4, level5, name, dept, pdf_file_path, output_filename,document_paths):
    SMTP_SERVER = 'appmail.larsentoubro.com'
    SMTP_PORT = 25
    SMTP_USERNAME = 'noreply.das@lntvalves.com'

    subject = f"New Approval pending with Reference Number: {refno}"
    message = (f"Name: {name} with Employee ID: {employee_id} of Department: {dept} "
               f"needs your approval on {category} with Reference Number: {refno}\n\n"
               f"Note: The order of approvals is in the following sequence {level1_1}, "
               f"{level1_2}, {level1_3}, {level1_4}, {level1_5}, {level1_6}, "
               f"{level1_7}, {level2}, {level3}, {level4}, {level5}.")
    server = None
    try:
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        

        # If no authentication is needed, skip the login step
        # server.login(SMTP_USERNAME, SMTP_PASSWORD)  # Removed login line

        # Enable TLS if supported by the server (optional, based on server support)
        # server.starttls()  # Uncomment if server supports STARTTLS

        for email in emails:
            msg = MIMEMultipart()
            msg['From'] = SMTP_USERNAME
            msg['To'] = email
            msg['Subject'] = subject
            msg.attach(MIMEText(message, 'plain'))

            with open(pdf_file_path, 'rb') as attachment:
                part = MIMEBase('application', 'octet-stream')
                part.set_payload(attachment.read())
                encoders.encode_base64(part)
                part.add_header('Content-Disposition', f'attachment; filename="{output_filename}"')
                msg.attach(part)
            if document_paths:
                for path in document_paths.split(';'):
                    path = path.strip()  # Remove any leading/trailing whitespace
                    if path:
                        file_name = os.path.basename(path)
                        try:
                            with open(path, 'rb') as attachment:
                                part = MIMEBase('application', 'octet-stream')
                                part.set_payload(attachment.read())
                                encoders.encode_base64(part)
                                part.add_header('Content-Disposition', f'attachment; filename="{file_name}"')
                                msg.attach(part)
                        except Exception as e:
                            print(f"Error attaching file {file_name}: {e}")

            text = msg.as_string()
            server.sendmail(SMTP_USERNAME, email, text)

    except Exception as e:
        print(f"Error sending email: {e}")
    finally:
        if server is not None:
            server.quit()
def send_status_mail_to_previous_approvers(reference_number, category, status, emails, name, level_number,pdf_file_path, output_filename,document_paths):
    SMTP_SERVER = 'appmail.larsentoubro.com'
    SMTP_PORT = 25
    SMTP_USERNAME = 'noreply.das@lntvalves.com'

    subject = f"Status of {category}"
    message = f"{category} with reference_number: ({reference_number}) has been status: {status} by {name} (Level {level_number})"
    
    # Create the message container
    msg = MIMEMultipart()
    msg['From'] = SMTP_USERNAME
    msg['Subject'] = subject
    msg.attach(MIMEText(message, 'plain'))

    # Set up the SMTP server
    server = None
    try:
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
   

    # Send the email to each recipient
        for email in emails:
            msg['To'] = email
            with open(pdf_file_path, 'rb') as attachment:
                part = MIMEBase('application', 'octet-stream')
                part.set_payload(attachment.read())
                encoders.encode_base64(part)
                part.add_header('Content-Disposition', f'attachment; filename="{output_filename}"')
                msg.attach(part)
            if document_paths:
                for path in document_paths.split(';'):
                    path = path.strip()  # Remove any leading/trailing whitespace
                    if path:
                        file_name = os.path.basename(path)
                        try:
                            with open(path, 'rb') as attachment:
                                part = MIMEBase('application', 'octet-stream')
                                part.set_payload(attachment.read())
                                encoders.encode_base64(part)
                                part.add_header('Content-Disposition', f'attachment; filename="{file_name}"')
                                msg.attach(part)
                        except Exception as e:
                            print(f"Error attaching file {file_name}: {e}")
            server.sendmail(SMTP_USERNAME, email, msg.as_string())

    # Close the server connection
    except Exception as e:
        print(f"Error sending email: {e}")
    finally:
        if server is not None:
            server.quit()

def send_email_to_initiator(emails, employee_id, refno, category, level1_1, level1_2, level1_3, level1_4, level1_5, level1_6, level1_7, level2, level3, level4, level5, name, dept, pdf_file_path,output_filename,document_paths):
    SMTP_SERVER = 'appmail.larsentoubro.com'
    SMTP_PORT = 25
    SMTP_USERNAME = 'noreply.das@lntvalves.com'
 
    subject = f"New Approval request with Reference Number: {refno}"
    message = (f"Dear {name}, \n {employee_id} \n"
               f"Your approval request on {category} is submitted successfully and your Reference Number is {refno}\n\n"
               f"Note: The order of approvals is in the following sequence {level1_1}, "
               f"{level1_2}, {level1_3}, {level1_4}, {level1_5}, {level1_6}, "
               f"{level1_7}, {level2}, {level3}, {level4}, {level5}.")
    server = None
    try:
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
 
        # If no authentication is needed, skip the login step
        # server.login(SMTP_USERNAME, SMTP_PASSWORD)  # Removed login line
 
        # Enable TLS if supported by the server (optional, based on server support)
        # server.starttls()  # Uncomment if server supports STARTTLS
 
        for email in emails:
            msg = MIMEMultipart()
            msg['From'] = SMTP_USERNAME
            msg['To'] = email
            msg['Subject'] = subject
            msg.attach(MIMEText(message, 'plain'))
 
            with open(pdf_file_path, 'rb') as attachment:
                part = MIMEBase('application', 'octet-stream')
                part.set_payload(attachment.read())
                encoders.encode_base64(part)
                part.add_header('Content-Disposition', f'attachment; filename="{output_filename}"')
                msg.attach(part)
            if document_paths:
                for path in document_paths.split(';'):
                    path = path.strip()  # Remove any leading/trailing whitespace
                    if path:
                        file_name = os.path.basename(path)
                        try:
                            with open(path, 'rb') as attachment:
                                part = MIMEBase('application', 'octet-stream')
                                part.set_payload(attachment.read())
                                encoders.encode_base64(part)
                                part.add_header('Content-Disposition', f'attachment; filename="{file_name}"')
                                msg.attach(part)
                        except Exception as e:
                            print(f"Error attaching file {file_name}: {e}")
            text = msg.as_string()
            server.sendmail(SMTP_USERNAME, email, text)
 
    except Exception as e:
        print(f"Error sending email: {e}")
    finally:
        if server is not None:
            server.quit()

import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

def send_info_mail(emails, employee_id, refno, category, name, dept, level1_1, level1_2, level1_3, level1_4, level1_5, level1_6, level1_7, level2, level3, level4, level5,pdf_file_path,output_filename,document_paths):
    # SMTP server configuration
    SMTP_SERVER = 'appmail.larsentoubro.com'
    SMTP_PORT = 25
    SMTP_USERNAME = 'noreply.das@lntvalves.com'

    # Email subject and message
    subject = f"Information regarding New Approval request with Reference Number: {refno}"
    message = (
        f"Name: {name} with Employee ID: {employee_id} of Department: {dept} raised an approval request "
        f"on {category} with Reference Number: {refno}\n\n"
    )

    # Initialize SMTP server
    try:
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)

        # Enable STARTTLS if supported
        

        # Since the account does not have a password, remove the login step

        # Send emails
        for i in range(len(emails)):
            # You might want to connect to the database only once before this loop if needed
            cursor.execute('SELECT email FROM users WHERE name=?', (emails[i],))
            email = cursor.fetchone()
            if email:  # Proceed only if a valid email address is found
                # Create MIME email message
                msg = MIMEMultipart()
                msg['From'] = SMTP_USERNAME
                msg['To'] = email[0]
                msg['Subject'] = subject
                msg.attach(MIMEText(message, 'plain'))
                with open(pdf_file_path, 'rb') as attachment:
                    part = MIMEBase('application', 'octet-stream')
                    part.set_payload(attachment.read())
                    encoders.encode_base64(part)
                    part.add_header('Content-Disposition', f'attachment; filename="{output_filename}"')
                    msg.attach(part)
                if document_paths:
                    for path in document_paths.split(';'):
                        path = path.strip()  # Remove any leading/trailing whitespace
                        if path:
                            file_name = os.path.basename(path)
                            try:
                                with open(path, 'rb') as attachment:
                                    part = MIMEBase('application', 'octet-stream')
                                    part.set_payload(attachment.read())
                                    encoders.encode_base64(part)
                                    part.add_header('Content-Disposition', f'attachment; filename="{file_name}"')
                                    msg.attach(part)
                            except Exception as e:
                                print(f"Error attaching file {file_name}: {e}")
                # Convert message to a string and send
                text = msg.as_string()
                server.sendmail(SMTP_USERNAME, email[0], text)

    except Exception as e:
        print(f"Error sending email: {e}")

    finally:
        # Quit the server
        server.quit()


import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

def send_email_levels1(emails, employee_id, refno, category, level1, level2, level3, level4, level5, name, dept):
    SMTP_SERVER = 'appmail.larsentoubro.com'
    SMTP_PORT = 25
    SMTP_USERNAME = 'noreply.das@lntvalves.com'
    
    subject = f"New Approval pending with Reference Number: {refno}"
    message = (f"Name: {name} with Employee ID: {employee_id} of Department: {dept} "
               f"needs your approval on {category} with Reference Number: {refno}\n\n"
               f"Note: The order of approvals is in the following sequence {level1}, "
               f"{level2}, {level3}, {level4}, {level5}.")
    
    server = None
    try:
        # Connect to the SMTP server
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)

        # Check if STARTTLS is supported and enable it
        #server.starttls() # Uncomment if STARTTLS is supported by the server

        # No authentication required, so skipping server.login()

        for email in emails:
            msg = MIMEMultipart()
            msg['From'] = SMTP_USERNAME
            msg['To'] = email
            msg['Subject'] = subject
            msg.attach(MIMEText(message, 'plain'))

            # Send the email
            server.sendmail(SMTP_USERNAME, email, msg.as_string())

    except Exception as e:
        print(f"Error sending email: {e}")

    finally:
        if server is not None:
            # Always close the server connection properly
            server.quit()

@app.route('/view_approved_policy_record/<string:reference_number>/<int:path_count>/<int:levelnum>',methods=['POST'])
def view_approved_policy_records(reference_number,path_count,levelnum):
    name=session.get('name')
    cursor.execute("select name from users_external where status='Active'")
    data=[row[0] for row in cursor.fetchall()]
    print(data)
    if name in data:
        
        session['reference_number']=reference_number
        cursor.execute("select * from approved_policy_records where refno=?",(reference_number,))
        record=cursor.fetchone()
        person=[]
        admin=[]
        
        q,p_count=penapp()
        update_count_cm()
        count1=session.get('count1')
        emps=[]
        
        records2=[]
        if validate_token1(session.get('email'), session.get('token1')):
            name=session.get('name')
            print(reference_number)
            external_id=session.get('external_id')
            print(name)
            isexternal='yes'
            levelno=0
            #reference_number=session.get('reference_number')
            session['reference_number']=reference_number
            cursor.execute("select level1_1,level1_2,level1_3,level1_4,level1_5,level1_6,level1_7,level2,level3,level4,level5,L1_1A,L1_2A,L1_3A,L1_4A,L1_5A,L1_6A,L1_7A,employee_id,policy,category,level_number,level1_number from approved_policy_records where refno = ? ",(reference_number,))
            q=cursor.fetchone()
            created_by=get_user_info(q[18])
            levels=[]
            levels.append(get_user_info(q[0]))
            levels.append(get_user_info(q[1]))
            levels.append(get_user_info(q[2]))
            levels.append(get_user_info(q[3]))
            levels.append(get_user_info(q[4]))
            levels.append(get_user_info(q[5]))
            levels.append(get_user_info(q[6]))
            levels.append(get_user_info(q[7]))
            levels.append(get_user_info(q[8]))
            levels.append(get_user_info(q[9]))
            levels.append(get_user_info(q[10]))
            level1_1=q[0]
            level1_2=q[1]
            level1_3=q[2]
            level1_4=q[3]
            level1_5=q[4]
            level1_6=q[5]
            level1_7=q[6]
            level2=q[7]
            level3=q[8]
            level4=q[9]
            level5=q[10]
            L1_1A=q[11]
            L1_2A=q[12]
            L1_3A=q[13]
            L1_4A=q[14]
            L1_5A=q[15]
            L1_6A=q[16]
            L1_7A=q[17]
            employee_id=q[18]
            policy=q[19]
            category=q[20]
            level_number=q[21]
            level1_number=q[22]
            l=[L1_1A,L1_2A,L1_3A,L1_4A,L1_5A,L1_6A,L1_7A]
            cursor.execute('select email from users where employee_id=?',(employee_id))
            r=cursor.fetchone()
            email=r[0]
            status='Approved'
            
            cursor.execute("select supporting_doc_path from approved_policy_records where refno=?",(reference_number))
            ps=cursor.fetchone()
            path_string=ps[0]
            if path_string:
                path_list=path_string.split(';')
                path_count=len(path_list)
            else:
                path_list=None
                path_count=0
            if request.method == 'POST':
                comments = request.form.get('comments')
                print(comments)
                remarks_docs=[]
                for ind in range(path_count):
                    temp=request.form.get('remarksdoc2'+str(ind+1))
                    if temp:
                        remarks_docs.append(temp)
                    else:
                        remarks_docs.append('')
            
                if remarks_docs:
                    doc_remarks='^'.join(remarks_docs)
                else:
                    doc_remarks=None
                print("remarks remarks")
                print(doc_remarks)
                cursor.execute("select doc_remarks,timestamp,level_name from history where refno=?",(reference_number))
                remarks=cursor.fetchall()
                result=[[] for i in range(path_count)]
                if remarks is not None:
                    for i in range(len(remarks)):
                        temp=remarks[i]
                        if temp[0]:
                            s=temp[0].split('^')
                            for j in range(len(s)):
                                t=[]
                                t.append(s[j])
                                t.append(temp[1])
                                t.append(temp[2])
                                result[j].append(t)
                else:
                    result=None
                now = datetime.now()
                dt_string = now.strftime("%d/%m/%Y %H:%M:%S")
                if levelnum==1:
                    cursor.execute("select supporting_doc_path from approved_policy_records where refno=?",reference_number)
                    temp=cursor.fetchone()
                    original_path_string=temp[0]
                    if original_path_string:
                        original_path_list=original_path_string.split(';')
                        path_count=len(original_path_list)
                        print(path_count)
                        for i in range(path_count):
                            supporting_doc = request.files['supportingDoc'+str(i+1)]
                            if supporting_doc:
                                filename = secure_filename(supporting_doc.filename)
                                supporting_doc_path = os.path.join(app.config['UPLOAD_FOLDER'], filename).replace('\\','/')
                                supporting_doc.save(supporting_doc_path)
                                temporary_list=[]
                                temporary_list.append(supporting_doc_path)
                                resultant_path_list= original_path_list[:i]+temporary_list+original_path_list[i+1:]
                                print(resultant_path_list)
                                resultant_string=';'.join(resultant_path_list)
                                original_path_list=resultant_path_list
                        original_path_string=';'.join(original_path_list)
                        print(original_path_string)
                        cursor.execute('update approved_policy_records set supporting_doc_path=? where refno=?',(original_path_string,reference_number))
                        conn.commit()
                    supporting_docs = request.files.getlist('supportingDocs1')
        
    # Check if any files were uploaded
                    if supporting_docs:
                        uploaded_files=[]
                        for file in supporting_docs:
                            if file:
                                filename = secure_filename(file.filename)
                                supporting_doc_path = os.path.join(app.config['UPLOAD_FOLDER'], filename).replace('\\','/')
                                file.save(supporting_doc_path)
                                print(supporting_doc_path)
                                uploaded_files.append(supporting_doc_path)
                                flash(f"Supporting document {filename} uploaded successfully", "success")
                    else:
                        supporting_doc_path = None
                    if uploaded_files:
                        paths_string = ';'.join(uploaded_files)
                        if original_path_string:
                            overall_string=original_path_string+';'+paths_string
                        else:
                            overall_string=paths_string
                        cursor.execute("update approved_policy_records set supporting_doc_path=? where refno=?",(overall_string,reference_number))
                        conn.commit()
                    else:
                        paths_string = None
                if (external_id==level1_1):
                    cursor.execute("update approved_policy_records set L1_1A='Approved', Remarks=null,L1_1timestamp=? where refno=?",(dt_string,reference_number,))
                    conn.commit()
                    levelno=1
                    cursor.execute("insert into history (refno,policy,category,level_number,level_name,status,comments,timestamp,employee_id,doc_remarks)values(?,?,?,?,?,?,?,?,?,?)",(reference_number,policy,category,levelno,name,status,comments,dt_string,employee_id,doc_remarks))
                    conn.commit()
                    if level_number=='1':
                        flag=1
                        for i in range(int(level1_number)):
                            if l[i]!='Approved':
                                flag=0
                        if flag==1:
                            cursor.execute("update approved_policy_records set status=? where refno=?",('Approved',reference_number))
                            conn.commit()
                        cursor.execute("select * from approved_policy_records where refno=?",(reference_number,))
                        r=cursor.fetchall()

                        html_content = render_template('download_policy1.html', created_by=created_by,levels=levels,records=r)
                        pdfkit.from_string(html_content, 'test.pdf', configuration=config)
                        add_footer('test.pdf', 'final_policy_with_footer.pdf')
                        output_filename = f"{reference_number}.pdf"
                        pdf_file_path = 'final_policy_with_footer.pdf'
                        cursor.execute('select supporting_doc_path from approved_policy_records where refno=?',(reference_number,) )
                        doc_paths=cursor.fetchone()[0]
                        send_status_mail(reference_number,policy,status,email,name,level_number,pdf_file_path,output_filename,doc_paths)
                            
                elif (external_id==level1_2):
                    cursor.execute("update approved_policy_records set L1_2A='Approved', Remarks=null,L1_2timestamp=? where refno=?",(dt_string,reference_number,))
                    conn.commit()
                    levelno=1
                    cursor.execute("insert into history (refno,policy,category,level_number,level_name,status,comments,timestamp,employee_id,doc_remarks)values(?,?,?,?,?,?,?,?,?,?)",(reference_number,policy,category,levelno,name,status,comments,dt_string,employee_id,doc_remarks))
                    conn.commit()
                    if level_number=='1':
                        flag=1
                        for i in range(int(level1_number)):
                            if l[i]!='Approved':
                                flag=0
                        if flag==1:
                            cursor.execute("update approved_policy_records set status=? where refno=?",('Approved',reference_number))
                            conn.commit()
                        cursor.execute("select * from approved_policy_records where refno=?",(reference_number,))
                        r=cursor.fetchall()
                        html_content = render_template('download_policy1.html',levels=levels,created_by=created_by, records=r)
                        pdfkit.from_string(html_content, 'test.pdf', configuration=config)
                        add_footer('test.pdf', 'final_policy_with_footer.pdf')
                        output_filename = f"{reference_number}.pdf"
                        pdf_file_path = 'final_policy_with_footer.pdf'
                        cursor.execute('select supporting_doc_path from approved_policy_records where refno=?',(reference_number,) )
                        doc_paths=cursor.fetchone()[0]
                        send_status_mail(reference_number,policy,status,email,name,level_number,pdf_file_path,output_filename,doc_paths)
                elif (external_id==level1_3):
                    cursor.execute("update approved_policy_records set L1_3A='Approved', Remarks=null,L1_3timestamp=? where refno=?",(dt_string,reference_number,))
                    conn.commit()
                    levelno=1
                    cursor.execute("insert into history (refno,policy,category,level_number,level_name,status,comments,timestamp,employee_id,doc_remarks)values(?,?,?,?,?,?,?,?,?,?)",(reference_number,policy,category,levelno,name,status,comments,dt_string,employee_id,doc_remarks))
                    conn.commit()
                    if level_number=='1':
                        flag=1
                        for i in range(int(level1_number)):
                            if l[i]!='Approved':
                                flag=0
                        if flag==1:
                            cursor.execute("update approved_policy_records set status=? where refno=?",('Approved',reference_number))
                            conn.commit()
                        cursor.execute("select * from approved_policy_records where refno=?",(reference_number,))
                        r=cursor.fetchall()
                        html_content = render_template('download_policy1.html',levels=levels,created_by=created_by, records=r)
                        pdfkit.from_string(html_content, 'test.pdf', configuration=config)
                        add_footer('test.pdf', 'final_policy_with_footer.pdf')
                        output_filename = f"{reference_number}.pdf"
                        pdf_file_path = 'final_policy_with_footer.pdf'
                        cursor.execute('select supporting_doc_path from approved_policy_records where refno=?',(reference_number,) )
                        doc_paths=cursor.fetchone()[0]
                        send_status_mail(reference_number,policy,status,email,name,level_number,pdf_file_path,output_filename,doc_paths) 
                elif (external_id==level1_4):
                    cursor.execute("update approved_policy_records set L1_4A='Approved', Remarks=null,L1_4timestamp=? where refno=?",(dt_string,reference_number,))
                    conn.commit()
                    levelno=1
                    cursor.execute("insert into history (refno,policy,category,level_number,level_name,status,comments,timestamp,employee_id,doc_remarks)values(?,?,?,?,?,?,?,?,?,?)",(reference_number,policy,category,levelno,name,status,comments,dt_string,employee_id,doc_remarks))
                    conn.commit()
                    if level_number=='1':
                        flag=1
                        for i in range(int(level1_number)):
                            if l[i]!='Approved':
                                flag=0
                        if flag==1:
                            cursor.execute("update approved_policy_records set status=? where refno=?",('Approved',reference_number))
                            conn.commit()
                        cursor.execute("select * from approved_policy_records where refno=?",(reference_number,))
                        r=cursor.fetchall()
                        html_content = render_template('download_policy1.html',levels=levels,created_by=created_by, records=r)
                        pdfkit.from_string(html_content, 'test.pdf', configuration=config)
                        add_footer('test.pdf', 'final_policy_with_footer.pdf')
                        output_filename = f"{reference_number}.pdf"
                        pdf_file_path = 'final_policy_with_footer.pdf'
                        cursor.execute('select supporting_doc_path from approved_policy_records where refno=?',(reference_number,) )
                        doc_paths=cursor.fetchone()[0]
                        send_status_mail(reference_number,policy,status,email,name,level_number,pdf_file_path,output_filename,doc_paths) 
                elif (external_id==level1_5):
                    cursor.execute("update approved_policy_records set L1_5A='Approved', Remarks=null,L1_5timestamp=? where refno=?",(dt_string,reference_number,))
                    conn.commit()
                    levelno=1
                    cursor.execute("insert into history (refno,policy,category,level_number,level_name,status,comments,timestamp,employee_id,doc_remarks)values(?,?,?,?,?,?,?,?,?,?)",(reference_number,policy,category,levelno,name,status,comments,dt_string,employee_id,doc_remarks))
                    conn.commit()
                    if level_number=='1':
                        flag=1
                        for i in range(int(level1_number)):
                            if l[i]!='Approved':
                                flag=0
                        if flag==1:
                            cursor.execute("update approved_policy_records set status=? where refno=?",('Approved',reference_number))
                            conn.commit()
                        cursor.execute("select * from approved_policy_records where refno=?",(reference_number,))
                        r=cursor.fetchall()
                        html_content = render_template('download_policy1.html',levels=levels,created_by=created_by, records=r)
                        pdfkit.from_string(html_content, 'test.pdf', configuration=config)
                        add_footer('test.pdf', 'final_policy_with_footer.pdf')
                        output_filename = f"{reference_number}.pdf"
                        pdf_file_path = 'final_policy_with_footer.pdf'
                        cursor.execute('select supporting_doc_path from approved_policy_records where refno=?',(reference_number,) )
                        doc_paths=cursor.fetchone()[0]
                        send_status_mail(reference_number,policy,status,email,name,level_number,pdf_file_path,output_filename,doc_paths)
                elif (external_id==level1_6):
                    cursor.execute("update approved_policy_records set L1_6A='Approved', Remarks=null,L1_6timestamp=? where refno=?",(dt_string,reference_number,))
                    conn.commit()
                    levelno=1
                    cursor.execute("insert into history (refno,policy,category,level_number,level_name,status,comments,timestamp,employee_id,doc_remarks)values(?,?,?,?,?,?,?,?,?,?)",(reference_number,policy,category,levelno,name,status,comments,dt_string,employee_id,doc_remarks))
                    conn.commit()
                    if level_number=='1':
                        flag=1
                        for i in range(int(level1_number)):
                            if l[i]!='Approved':
                                flag=0
                        if flag==1:
                            cursor.execute("update approved_policy_records set status=? where refno=?",('Approved',reference_number))
                            conn.commit()
                        cursor.execute("select * from approved_policy_records where refno=?",(reference_number,))
                        r=cursor.fetchall()
                        html_content = render_template('download_policy1.html',levels=levels,created_by=created_by, records=r)
                        pdfkit.from_string(html_content, 'test.pdf', configuration=config)
                        add_footer('test.pdf', 'final_policy_with_footer.pdf')
                        output_filename = f"{reference_number}.pdf"
                        pdf_file_path = 'final_policy_with_footer.pdf'
                        cursor.execute('select supporting_doc_path from approved_policy_records where refno=?',(reference_number,) )
                        doc_paths=cursor.fetchone()[0]
                        send_status_mail(reference_number,policy,status,email,name,level_number,pdf_file_path,output_filename,doc_paths)
                elif (external_id==level1_7):
                    cursor.execute("update approved_policy_records set L1_7A='Approved', Remarks=null,L1_7timestamp=? where refno=?",(dt_string,reference_number,))
                    conn.commit()
                    levelno=1
                    cursor.execute("insert into history (refno,policy,category,level_number,level_name,status,comments,timestamp,employee_id,doc_remarks)values(?,?,?,?,?,?,?,?,?,?)",(reference_number,policy,category,levelno,name,status,comments,dt_string,employee_id,doc_remarks))
                    conn.commit()
                    if level_number=='1':
                        flag=1
                        for i in range(int(level1_number)):
                            if l[i]!='Approved':
                                flag=0
                        if flag==1:
                            cursor.execute("update approved_policy_records set status=? where refno=?",('Approved',reference_number))
                            conn.commit()
                        cursor.execute("select * from approved_policy_records where refno=?",(reference_number,))
                        r=cursor.fetchall()
                        html_content = render_template('download_policy1.html', levels=levels,created_by=created_by,records=r)
                        pdfkit.from_string(html_content, 'test.pdf', configuration=config)
                        add_footer('test.pdf', 'final_policy_with_footer.pdf')
                        output_filename = f"{reference_number}.pdf"
                        pdf_file_path = 'final_policy_with_footer.pdf'
                        cursor.execute('select supporting_doc_path from approved_policy_records where refno=?',(reference_number,) )
                        doc_paths=cursor.fetchone()[0]
                        send_status_mail(reference_number,policy,status,email,name,level_number,pdf_file_path,output_filename,doc_paths) 
                elif(external_id==level2):
                    levelno=2
                    cursor.execute("update approved_policy_records set L2A='Approved', Remarks=null,L2timestamp=? where refno=?",(dt_string,reference_number,))
                    conn.commit()
                    cursor.execute("insert into history (refno,policy,category,level_number,level_name,status,comments,timestamp,employee_id,doc_remarks)values(?,?,?,?,?,?,?,?,?,?)",(reference_number,policy,category,levelno,name,status,comments,dt_string,employee_id,doc_remarks))
                    conn.commit()
                    if level_number=='2':
                        cursor.execute("update approved_policy_records set status=? where refno=?",('Approved',reference_number))
                        conn.commit()
                        cursor.execute("select * from approved_policy_records where refno=?",(reference_number,))
                        r=cursor.fetchall()
                        html_content = render_template('download_policy1.html',levels=levels,created_by=created_by, records=r)
                        pdfkit.from_string(html_content, 'test.pdf', configuration=config)
                        add_footer('test.pdf', 'final_policy_with_footer.pdf')
                        output_filename = f"{reference_number}.pdf"
                        pdf_file_path = 'final_policy_with_footer.pdf'
                        cursor.execute('select supporting_doc_path from approved_policy_records where refno=?',(reference_number,) )
                        doc_paths=cursor.fetchone()[0]
                        send_status_mail(reference_number,policy,status,email,name,level_number,pdf_file_path,output_filename,doc_paths) 
                elif(external_id==level3):
                    levelno=3
                    cursor.execute("update approved_policy_records set L3A='Approved', Remarks=null,L3timestamp=? where refno=?",(dt_string,reference_number,))
                    conn.commit()
                    cursor.execute("insert into history (refno,policy,category,level_number,level_name,status,comments,timestamp,employee_id,doc_remarks)values(?,?,?,?,?,?,?,?,?,?)",(reference_number,policy,category,levelno,name,status,comments,dt_string,employee_id,doc_remarks))
                    conn.commit()
                    if level_number=='3':
                        cursor.execute("update approved_policy_records set status=? where refno=?",('Approved',reference_number))
                        conn.commit()
                        cursor.execute("select * from approved_policy_records where refno=?",(reference_number,))
                        r=cursor.fetchall()
                        html_content = render_template('download_policy1.html',levels=levels,created_by=created_by, records=r)
                        pdfkit.from_string(html_content, 'test.pdf', configuration=config)
                        add_footer('test.pdf', 'final_policy_with_footer.pdf')
                        output_filename = f"{reference_number}.pdf"
                        pdf_file_path = 'final_policy_with_footer.pdf'
                        cursor.execute('select supporting_doc_path from approved_policy_records where refno=?',(reference_number,) )
                        doc_paths=cursor.fetchone()[0]
                        send_status_mail(reference_number,policy,status,email,name,level_number,pdf_file_path,output_filename,doc_paths) 
                elif(external_id==level4):
                    levelno=4
                    cursor.execute("update approved_policy_records set L4A='Approved', Remarks=null,L4timestamp=? where refno=?",(dt_string,reference_number,))
                    conn.commit()
                    cursor.execute("insert into history (refno,policy,category,level_number,level_name,status,comments,timestamp,employee_id,doc_remarks)values(?,?,?,?,?,?,?,?,?,?)",(reference_number,policy,category,levelno,name,status,comments,dt_string,employee_id,doc_remarks))
                    conn.commit()
                    if level_number=='4':
                        cursor.execute("update approved_policy_records set status=? where refno=?",('Approved',reference_number))
                        conn.commit()
                        cursor.execute("select * from approved_policy_records where refno=?",(reference_number,))
                        r=cursor.fetchall()
                        html_content = render_template('download_policy1.html',levels=levels,created_by=created_by, records=r)
                        pdfkit.from_string(html_content, 'test.pdf', configuration=config)
                        add_footer('test.pdf', 'final_policy_with_footer.pdf')
                        output_filename = f"{reference_number}.pdf"
                        pdf_file_path = 'final_policy_with_footer.pdf'
                        cursor.execute('select supporting_doc_path from approved_policy_records where refno=?',(reference_number,) )
                        doc_paths=cursor.fetchone()[0]
                        send_status_mail(reference_number,policy,status,email,name,level_number,pdf_file_path,output_filename,doc_paths) 
                else:
                    levelno=5
                    cursor.execute("update approved_policy_records set L5A='Approved', Remarks=null,L5timestamp=? where refno=?",(dt_string,reference_number,))
                    conn.commit()
                    cursor.execute("insert into history (refno,policy,category,level_number,level_name,status,comments,timestamp,employee_id,doc_remarks)values(?,?,?,?,?,?,?,?,?,?)",(reference_number,policy,category,levelno,name,status,comments,dt_string,employee_id,doc_remarks))
                    conn.commit()
                    if level_number=='5':
                        cursor.execute("update approved_policy_records set status=? where refno=?",('Approved',reference_number))
                        conn.commit()
                        cursor.execute("select * from approved_policy_records where refno=?",(reference_number,))
                        r=cursor.fetchall()
                        html_content = render_template('download_policy1.html',levels=levels,created_by=created_by, records=r)
                        pdfkit.from_string(html_content, 'test.pdf', configuration=config)
                        add_footer('test.pdf', 'final_policy_with_footer.pdf')
                        output_filename = f"{reference_number}.pdf"
                        pdf_file_path = 'final_policy_with_footer.pdf'
                        cursor.execute('select supporting_doc_path from approved_policy_records where refno=?',(reference_number,) )
                        doc_paths=cursor.fetchone()[0]
                        send_status_mail(reference_number,policy,status,email,name,level_number,pdf_file_path,output_filename,doc_paths)
                query = """
    SELECT 
        CASE WHEN L1_1A in ('Approved','Declined') THEN level1_1 ELSE NULL END,
        CASE WHEN L1_2A in ('Approved','Declined') THEN level1_2 ELSE NULL END,
        CASE WHEN L1_3A in ('Approved','Declined') THEN level1_3 ELSE NULL END,
        CASE WHEN L1_4A in ('Approved','Declined') THEN level1_4 ELSE NULL END,
        CASE WHEN L1_5A in ('Approved','Declined') THEN level1_5 ELSE NULL END,
        CASE WHEN L1_6A in ('Approved','Declined') THEN level1_6 ELSE NULL END,
        CASE WHEN L1_7A in ('Approved','Declined') THEN level1_7 ELSE NULL END,
        CASE WHEN L2A in ('Approved','Declined') THEN level2 ELSE NULL END,
        CASE WHEN L3A in ('Approved','Declined') THEN level3 ELSE NULL END,
        CASE WHEN L4A in ('Approved','Declined') THEN level4 ELSE NULL END,
        CASE WHEN L5A in ('Approved','Declined') THEN level5 ELSE NULL END
    FROM approved_policy_records where refno=?
    """

                cursor.execute(query, (reference_number,))
                result = cursor.fetchall()
                approved_members = [member for row in result for member in row if member is not None]
                placeholders = ', '.join('?' for _ in approved_members)
                query = f"SELECT email FROM users WHERE name IN ({placeholders})"
                cursor.execute(query, approved_members)
                previous_approvers_mails=[get_user_info(row[0]) for row in cursor.fetchall()]  
                cursor.execute("select * from approved_policy_records where refno=?",(reference_number,))
                r=cursor.fetchall()
                html_content = render_template('download_policy1.html',levels=levels,created_by=created_by, records=r)
                pdfkit.from_string(html_content, 'test.pdf', configuration=config)
                add_footer('test.pdf', 'final_policy_with_footer.pdf')
                output_filename = f"{reference_number}.pdf"
                pdf_file_path = 'final_policy_with_footer.pdf'
                cursor.execute('select supporting_doc_path from approved_policy_records where refno=?',(reference_number,) )
                doc_paths=cursor.fetchone()[0]  
                send_status_mail_to_previous_approvers(reference_number,policy,status,previous_approvers_mails,name,levelno,pdf_file_path,output_filename,doc_paths)
                return render_template('view_pending_policy_requests.html',levels=levels,isexternal=isexternal,result=result,path_count=path_count,path_list=path_list,show_popup=True,records2=records2,record=record,person=person,category=category,counts=admin,admins=admin,emps=emps,p_count=p_count,q=q,count1=count1)
        else:
            flash('Session expired. Please log in again.', 'error')
            cursor.execute("SELECT category FROM category_external")
            categories=[row[0] for row in cursor.fetchall()]
            return render_template("Others.html", show_expiry=True,active_form='login',categories=categories)
    else:
        session['reference_number']=reference_number
        cursor.execute("select * from approved_policy_records where refno=?",(reference_number,))
        record=cursor.fetchone()
        person=findperson(session['employee_id'])
        admin=findadmin(session['employee_id'])
        employee_id=session.get('employee_id')
        q,p_count=penapp()
        update_count_cm()
        count1=session.get('count1')
        emps=userStat(employee_id)
        cursor.execute("select * from admin where employee_id=?",(employee_id))
        records2=cursor.fetchall()
        if validate_token(session.get('employee_id'), session.get('token')):
            name=session.get('name')
            print(reference_number)
            print(name)
            isexternal='no'
            levelno=0
            #reference_number=session.get('reference_number')
            session['reference_number']=reference_number
            cursor.execute("select level1_1,level1_2,level1_3,level1_4,level1_5,level1_6,level1_7,level2,level3,level4,level5,L1_1A,L1_2A,L1_3A,L1_4A,L1_5A,L1_6A,L1_7A,employee_id,policy,category,level_number,level1_number from approved_policy_records where refno = ? ",(reference_number,))
            q=cursor.fetchone()
            id=session.get('employee_id')
            levels=[]
            created_by=get_user_info(q[18])
            levels.append(get_user_info(q[0]))
            levels.append(get_user_info(q[1]))
            levels.append(get_user_info(q[2]))
            levels.append(get_user_info(q[3]))
            levels.append(get_user_info(q[4]))
            levels.append(get_user_info(q[5]))
            levels.append(get_user_info(q[6]))
            levels.append(get_user_info(q[7]))
            levels.append(get_user_info(q[8]))
            levels.append(get_user_info(q[9]))
            levels.append(get_user_info(q[10]))
            level1_1=q[0]
            level1_2=q[1]
            level1_3=q[2]
            level1_4=q[3]
            level1_5=q[4]
            level1_6=q[5]
            level1_7=q[6]
            level2=q[7]
            level3=q[8]
            level4=q[9]
            level5=q[10]
            L1_1A=q[11]
            L1_2A=q[12]
            L1_3A=q[13]
            L1_4A=q[14]
            L1_5A=q[15]
            L1_6A=q[16]
            L1_7A=q[17]
            employee_id=q[18]
            policy=q[19]
            category=q[20]
            level_number=q[21]
            level1_number=q[22]
            l=[L1_1A,L1_2A,L1_3A,L1_4A,L1_5A,L1_6A,L1_7A]
            cursor.execute('select email from users where employee_id=?',(employee_id))
            r=cursor.fetchone()
            email=r[0]
            status='Approved'
            cursor.execute("select isIS, ishod from users where name=?",(name,))
            p=cursor.fetchone()
            isIS=p[0]
            ishod=p[1]
            cursor.execute("select supporting_doc_path from approved_policy_records where refno=?",(reference_number))
            ps=cursor.fetchone()
            path_string=ps[0]
            if path_string:
                path_list=path_string.split(';')
                path_count=len(path_list)
            else:
                path_list=None
                path_count=0
            if request.method == 'POST':
                comments = request.form.get('comments')
                print(comments)
                remarks_docs=[]
                for ind in range(path_count):
                    temp=request.form.get('remarksdoc2'+str(ind+1))
                    if temp:
                        remarks_docs.append(temp)
                    else:
                        remarks_docs.append('')
            
                if remarks_docs:
                    doc_remarks='^'.join(remarks_docs)
                else:
                    doc_remarks=None
                print("remarks remarks")
                print(doc_remarks)
                cursor.execute("select doc_remarks,timestamp,level_name from history where refno=?",(reference_number))
                remarks=cursor.fetchall()
                result=[[] for i in range(path_count)]
                if remarks is not None:
                    for i in range(len(remarks)):
                        temp=remarks[i]
                        if temp[0]:
                            s=temp[0].split('^')
                            for j in range(len(s)):
                                t=[]
                                t.append(s[j])
                                t.append(temp[1])
                                t.append(temp[2])
                                result[j].append(t)
                else:
                    result=None
                now = datetime.now()
                dt_string = now.strftime("%d/%m/%Y %H:%M:%S")
                if levelnum==1:
                    cursor.execute("select supporting_doc_path from approved_policy_records where refno=?",reference_number)
                    temp=cursor.fetchone()
                    original_path_string=temp[0]
                    if original_path_string:
                        original_path_list=original_path_string.split(';')
                        path_count=len(original_path_list)
                        print(path_count)
                        for i in range(path_count):
                            supporting_doc = request.files['supportingDoc'+str(i+1)]
                            if supporting_doc:
                                filename = secure_filename(supporting_doc.filename)
                                supporting_doc_path = os.path.join(app.config['UPLOAD_FOLDER'], filename).replace('\\','/')
                                supporting_doc.save(supporting_doc_path)
                                temporary_list=[]
                                temporary_list.append(supporting_doc_path)
                                resultant_path_list= original_path_list[:i]+temporary_list+original_path_list[i+1:]
                                print(resultant_path_list)
                                resultant_string=';'.join(resultant_path_list)
                                original_path_list=resultant_path_list
                        original_path_string=';'.join(original_path_list)
                        print(original_path_string)
                        cursor.execute('update approved_policy_records set supporting_doc_path=? where refno=?',(original_path_string,reference_number))
                        conn.commit()
                    supporting_docs = request.files.getlist('supportingDocs1')
        
    # Check if any files were uploaded
                    if supporting_docs:
                        uploaded_files=[]
                        for file in supporting_docs:
                            if file:
                                filename = secure_filename(file.filename)
                                supporting_doc_path = os.path.join(app.config['UPLOAD_FOLDER'], filename).replace('\\','/')
                                file.save(supporting_doc_path)
                                print(supporting_doc_path)
                                uploaded_files.append(supporting_doc_path)
                                flash(f"Supporting document {filename} uploaded successfully", "success")
                    else:
                        supporting_doc_path = None
                    if uploaded_files:
                        paths_string = ';'.join(uploaded_files)
                        if original_path_string:
                            overall_string=original_path_string+';'+paths_string
                        else:
                            overall_string=paths_string
                        cursor.execute("update approved_policy_records set supporting_doc_path=? where refno=?",(overall_string,reference_number))
                        conn.commit()
                    else:
                        paths_string = None
                if (id==level1_1):
                    cursor.execute("update approved_policy_records set L1_1A='Approved', Remarks=null,L1_1timestamp=? where refno=?",(dt_string,reference_number,))
                    conn.commit()
                    levelno=1
                    cursor.execute("insert into history (refno,policy,category,level_number,level_name,status,comments,timestamp,employee_id,doc_remarks)values(?,?,?,?,?,?,?,?,?,?)",(reference_number,policy,category,levelno,name,status,comments,dt_string,employee_id,doc_remarks))
                    conn.commit()
                    if level_number=='1':
                        flag=1
                        for i in range(int(level1_number)):
                            if l[i]!='Approved':
                                flag=0
                        if flag==1:
                            cursor.execute("update approved_policy_records set status=? where refno=?",('Approved',reference_number))
                            conn.commit()
                        cursor.execute("select * from approved_policy_records where refno=?",(reference_number,))
                        r=cursor.fetchall()
                        html_content = render_template('download_policy1.html',levels=levels,created_by=created_by, records=r)
                        pdfkit.from_string(html_content, 'test.pdf', configuration=config)
                        add_footer('test.pdf', 'final_policy_with_footer.pdf')
                        output_filename = f"{reference_number}.pdf"
                        pdf_file_path = 'final_policy_with_footer.pdf'
                        cursor.execute('select supporting_doc_path from approved_policy_records where refno=?',(reference_number,) )
                        doc_paths=cursor.fetchone()[0]
                        send_status_mail(reference_number,policy,status,email,name,level_number,pdf_file_path,output_filename,doc_paths) 
                            
                elif (id==level1_2):
                    cursor.execute("update approved_policy_records set L1_2A='Approved', Remarks=null,L1_2timestamp=? where refno=?",(dt_string,reference_number,))
                    conn.commit()
                    levelno=1
                    cursor.execute("insert into history (refno,policy,category,level_number,level_name,status,comments,timestamp,employee_id,doc_remarks)values(?,?,?,?,?,?,?,?,?,?)",(reference_number,policy,category,levelno,name,status,comments,dt_string,employee_id,doc_remarks))
                    conn.commit()
                    if level_number=='1':
                        flag=1
                        for i in range(int(level1_number)):
                            if l[i]!='Approved':
                                flag=0
                        if flag==1:
                            cursor.execute("update approved_policy_records set status=? where refno=?",('Approved',reference_number))
                            conn.commit()
                        cursor.execute("select * from approved_policy_records where refno=?",(reference_number,))
                        r=cursor.fetchall()
                        html_content = render_template('download_policy1.html',levels=levels,created_by=created_by, records=r)
                        pdfkit.from_string(html_content, 'test.pdf', configuration=config)
                        add_footer('test.pdf', 'final_policy_with_footer.pdf')
                        output_filename = f"{reference_number}.pdf"
                        pdf_file_path = 'final_policy_with_footer.pdf'
                        cursor.execute('select supporting_doc_path from approved_policy_records where refno=?',(reference_number,) )
                        doc_paths=cursor.fetchone()[0]
                        send_status_mail(reference_number,policy,status,email,name,level_number,pdf_file_path,output_filename,doc_paths) 
                elif (id==level1_3):
                    cursor.execute("update approved_policy_records set L1_3A='Approved', Remarks=null,L1_3timestamp=? where refno=?",(dt_string,reference_number,))
                    conn.commit()
                    levelno=1
                    cursor.execute("insert into history (refno,policy,category,level_number,level_name,status,comments,timestamp,employee_id,doc_remarks)values(?,?,?,?,?,?,?,?,?,?)",(reference_number,policy,category,levelno,name,status,comments,dt_string,employee_id,doc_remarks))
                    conn.commit()
                    if level_number=='1':
                        flag=1
                        for i in range(int(level1_number)):
                            if l[i]!='Approved':
                                flag=0
                        if flag==1:
                            cursor.execute("update approved_policy_records set status=? where refno=?",('Approved',reference_number))
                            conn.commit()
                        cursor.execute("select * from approved_policy_records where refno=?",(reference_number,))
                        r=cursor.fetchall()
                        html_content = render_template('download_policy1.html',levels=levels,created_by=created_by, records=r)
                        pdfkit.from_string(html_content, 'test.pdf', configuration=config)
                        add_footer('test.pdf', 'final_policy_with_footer.pdf')
                        output_filename = f"{reference_number}.pdf"
                        pdf_file_path = 'final_policy_with_footer.pdf'
                        cursor.execute('select supporting_doc_path from approved_policy_records where refno=?',(reference_number,) )
                        doc_paths=cursor.fetchone()[0]
                        send_status_mail(reference_number,policy,status,email,name,level_number,pdf_file_path,output_filename,doc_paths) 
                elif (id==level1_4):
                    cursor.execute("update approved_policy_records set L1_4A='Approved', Remarks=null,L1_4timestamp=? where refno=?",(dt_string,reference_number,))
                    conn.commit()
                    levelno=1
                    cursor.execute("insert into history (refno,policy,category,level_number,level_name,status,comments,timestamp,employee_id,doc_remarks)values(?,?,?,?,?,?,?,?,?,?)",(reference_number,policy,category,levelno,name,status,comments,dt_string,employee_id,doc_remarks))
                    conn.commit()
                    if level_number=='1':
                        flag=1
                        for i in range(int(level1_number)):
                            if l[i]!='Approved':
                                flag=0
                        if flag==1:
                            cursor.execute("update approved_policy_records set status=? where refno=?",('Approved',reference_number))
                            conn.commit()
                        cursor.execute("select * from approved_policy_records where refno=?",(reference_number,))
                        r=cursor.fetchall()
                        html_content = render_template('download_policy1.html',levels=levels,created_by=created_by, records=r)
                        pdfkit.from_string(html_content, 'test.pdf', configuration=config)
                        add_footer('test.pdf', 'final_policy_with_footer.pdf')
                        output_filename = f"{reference_number}.pdf"
                        pdf_file_path = 'final_policy_with_footer.pdf'
                        cursor.execute('select supporting_doc_path from approved_policy_records where refno=?',(reference_number,) )
                        doc_paths=cursor.fetchone()[0]
                        send_status_mail(reference_number,policy,status,email,name,level_number,pdf_file_path,output_filename,doc_paths) 
                elif (id==level1_5):
                    cursor.execute("update approved_policy_records set L1_5A='Approved', Remarks=null,L1_5timestamp=? where refno=?",(dt_string,reference_number,))
                    conn.commit()
                    levelno=1
                    cursor.execute("insert into history (refno,policy,category,level_number,level_name,status,comments,timestamp,employee_id,doc_remarks)values(?,?,?,?,?,?,?,?,?,?)",(reference_number,policy,category,levelno,name,status,comments,dt_string,employee_id,doc_remarks))
                    conn.commit()
                    if level_number=='1':
                        flag=1
                        for i in range(int(level1_number)):
                            if l[i]!='Approved':
                                flag=0
                        if flag==1:
                            cursor.execute("update approved_policy_records set status=? where refno=?",('Approved',reference_number))
                            conn.commit()
                        cursor.execute("select * from approved_policy_records where refno=?",(reference_number,))
                        r=cursor.fetchall()
                        html_content = render_template('download_policy1.html',levels=levels,created_by=created_by, records=r)
                        pdfkit.from_string(html_content, 'test.pdf', configuration=config)
                        add_footer('test.pdf', 'final_policy_with_footer.pdf')
                        output_filename = f"{reference_number}.pdf"
                        pdf_file_path = 'final_policy_with_footer.pdf'
                        cursor.execute('select supporting_doc_path from approved_policy_records where refno=?',(reference_number,) )
                        doc_paths=cursor.fetchone()[0]
                        send_status_mail(reference_number,policy,status,email,name,level_number,pdf_file_path,output_filename,doc_paths) 
                elif (id==level1_6):
                    cursor.execute("update approved_policy_records set L1_6A='Approved', Remarks=null,L1_6timestamp=? where refno=?",(dt_string,reference_number,))
                    conn.commit()
                    levelno=1
                    cursor.execute("insert into history (refno,policy,category,level_number,level_name,status,comments,timestamp,employee_id,doc_remarks)values(?,?,?,?,?,?,?,?,?,?)",(reference_number,policy,category,levelno,name,status,comments,dt_string,employee_id,doc_remarks))
                    conn.commit()
                    if level_number=='1':
                        flag=1
                        for i in range(int(level1_number)):
                            if l[i]!='Approved':
                                flag=0
                        if flag==1:
                            cursor.execute("update approved_policy_records set status=? where refno=?",('Approved',reference_number))
                            conn.commit()
                        cursor.execute("select * from approved_policy_records where refno=?",(reference_number,))
                        r=cursor.fetchall()
                        html_content = render_template('download_policy1.html',levels=levels,created_by=created_by, records=r)
                        pdfkit.from_string(html_content, 'test.pdf', configuration=config)
                        add_footer('test.pdf', 'final_policy_with_footer.pdf')
                        output_filename = f"{reference_number}.pdf"
                        pdf_file_path = 'final_policy_with_footer.pdf'
                        cursor.execute('select supporting_doc_path from approved_policy_records where refno=?',(reference_number,) )
                        doc_paths=cursor.fetchone()[0]
                        send_status_mail(reference_number,policy,status,email,name,level_number,pdf_file_path,output_filename,doc_paths) 
                elif (id==level1_7):
                    cursor.execute("update approved_policy_records set L1_7A='Approved', Remarks=null,L1_7timestamp=? where refno=?",(dt_string,reference_number,))
                    conn.commit()
                    levelno=1
                    cursor.execute("insert into history (refno,policy,category,level_number,level_name,status,comments,timestamp,employee_id,doc_remarks)values(?,?,?,?,?,?,?,?,?,?)",(reference_number,policy,category,levelno,name,status,comments,dt_string,employee_id,doc_remarks))
                    conn.commit()
                    if level_number=='1':
                        flag=1
                        for i in range(int(level1_number)):
                            if l[i]!='Approved':
                                flag=0
                        if flag==1:
                            cursor.execute("update approved_policy_records set status=? where refno=?",('Approved',reference_number))
                            conn.commit()
                        cursor.execute("select * from approved_policy_records where refno=?",(reference_number,))
                        r=cursor.fetchall()
                        html_content = render_template('download_policy1.html',levels=levels,created_by=created_by, records=r)
                        pdfkit.from_string(html_content, 'test.pdf', configuration=config)
                        add_footer('test.pdf', 'final_policy_with_footer.pdf')
                        output_filename = f"{reference_number}.pdf"
                        pdf_file_path = 'final_policy_with_footer.pdf'
                        cursor.execute('select supporting_doc_path from approved_policy_records where refno=?',(reference_number,) )
                        doc_paths=cursor.fetchone()[0]
                        send_status_mail(reference_number,policy,status,email,name,level_number,pdf_file_path,output_filename,doc_paths) 
                elif(id==level2):
                    levelno=2
                    cursor.execute("update approved_policy_records set L2A='Approved', Remarks=null,L2timestamp=? where refno=?",(dt_string,reference_number,))
                    conn.commit()
                    cursor.execute("insert into history (refno,policy,category,level_number,level_name,status,comments,timestamp,employee_id,doc_remarks)values(?,?,?,?,?,?,?,?,?,?)",(reference_number,policy,category,levelno,name,status,comments,dt_string,employee_id,doc_remarks))
                    conn.commit()
                    if level_number=='2':
                        cursor.execute("update approved_policy_records set status=? where refno=?",('Approved',reference_number))
                        conn.commit()
                        cursor.execute("select * from approved_policy_records where refno=?",(reference_number,))
                        r=cursor.fetchall()
                        html_content = render_template('download_policy1.html',levels=levels,created_by=created_by, records=r)
                        pdfkit.from_string(html_content, 'test.pdf', configuration=config)
                        add_footer('test.pdf', 'final_policy_with_footer.pdf')
                        output_filename = f"{reference_number}.pdf"
                        pdf_file_path = 'final_policy_with_footer.pdf'
                        cursor.execute('select supporting_doc_path from approved_policy_records where refno=?',(reference_number,) )
                        doc_paths=cursor.fetchone()[0]
                        send_status_mail(reference_number,policy,status,email,name,level_number,pdf_file_path,output_filename,doc_paths) 
                elif(id==level3):
                    levelno=3
                    cursor.execute("update approved_policy_records set L3A='Approved', Remarks=null,L3timestamp=? where refno=?",(dt_string,reference_number,))
                    conn.commit()
                    cursor.execute("insert into history (refno,policy,category,level_number,level_name,status,comments,timestamp,employee_id,doc_remarks)values(?,?,?,?,?,?,?,?,?,?)",(reference_number,policy,category,levelno,name,status,comments,dt_string,employee_id,doc_remarks))
                    conn.commit()
                    if level_number=='3':
                        cursor.execute("update approved_policy_records set status=? where refno=?",('Approved',reference_number))
                        conn.commit()
                        cursor.execute("select * from approved_policy_records where refno=?",(reference_number,))
                        r=cursor.fetchall()
                        html_content = render_template('download_policy1.html',levels=levels,created_by=created_by, records=r)
                        pdfkit.from_string(html_content, 'test.pdf', configuration=config)
                        add_footer('test.pdf', 'final_policy_with_footer.pdf')
                        output_filename = f"{reference_number}.pdf"
                        pdf_file_path = 'final_policy_with_footer.pdf'
                        cursor.execute('select supporting_doc_path from approved_policy_records where refno=?',(reference_number,) )
                        doc_paths=cursor.fetchone()[0]
                        send_status_mail(reference_number,policy,status,email,name,level_number,pdf_file_path,output_filename,doc_paths) 
                elif(id==level4):
                    levelno=4
                    cursor.execute("update approved_policy_records set L4A='Approved', Remarks=null,L4timestamp=? where refno=?",(dt_string,reference_number,))
                    conn.commit()
                    cursor.execute("insert into history (refno,policy,category,level_number,level_name,status,comments,timestamp,employee_id,doc_remarks)values(?,?,?,?,?,?,?,?,?,?)",(reference_number,policy,category,levelno,name,status,comments,dt_string,employee_id,doc_remarks))
                    conn.commit()
                    if level_number=='4':
                        cursor.execute("update approved_policy_records set status=? where refno=?",('Approved',reference_number))
                        conn.commit()
                        cursor.execute("select * from approved_policy_records where refno=?",(reference_number,))
                        r=cursor.fetchall()
                        html_content = render_template('download_policy1.html', levels=levels,created_by=created_by,records=r)
                        pdfkit.from_string(html_content, 'test.pdf', configuration=config)
                        add_footer('test.pdf', 'final_policy_with_footer.pdf')
                        output_filename = f"{reference_number}.pdf"
                        pdf_file_path = 'final_policy_with_footer.pdf'
                        cursor.execute('select supporting_doc_path from approved_policy_records where refno=?',(reference_number,) )
                        doc_paths=cursor.fetchone()[0]
                        send_status_mail(reference_number,policy,status,email,name,level_number,pdf_file_path,output_filename,doc_paths) 
                else:
                    levelno=5
                    cursor.execute("update approved_policy_records set L5A='Approved', Remarks=null,L5timestamp=? where refno=?",(dt_string,reference_number,))
                    conn.commit()
                    cursor.execute("insert into history (refno,policy,category,level_number,level_name,status,comments,timestamp,employee_id,doc_remarks)values(?,?,?,?,?,?,?,?,?,?)",(reference_number,policy,category,levelno,name,status,comments,dt_string,employee_id,doc_remarks))
                    conn.commit()
                    if level_number=='5':
                        cursor.execute("update approved_policy_records set status=? where refno=?",('Approved',reference_number))
                        conn.commit()
                        cursor.execute("select * from approved_policy_records where refno=?",(reference_number,))
                        r=cursor.fetchall()
                        html_content = render_template('download_policy1.html',levels=levels,created_by=created_by, records=r)
                        pdfkit.from_string(html_content, 'test.pdf', configuration=config)
                        add_footer('test.pdf', 'final_policy_with_footer.pdf')
                        output_filename = f"{reference_number}.pdf"
                        pdf_file_path = 'final_policy_with_footer.pdf'
                        cursor.execute('select supporting_doc_path from approved_policy_records where refno=?',(reference_number,) )
                        doc_paths=cursor.fetchone()[0]
                        send_status_mail(reference_number,policy,status,email,name,level_number,pdf_file_path,output_filename,doc_paths) 
                query = """
    SELECT 
        CASE WHEN L1_1A in ('Approved','Declined') THEN level1_1 ELSE NULL END,
        CASE WHEN L1_2A in ('Approved','Declined') THEN level1_2 ELSE NULL END,
        CASE WHEN L1_3A in ('Approved','Declined') THEN level1_3 ELSE NULL END,
        CASE WHEN L1_4A in ('Approved','Declined') THEN level1_4 ELSE NULL END,
        CASE WHEN L1_5A in ('Approved','Declined') THEN level1_5 ELSE NULL END,
        CASE WHEN L1_6A in ('Approved','Declined') THEN level1_6 ELSE NULL END,
        CASE WHEN L1_7A in ('Approved','Declined') THEN level1_7 ELSE NULL END,
        CASE WHEN L2A in ('Approved','Declined') THEN level2 ELSE NULL END,
        CASE WHEN L3A in ('Approved','Declined') THEN level3 ELSE NULL END,
        CASE WHEN L4A in ('Approved','Declined') THEN level4 ELSE NULL END,
        CASE WHEN L5A in ('Approved','Declined') THEN level5 ELSE NULL END
    FROM approved_policy_records where refno=?
    """

                cursor.execute(query, (reference_number,))
                result = cursor.fetchall()
                approved_members = [member for row in result for member in row if member is not None]
                placeholders = ', '.join('?' for _ in approved_members)
                query = f"SELECT email FROM users WHERE name IN ({placeholders})"
                cursor.execute(query, approved_members)
                previous_approvers_mails=[row[0] for row in cursor.fetchall()]  

                cursor.execute("select * from approved_policy_records where refno=?",(reference_number,))
                r=cursor.fetchall()
                html_content = render_template('download_policy1.html', levels=levels,created_by=created_by,records=r)
                pdfkit.from_string(html_content, 'test.pdf', configuration=config)
                add_footer('test.pdf', 'final_policy_with_footer.pdf')
                output_filename = f"{reference_number}.pdf"
                pdf_file_path = 'final_policy_with_footer.pdf'
                cursor.execute('select supporting_doc_path from approved_policy_records where refno=?',(reference_number,) )
                doc_paths=cursor.fetchone()[0] 
                send_status_mail_to_previous_approvers(reference_number,policy,status,previous_approvers_mails,name,levelno,pdf_file_path,output_filename,doc_paths) 
                return render_template('view_pending_policy_requests.html',levels=levels,isexternal=isexternal,result=result,path_count=path_count,path_list=path_list,show_popup=True,records2=records2,record=record,person=person,category=category,counts=admin,admins=admin,emps=emps,p_count=p_count,q=q,count1=count1)
        else:
            flash('Session expired. Please log in again.', 'error')
            return render_template("login.html", show_expiry=True)       
    
@app.route('/view_declined_policy_record/<string:reference_number>/<int:path_count>/<int:levelnum>',methods=['POST'])
def view_declined_policy_records(reference_number,path_count,levelnum):
    name=session.get('name')
    cursor.execute("select name from users_external where status='Active'")
    data=[row[0] for row in cursor.fetchall()]
    print(data)
    if name in data:
        
        session['reference_number']=reference_number
        cursor.execute("select * from approved_policy_records where refno=?",(reference_number,))
        record=cursor.fetchone()
        person=[]
        admin=[]
        
        q,p_count=penapp()
        update_count_cm()
        count1=session.get('count1')
        emps=[]
        
        records2=[]
        if validate_token1(session.get('email'), session.get('token1')):
            name=session.get('name')
            print(reference_number)
            external_id=session['external_id']
            print(name)
            isexternal='yes'
            level_number=0
            #reference_number=session.get('reference_number')
            session['reference_number']=reference_number
            cursor.execute("select level1_1,level1_2,level1_3,level1_4,level1_5,level1_6,level1_7,level2,level3,level4,level5,L1_1A,L1_2A,L1_3A,L1_4A,L1_5A,L1_6A,L1_7A,employee_id,policy,category,level_number,level1_number from approved_policy_records where refno=?",(reference_number,))
            q=cursor.fetchone()
            created_by=get_user_info(q[18])
            levels=[]
            levels.append(get_user_info(q[0]))
            levels.append(get_user_info(q[1]))
            levels.append(get_user_info(q[2]))
            levels.append(get_user_info(q[3]))
            levels.append(get_user_info(q[4]))
            levels.append(get_user_info(q[5]))
            levels.append(get_user_info(q[6]))
            levels.append(get_user_info(q[7]))
            levels.append(get_user_info(q[8]))
            levels.append(get_user_info(q[9]))
            levels.append(get_user_info(q[10]))
            level1_1=q[0]
            level1_2=q[1]
            level1_3=q[2]
            level1_4=q[3]
            level1_5=q[4]
            level1_6=q[5]
            level1_7=q[6]
            level2=q[7]
            level3=q[8]
            level4=q[9]
            level5=q[10]
            L1_1A=q[11]
            L1_2A=q[12]
            L1_3A=q[13]
            L1_4A=q[14]
            L1_5A=q[15]
            L1_6A=q[16]
            L1_7A=q[17]
            employee_id=q[18]
            policy=q[19]
            category=q[20]
            level_number=q[21]
            level1_number=q[22]
            cursor.execute('select email from users where employee_id=?',(employee_id))
            r=cursor.fetchone()
            email=r[0]
            status='Declined'
        
           
            if request.method == 'POST':
                remarks = request.form.get('remarks')
                print(remarks)
                cursor.execute("select supporting_doc_path from approved_policy_records where refno=?",(reference_number))
                ps=cursor.fetchone()
                path_string=ps[0]
                if path_string:
                    path_list=path_string.split(';')
                    path_count=len(path_list)
                else:
                    path_count=0
                    path_list=None
                remarks_docs=[]
                for ind in range(path_count):
                    temp=request.form.get('remarksdoc'+str(ind+1))
                    if temp:
                        remarks_docs.append(temp)
                    else:
                        remarks_docs.append('')
            
                if remarks_docs:
                    doc_remarks='^'.join(remarks_docs)
                else:
                    doc_remarks=None
                print("remark remark")
                print(doc_remarks)
                cursor.execute("select doc_remarks,timestamp,level_name from history where refno=?",(reference_number))
                remark=cursor.fetchall()
                print(remark)
                result=[[] for i in range(path_count)]
                if remark is not None:
                    for i in range(len(remark)):
                        temp=remark[i]
                        if temp[0]:
                            s=temp[0].split('^')
                            for j in range(len(s)):
                                t=[]
                                t.append(s[j])
                                t.append(temp[1])
                                t.append(temp[2])
                                result[j].append(t)
                else:
                    result=None
                now = datetime.now()
                dt_string = now.strftime("%d/%m/%Y %H:%M:%S")
                if levelnum==1:
                    cursor.execute("select supporting_doc_path from approved_policy_records where refno=?",reference_number)
                    temp=cursor.fetchone()
                    original_path_string=temp[0]
                    if original_path_string:
                        original_path_list=original_path_string.split(';')
                        path_count=len(original_path_list)
                        print(path_count)
                        for i in range(path_count):
                            supporting_doc = request.files['supportingDoc1'+str(i+1)]
                            if supporting_doc:
                                filename = secure_filename(supporting_doc.filename)
                                supporting_doc_path = os.path.join(app.config['UPLOAD_FOLDER'], filename).replace('\\','/')
                                supporting_doc.save(supporting_doc_path)
                                temporary_list=[]
                                temporary_list.append(supporting_doc_path)
                                resultant_path_list= original_path_list[:i]+temporary_list+original_path_list[i+1:]
                                print(resultant_path_list)
                                resultant_string=';'.join(resultant_path_list)
                                original_path_list=resultant_path_list
                        original_path_string=';'.join(original_path_list)
                        print(original_path_string)
                        cursor.execute('update approved_policy_records set supporting_doc_path=? where refno=?',(original_path_string,reference_number))
                        conn.commit()
                    supporting_docs = request.files.getlist('supportingDocs2')
        
    # Check if any files were uploaded
                    if supporting_docs:
                        uploaded_files=[]
                        for file in supporting_docs:
                            if file:
                                filename = secure_filename(file.filename)
                                supporting_doc_path = os.path.join(app.config['UPLOAD_FOLDER'], filename).replace('\\','/')
                                file.save(supporting_doc_path)
                                print(supporting_doc_path)
                                uploaded_files.append(supporting_doc_path)
                                flash(f"Supporting document {filename} uploaded successfully", "success")
                    else:
                        supporting_doc_path = None
                    if uploaded_files:
                        paths_string = ';'.join(uploaded_files)
                        if original_path_string:
                            overall_string=original_path_string+';'+paths_string
                        else:
                            overall_string=paths_string
                        cursor.execute("update approved_policy_records set supporting_doc_path=? where refno=?",(overall_string,reference_number))
                        conn.commit()
                    else:
                        paths_string = None
                if (external_id==level1_1):
                    print('level1')
                    level_number=1
                    cursor.execute("update approved_policy_records set L1_1A='Declined',L1_1timestamp=?, Remarks=? ,status='Declined' where refno=?",(dt_string,remarks,reference_number,))
                    conn.commit()
                    cursor.execute("insert into history (refno,policy,category,level_number,level_name,status,comments,timestamp,employee_id,doc_remarks) values (?,?,?,?,?,?,?,?,?,?)",(reference_number,policy,category,level_number,name,status,remarks,dt_string,employee_id,doc_remarks))
                    cursor.commit()
                    cursor.execute("select * from approved_policy_records where refno=?",(reference_number,))
                    r=cursor.fetchall()
                    html_content = render_template('download_policy1.html',levels=levels,created_by=created_by, records=r)
                    pdfkit.from_string(html_content, 'test.pdf', configuration=config)
                    add_footer('test.pdf', 'final_policy_with_footer.pdf')
                    output_filename = f"{reference_number}.pdf"
                    pdf_file_path = 'final_policy_with_footer.pdf'
                    cursor.execute('select supporting_doc_path from approved_policy_records where refno=?',(reference_number,) )
                    doc_paths=cursor.fetchone()[0]
                    send_status_mail(reference_number,policy,status,email,name,level_number,pdf_file_path,output_filename,doc_paths)
                elif (external_id==level1_2):
                    print('level1')
                    level_number=1
                    cursor.execute("update approved_policy_records set L1_2A='Declined',L1_2timestamp=?, Remarks=? ,status='Declined' where refno=?",(dt_string,remarks,reference_number,))
                    conn.commit()
                    cursor.execute("insert into history (refno,policy,category,level_number,level_name,status,comments,timestamp,employee_id,doc_remarks) values (?,?,?,?,?,?,?,?,?,?)",(reference_number,policy,category,level_number,name,status,remarks,dt_string,employee_id,doc_remarks))
                    cursor.commit()
                    cursor.execute("select * from approved_policy_records where refno=?",(reference_number,))
                    r=cursor.fetchall()
                    html_content = render_template('download_policy1.html',levels=levels,created_by=created_by, records=r)
                    pdfkit.from_string(html_content, 'test.pdf', configuration=config)
                    add_footer('test.pdf', 'final_policy_with_footer.pdf')
                    output_filename = f"{reference_number}.pdf"
                    pdf_file_path = 'final_policy_with_footer.pdf'
                    cursor.execute('select supporting_doc_path from approved_policy_records where refno=?',(reference_number,) )
                    doc_paths=cursor.fetchone()[0]
                    send_status_mail(reference_number,policy,status,email,name,level_number,pdf_file_path,output_filename,doc_paths)
                elif (external_id==level1_3):
                    print('level1')
                    level_number=1
                    cursor.execute("update approved_policy_records set L1_3A='Declined',L1_3timestamp=?, Remarks=? ,status='Declined' where refno=?",(dt_string,remarks,reference_number,))
                    conn.commit()
                    cursor.execute("insert into history (refno,policy,category,level_number,level_name,status,comments,timestamp,employee_id,doc_remarks)values(?,?,?,?,?,?,?,?,?,?)",(reference_number,policy,category,level_number,name,status,remarks,dt_string,employee_id,doc_remarks))
                    cursor.commit()
                    cursor.execute("select * from approved_policy_records where refno=?",(reference_number,))
                    r=cursor.fetchall()
                    html_content = render_template('download_policy1.html',levels=levels,created_by=created_by, records=r)
                    pdfkit.from_string(html_content, 'test.pdf', configuration=config)
                    add_footer('test.pdf', 'final_policy_with_footer.pdf')
                    output_filename = f"{reference_number}.pdf"
                    pdf_file_path = 'final_policy_with_footer.pdf'
                    cursor.execute('select supporting_doc_path from approved_policy_records where refno=?',(reference_number,) )
                    doc_paths=cursor.fetchone()[0]
                    send_status_mail(reference_number,policy,status,email,name,level_number,pdf_file_path,output_filename,doc_paths)
                elif (external_id==level1_4):
                    print('level1')
                    level_number=1
                    cursor.execute("update approved_policy_records set L1_4A='Declined',L1_4timestamp=?, Remarks=? ,status='Declined' where refno=?",(dt_string,remarks,reference_number,))
                    conn.commit()
                    cursor.execute("insert into history (refno,policy,category,level_number,level_name,status,comments,timestamp,employee_id,doc_remarks)values(?,?,?,?,?,?,?,?,?,?)",(reference_number,policy,category,level_number,name,status,remarks,dt_string,employee_id,doc_remarks))
                    cursor.commit()
                    cursor.execute("select * from approved_policy_records where refno=?",(reference_number,))
                    r=cursor.fetchall()
                    html_content = render_template('download_policy1.html',levels=levels,created_by=created_by, records=r)
                    pdfkit.from_string(html_content, 'test.pdf', configuration=config)
                    add_footer('test.pdf', 'final_policy_with_footer.pdf')
                    output_filename = f"{reference_number}.pdf"
                    pdf_file_path = 'final_policy_with_footer.pdf'
                    cursor.execute('select supporting_doc_path from approved_policy_records where refno=?',(reference_number,) )
                    doc_paths=cursor.fetchone()[0]
                    send_status_mail(reference_number,policy,status,email,name,level_number,pdf_file_path,output_filename,doc_paths)
                elif (external_id==level1_5):
                    print('level1')
                    level_number=1
                    cursor.execute("update approved_policy_records set L1_5A='Declined',L1_5timestamp=?, Remarks=? ,status='Declined' where refno=?",(dt_string,remarks,reference_number,))
                    conn.commit()
                    cursor.execute("insert into history (refno,policy,category,level_number,level_name,status,comments,timestamp,employee_id,doc_remarks)values(?,?,?,?,?,?,?,?,?,?)",(reference_number,policy,category,level_number,name,status,remarks,dt_string,employee_id,doc_remarks))
                    cursor.commit()
                    cursor.execute("select * from approved_policy_records where refno=?",(reference_number,))
                    r=cursor.fetchall()
                    html_content = render_template('download_policy1.html',levels=levels,created_by=created_by, records=r)
                    pdfkit.from_string(html_content, 'test.pdf', configuration=config)
                    add_footer('test.pdf', 'final_policy_with_footer.pdf')
                    output_filename = f"{reference_number}.pdf"
                    pdf_file_path = 'final_policy_with_footer.pdf'
                    cursor.execute('select supporting_doc_path from approved_policy_records where refno=?',(reference_number,) )
                    doc_paths=cursor.fetchone()[0]
                    send_status_mail(reference_number,policy,status,email,name,level_number,pdf_file_path,output_filename,doc_paths)
                elif (external_id==level1_6):
                    print('level1')
                    level_number=1
                    cursor.execute("update approved_policy_records set L1_6A='Declined',L1_6timestamp=?, Remarks=? ,status='Declined' where refno=?",(dt_string,remarks,reference_number,))
                    conn.commit()
                    cursor.execute("insert into history (refno,policy,category,level_number,level_name,status,comments,timestamp,employee_id,doc_remarks)values(?,?,?,?,?,?,?,?,?,?)",(reference_number,policy,category,level_number,name,status,remarks,dt_string,employee_id,doc_remarks))
                    cursor.commit()
                    cursor.execute("select * from approved_policy_records where refno=?",(reference_number,))
                    r=cursor.fetchall()
                    html_content = render_template('download_policy1.html',levels=levels,created_by=created_by, records=r)
                    pdfkit.from_string(html_content, 'test.pdf', configuration=config)
                    add_footer('test.pdf', 'final_policy_with_footer.pdf')
                    output_filename = f"{reference_number}.pdf"
                    pdf_file_path = 'final_policy_with_footer.pdf'
                    cursor.execute('select supporting_doc_path from approved_policy_records where refno=?',(reference_number,) )
                    doc_paths=cursor.fetchone()[0]
                    send_status_mail(reference_number,policy,status,email,name,level_number,pdf_file_path,output_filename,doc_paths)
                elif (external_id==level1_7):
                    print('level1')
                    level_number=1
                    cursor.execute("update approved_policy_records set L1_7A='Declined',L1_7timestamp=?, Remarks=? ,status='Declined' where refno=?",(dt_string,remarks,reference_number,))
                    conn.commit()
                    cursor.execute("insert into history (refno,policy,category,level_number,level_name,status,comments,timestamp,employee_id,doc_remarks)values(?,?,?,?,?,?,?,?,?,?)",(reference_number,policy,category,level_number,name,status,remarks,dt_string,employee_id,doc_remarks))
                    cursor.commit()
                    cursor.execute("select * from approved_policy_records where refno=?",(reference_number,))
                    r=cursor.fetchall()
                    html_content = render_template('download_policy1.html',levels=levels,created_by=created_by, records=r)
                    pdfkit.from_string(html_content, 'test.pdf', configuration=config)
                    add_footer('test.pdf', 'final_policy_with_footer.pdf')
                    output_filename = f"{reference_number}.pdf"
                    pdf_file_path = 'final_policy_with_footer.pdf'
                    cursor.execute('select supporting_doc_path from approved_policy_records where refno=?',(reference_number,) )
                    doc_paths=cursor.fetchone()[0]
                    send_status_mail(reference_number,policy,status,email,name,level_number,pdf_file_path,output_filename,doc_paths)
                elif(external_id==level2):
                    level_number=2
                    cursor.execute("update approved_policy_records set L2A='Declined',L2timestamp=?, Remarks=? ,status='Declined' where refno=?",(dt_string,remarks,reference_number,))
                    conn.commit()
                    cursor.execute("insert into history (refno,policy,category,level_number,level_name,status,comments,timestamp,employee_id,doc_remarks)values(?,?,?,?,?,?,?,?,?,?)",(reference_number,policy,category,level_number,name,status,remarks,dt_string,employee_id,doc_remarks))
                    cursor.commit()
                    cursor.execute("select * from approved_policy_records where refno=?",(reference_number,))
                    r=cursor.fetchall()
                    html_content = render_template('download_policy1.html',levels=levels,created_by=created_by, records=r)
                    pdfkit.from_string(html_content, 'test.pdf', configuration=config)
                    add_footer('test.pdf', 'final_policy_with_footer.pdf')
                    output_filename = f"{reference_number}.pdf"
                    pdf_file_path = 'final_policy_with_footer.pdf'
                    cursor.execute('select supporting_doc_path from approved_policy_records where refno=?',(reference_number,) )
                    doc_paths=cursor.fetchone()[0]
                    send_status_mail(reference_number,policy,status,email,name,level_number,pdf_file_path,output_filename,doc_paths)
                elif(external_id==level3):
                    level_number=3
                    cursor.execute("update approved_policy_records set L3A='Declined', L3timestamp=?,Remarks=?,status='Declined' where refno=?",(dt_string,remarks,reference_number,))
                    conn.commit()
                    cursor.execute("insert into history (refno,policy,category,level_number,level_name,status,comments,timestamp,employee_id,doc_remarks)values(?,?,?,?,?,?,?,?,?,?)",(reference_number,policy,category,level_number,name,status,remarks,dt_string,employee_id,doc_remarks))
                    cursor.commit()
                    cursor.execute("select * from approved_policy_records where refno=?",(reference_number,))
                    r=cursor.fetchall()
                    html_content = render_template('download_policy1.html',levels=levels,created_by=created_by, records=r)
                    pdfkit.from_string(html_content, 'test.pdf', configuration=config)
                    add_footer('test.pdf', 'final_policy_with_footer.pdf')
                    output_filename = f"{reference_number}.pdf"
                    pdf_file_path = 'final_policy_with_footer.pdf'
                    cursor.execute('select supporting_doc_path from approved_policy_records where refno=?',(reference_number,) )
                    doc_paths=cursor.fetchone()[0]
                    send_status_mail(reference_number,policy,status,email,name,level_number,pdf_file_path,output_filename,doc_paths)
                elif(external_id==level4):
                    level_number=4
                    cursor.execute("update approved_policy_records set L4A='Declined',L4timestamp=?, Remarks=?,status='Declined' where refno=?",(dt_string,remarks,reference_number,))
                    conn.commit()
                    cursor.execute("insert into history (refno,policy,category,level_number,level_name,status,comments,timestamp,employee_id,doc_remarks)values(?,?,?,?,?,?,?,?,?,?)",(reference_number,policy,category,level_number,name,status,remarks,dt_string,employee_id,doc_remarks))
                    cursor.commit()
                    cursor.execute("select * from approved_policy_records where refno=?",(reference_number,))
                    r=cursor.fetchall()
                    html_content = render_template('download_policy1.html',levels=levels,created_by=created_by, records=r)
                    pdfkit.from_string(html_content, 'test.pdf', configuration=config)
                    add_footer('test.pdf', 'final_policy_with_footer.pdf')
                    output_filename = f"{reference_number}.pdf"
                    pdf_file_path = 'final_policy_with_footer.pdf'
                    cursor.execute('select supporting_doc_path from approved_policy_records where refno=?',(reference_number,) )
                    doc_paths=cursor.fetchone()[0]
                    send_status_mail(reference_number,policy,status,email,name,level_number,pdf_file_path,output_filename,doc_paths)
                else:
                    level_number=5
                    cursor.execute("update approved_policy_records set L5A='Declined', L5timestamp=?,Remarks=?,status='Declined' where refno=?",(dt_string,remarks,reference_number,))
                    conn.commit()
                    cursor.execute("insert into history (refno,policy,category,level_number,level_name,status,comments,timestamp,employee_id,doc_remarks)values(?,?,?,?,?,?,?,?,?,?)",(reference_number,policy,category,level_number,name,status,remarks,dt_string,employee_id,doc_remarks))
                    cursor.commit()
                    cursor.execute("select * from approved_policy_records where refno=?",(reference_number,))
                    r=cursor.fetchall()
                    html_content = render_template('download_policy1.html',levels=levels,created_by=created_by, records=r)
                    pdfkit.from_string(html_content, 'test.pdf', configuration=config)
                    add_footer('test.pdf', 'final_policy_with_footer.pdf')
                    output_filename = f"{reference_number}.pdf"
                    pdf_file_path = 'final_policy_with_footer.pdf'
                    cursor.execute('select supporting_doc_path from approved_policy_records where refno=?',(reference_number,) )
                    doc_paths=cursor.fetchone()[0]
                    send_status_mail(reference_number,policy,status,email,name,level_number,pdf_file_path,output_filename,doc_paths)
                query = """
                SELECT 
        CASE WHEN L1_1A in ('Approved','Declined') THEN level1_1 ELSE NULL END,
        CASE WHEN L1_2A in ('Approved','Declined') THEN level1_2 ELSE NULL END,
        CASE WHEN L1_3A in ('Approved','Declined') THEN level1_3 ELSE NULL END,
        CASE WHEN L1_4A in ('Approved','Declined') THEN level1_4 ELSE NULL END,
        CASE WHEN L1_5A in ('Approved','Declined') THEN level1_5 ELSE NULL END,
        CASE WHEN L1_6A in ('Approved','Declined') THEN level1_6 ELSE NULL END,
        CASE WHEN L1_7A in ('Approved','Declined') THEN level1_7 ELSE NULL END,
        CASE WHEN L2A in ('Approved','Declined') THEN level2 ELSE NULL END,
        CASE WHEN L3A in ('Approved','Declined') THEN level3 ELSE NULL END,
        CASE WHEN L4A in ('Approved','Declined') THEN level4 ELSE NULL END,
        CASE WHEN L5A in ('Approved','Declined') THEN level5 ELSE NULL END
    FROM approved_policy_records where refno=?
    """

                cursor.execute(query, (reference_number,))
                result = cursor.fetchall()
                approved_members = [member for row in result for member in row if member is not None]
                placeholders = ', '.join('?' for _ in approved_members)
                query = f"SELECT email FROM users WHERE name IN ({placeholders})"
                cursor.execute(query, approved_members)
                previous_approvers_mails=[row[0] for row in cursor.fetchall()]  
                cursor.execute("select * from approved_policy_records where refno=?",(reference_number,))
                r=cursor.fetchall()
                html_content = render_template('download_policy1.html',levels=levels,created_by=created_by, records=r)
                pdfkit.from_string(html_content, 'test.pdf', configuration=config)
                add_footer('test.pdf', 'final_policy_with_footer.pdf')
                output_filename = f"{reference_number}.pdf"
                pdf_file_path = 'final_policy_with_footer.pdf'
                cursor.execute('select supporting_doc_path from approved_policy_records where refno=?',(reference_number,) )
                doc_paths=cursor.fetchone()[0] 
                send_status_mail_to_previous_approvers(reference_number,policy,status,previous_approvers_mails,name,level_number,pdf_file_path,output_filename,doc_paths)
                return render_template('view_pending_policy_requests.html',levels=levels,isexternal=isexternal,result=result,path_count=path_count,path_list=path_list,show_decline=True,records2=records2,record=record,person=person,category=category,counts=admin,admins=admin,emps=emps,p_count=p_count,q=q,count1=count1)
            
        else:
            flash('Session expired. Please log in again.', 'error')
            cursor.execute("SELECT category FROM category_external")
            categories=[row[0] for row in cursor.fetchall()]
            return render_template("Others.html", show_expiry=True,active_form='login',categories=categories)
    else:
        session['reference_number']=reference_number
        cursor.execute("select * from approved_policy_records where refno=?",(reference_number,))
        record=cursor.fetchone()
        person=findperson(session['employee_id'])
        admin=findadmin(session['employee_id'])
        employee_id=session.get('employee_id')
        q,p_count=penapp()
        update_count_cm()
        count1=session.get('count1')
        emps=userStat(employee_id)
        cursor.execute("select * from admin where employee_id=?",(employee_id))
        records2=cursor.fetchall()
        if validate_token(session.get('employee_id'), session.get('token')):
            name=session.get('name')
            print(reference_number)
            print(name)
            level_number=0
            #reference_number=session.get('reference_number')
            session['reference_number']=reference_number
            cursor.execute("select level1_1,level1_2,level1_3,level1_4,level1_5,level1_6,level1_7,level2,level3,level4,level5,L1_1A,L1_2A,L1_3A,L1_4A,L1_5A,L1_6A,L1_7A,employee_id,policy,category,level_number,level1_number from approved_policy_records where refno=?",(reference_number,))
            q=cursor.fetchone()
            created_by=get_user_info(q[18])
            levels=[]
            levels.append(get_user_info(q[0]))
            levels.append(get_user_info(q[1]))
            levels.append(get_user_info(q[2]))
            levels.append(get_user_info(q[3]))
            levels.append(get_user_info(q[4]))
            levels.append(get_user_info(q[5]))
            levels.append(get_user_info(q[6]))
            levels.append(get_user_info(q[7]))
            levels.append(get_user_info(q[8]))
            levels.append(get_user_info(q[9]))
            levels.append(get_user_info(q[10]))
            level1_1=q[0]
            level1_2=q[1]
            level1_3=q[2]
            level1_4=q[3]
            level1_5=q[4]
            level1_6=q[5]
            level1_7=q[6]
            level2=q[7]
            level3=q[8]
            level4=q[9]
            level5=q[10]
            L1_1A=q[11]
            L1_2A=q[12]
            L1_3A=q[13]
            L1_4A=q[14]
            L1_5A=q[15]
            L1_6A=q[16]
            L1_7A=q[17]
            employee_id=q[18]
            policy=q[19]
            category=q[20]
            level_number=q[21]
            level1_number=q[22]
            cursor.execute('select email from users where employee_id=?',(employee_id))
            r=cursor.fetchone()
            email=r[0]
            status='Declined'
            id = session.get('employee_id')
            cursor.execute("select isIS, ishod from users where name=?",(name,))
            p=cursor.fetchone()
            isIS=p[0]
            ishod=p[1]
            if request.method == 'POST':
                remarks = request.form.get('remarks')
                print(remarks)
                cursor.execute("select supporting_doc_path from approved_policy_records where refno=?",(reference_number))
                ps=cursor.fetchone()
                path_string=ps[0]
                if path_string:
                    path_list=path_string.split(';')
                    path_count=len(path_list)
                else:
                    path_count=0
                    path_list=None
                remarks_docs=[]
                for ind in range(path_count):
                    temp=request.form.get('remarksdoc'+str(ind+1))
                    if temp:
                        remarks_docs.append(temp)
                    else:
                        remarks_docs.append('')
            
                if remarks_docs:
                    doc_remarks='^'.join(remarks_docs)
                else:
                    doc_remarks=None
                print("remark remark")
                print(doc_remarks)
                cursor.execute("select doc_remarks,timestamp,level_name from history where refno=?",(reference_number))
                remark=cursor.fetchall()
                print(remark)
                result=[[] for i in range(path_count)]
                if remark is not None:
                    for i in range(len(remark)):
                        temp=remark[i]
                        if temp[0]:
                            s=temp[0].split('^')
                            for j in range(len(s)):
                                t=[]
                                t.append(s[j])
                                t.append(temp[1])
                                t.append(temp[2])
                                result[j].append(t)
                else:
                    result=None
                now = datetime.now()
                dt_string = now.strftime("%d/%m/%Y %H:%M:%S")
                if levelnum==1:
                    cursor.execute("select supporting_doc_path from approved_policy_records where refno=?",reference_number)
                    temp=cursor.fetchone()
                    original_path_string=temp[0]
                    if original_path_string:
                        original_path_list=original_path_string.split(';')
                        path_count=len(original_path_list)
                        print(path_count)
                        for i in range(path_count):
                            supporting_doc = request.files['supportingDoc1'+str(i+1)]
                            if supporting_doc:
                                filename = secure_filename(supporting_doc.filename)
                                supporting_doc_path = os.path.join(app.config['UPLOAD_FOLDER'], filename).replace('\\','/')
                                supporting_doc.save(supporting_doc_path)
                                temporary_list=[]
                                temporary_list.append(supporting_doc_path)
                                resultant_path_list= original_path_list[:i]+temporary_list+original_path_list[i+1:]
                                print(resultant_path_list)
                                resultant_string=';'.join(resultant_path_list)
                                original_path_list=resultant_path_list
                        original_path_string=';'.join(original_path_list)
                        print(original_path_string)
                        cursor.execute('update approved_policy_records set supporting_doc_path=? where refno=?',(original_path_string,reference_number))
                        conn.commit()
                    supporting_docs = request.files.getlist('supportingDocs2')
        
    # Check if any files were uploaded
                    if supporting_docs:
                        uploaded_files=[]
                        for file in supporting_docs:
                            if file:
                                filename = secure_filename(file.filename)
                                supporting_doc_path = os.path.join(app.config['UPLOAD_FOLDER'], filename).replace('\\','/')
                                file.save(supporting_doc_path)
                                print(supporting_doc_path)
                                uploaded_files.append(supporting_doc_path)
                                flash(f"Supporting document {filename} uploaded successfully", "success")
                    else:
                        supporting_doc_path = None
                    if uploaded_files:
                        paths_string = ';'.join(uploaded_files)
                        if original_path_string:
                            overall_string=original_path_string+';'+paths_string
                        else:
                            overall_string=paths_string
                        cursor.execute("update approved_policy_records set supporting_doc_path=? where refno=?",(overall_string,reference_number))
                        conn.commit()
                    else:
                        paths_string = None
                if (id==level1_1):
                    print('level1')
                    level_number=1
                    cursor.execute("update approved_policy_records set L1_1A='Declined',L1_1timestamp=?, Remarks=? ,status='Declined' where refno=?",(dt_string,remarks,reference_number,))
                    conn.commit()
                    cursor.execute("insert into history (refno,policy,category,level_number,level_name,status,comments,timestamp,employee_id,doc_remarks) values (?,?,?,?,?,?,?,?,?,?)",(reference_number,policy,category,level_number,name,status,remarks,dt_string,employee_id,doc_remarks))
                    cursor.commit()
                    cursor.execute("select * from approved_policy_records where refno=?",(reference_number,))
                    r=cursor.fetchall()
                    html_content = render_template('download_policy1.html',levels=levels,created_by=created_by, records=r)
                    pdfkit.from_string(html_content, 'test.pdf', configuration=config)
                    add_footer('test.pdf', 'final_policy_with_footer.pdf')
                    output_filename = f"{reference_number}.pdf"
                    pdf_file_path = 'final_policy_with_footer.pdf'
                    cursor.execute('select supporting_doc_path from approved_policy_records where refno=?',(reference_number,) )
                    doc_paths=cursor.fetchone()[0]
                    send_status_mail(reference_number,policy,status,email,name,level_number,pdf_file_path,output_filename,doc_paths)
                    
                elif (id==level1_2):
                    print('level1')
                    level_number=1
                    cursor.execute("update approved_policy_records set L1_2A='Declined',L1_2timestamp=?, Remarks=? ,status='Declined' where refno=?",(dt_string,remarks,reference_number,))
                    conn.commit()
                    cursor.execute("insert into history (refno,policy,category,level_number,level_name,status,comments,timestamp,employee_id,doc_remarks) values (?,?,?,?,?,?,?,?,?,?)",(reference_number,policy,category,level_number,name,status,remarks,dt_string,employee_id,doc_remarks))
                    cursor.commit()
                    cursor.execute("select * from approved_policy_records where refno=?",(reference_number,))
                    r=cursor.fetchall()
                    html_content = render_template('download_policy1.html', levels=levels,created_by=created_by,records=r)
                    pdfkit.from_string(html_content, 'test.pdf', configuration=config)
                    add_footer('test.pdf', 'final_policy_with_footer.pdf')
                    output_filename = f"{reference_number}.pdf"
                    pdf_file_path = 'final_policy_with_footer.pdf'
                    cursor.execute('select supporting_doc_path from approved_policy_records where refno=?',(reference_number,) )
                    doc_paths=cursor.fetchone()[0]
                    send_status_mail(reference_number,policy,status,email,name,level_number,pdf_file_path,output_filename,doc_paths)
                elif (id==level1_3):
                    print('level1')
                    level_number=1
                    cursor.execute("update approved_policy_records set L1_3A='Declined',L1_3timestamp=?, Remarks=? ,status='Declined' where refno=?",(dt_string,remarks,reference_number,))
                    conn.commit()
                    cursor.execute("insert into history (refno,policy,category,level_number,level_name,status,comments,timestamp,employee_id,doc_remarks)values(?,?,?,?,?,?,?,?,?,?)",(reference_number,policy,category,level_number,name,status,remarks,dt_string,employee_id,doc_remarks))
                    cursor.commit()
                    cursor.execute("select * from approved_policy_records where refno=?",(reference_number,))
                    r=cursor.fetchall()
                    html_content = render_template('download_policy1.html', levels=levels,created_by=created_by,records=r)
                    pdfkit.from_string(html_content, 'test.pdf', configuration=config)
                    add_footer('test.pdf', 'final_policy_with_footer.pdf')
                    output_filename = f"{reference_number}.pdf"
                    pdf_file_path = 'final_policy_with_footer.pdf'
                    cursor.execute('select supporting_doc_path from approved_policy_records where refno=?',(reference_number,) )
                    doc_paths=cursor.fetchone()[0]
                    send_status_mail(reference_number,policy,status,email,name,level_number,pdf_file_path,output_filename,doc_paths)
                elif (id==level1_4):
                    print('level1')
                    level_number=1
                    cursor.execute("update approved_policy_records set L1_4A='Declined',L1_4timestamp=?, Remarks=? ,status='Declined' where refno=?",(dt_string,remarks,reference_number,))
                    conn.commit()
                    cursor.execute("insert into history (refno,policy,category,level_number,level_name,status,comments,timestamp,employee_id,doc_remarks)values(?,?,?,?,?,?,?,?,?,?)",(reference_number,policy,category,level_number,name,status,remarks,dt_string,employee_id,doc_remarks))
                    cursor.commit()
                    cursor.execute("select * from approved_policy_records where refno=?",(reference_number,))
                    r=cursor.fetchall()
                    html_content = render_template('download_policy1.html', levels=levels,created_by=created_by,records=r)
                    pdfkit.from_string(html_content, 'test.pdf', configuration=config)
                    add_footer('test.pdf', 'final_policy_with_footer.pdf')
                    output_filename = f"{reference_number}.pdf"
                    pdf_file_path = 'final_policy_with_footer.pdf'
                    cursor.execute('select supporting_doc_path from approved_policy_records where refno=?',(reference_number,) )
                    doc_paths=cursor.fetchone()[0]
                    send_status_mail(reference_number,policy,status,email,name,level_number,pdf_file_path,output_filename,doc_paths)
                elif (id==level1_5):
                    print('level1')
                    level_number=1
                    cursor.execute("update approved_policy_records set L1_5A='Declined',L1_5timestamp=?, Remarks=? ,status='Declined' where refno=?",(dt_string,remarks,reference_number,))
                    conn.commit()
                    cursor.execute("insert into history (refno,policy,category,level_number,level_name,status,comments,timestamp,employee_id,doc_remarks)values(?,?,?,?,?,?,?,?,?,?)",(reference_number,policy,category,level_number,name,status,remarks,dt_string,employee_id,doc_remarks))
                    cursor.commit()
                    cursor.execute("select * from approved_policy_records where refno=?",(reference_number,))
                    r=cursor.fetchall()
                    html_content = render_template('download_policy1.html', levels=levels,created_by=created_by,records=r)
                    pdfkit.from_string(html_content, 'test.pdf', configuration=config)
                    add_footer('test.pdf', 'final_policy_with_footer.pdf')
                    output_filename = f"{reference_number}.pdf"
                    pdf_file_path = 'final_policy_with_footer.pdf'
                    cursor.execute('select supporting_doc_path from approved_policy_records where refno=?',(reference_number,) )
                    doc_paths=cursor.fetchone()[0]
                    send_status_mail(reference_number,policy,status,email,name,level_number,pdf_file_path,output_filename,doc_paths)
                elif (id==level1_6):
                    print('level1')
                    level_number=1
                    cursor.execute("update approved_policy_records set L1_6A='Declined',L1_6timestamp=?, Remarks=? ,status='Declined' where refno=?",(dt_string,remarks,reference_number,))
                    conn.commit()
                    cursor.execute("insert into history (refno,policy,category,level_number,level_name,status,comments,timestamp,employee_id,doc_remarks)values(?,?,?,?,?,?,?,?,?,?)",(reference_number,policy,category,level_number,name,status,remarks,dt_string,employee_id,doc_remarks))
                    cursor.commit()
                    cursor.execute("select * from approved_policy_records where refno=?",(reference_number,))
                    r=cursor.fetchall()
                    html_content = render_template('download_policy1.html', levels=levels,created_by=created_by,records=r)
                    pdfkit.from_string(html_content, 'test.pdf', configuration=config)
                    add_footer('test.pdf', 'final_policy_with_footer.pdf')
                    output_filename = f"{reference_number}.pdf"
                    pdf_file_path = 'final_policy_with_footer.pdf'
                    cursor.execute('select supporting_doc_path from approved_policy_records where refno=?',(reference_number,) )
                    doc_paths=cursor.fetchone()[0]
                    send_status_mail(reference_number,policy,status,email,name,level_number,pdf_file_path,output_filename,doc_paths)
                elif (id==level1_7):
                    print('level1')
                    level_number=1
                    cursor.execute("update approved_policy_records set L1_7A='Declined',L1_7timestamp=?, Remarks=? ,status='Declined' where refno=?",(dt_string,remarks,reference_number,))
                    conn.commit()
                    cursor.execute("insert into history (refno,policy,category,level_number,level_name,status,comments,timestamp,employee_id,doc_remarks)values(?,?,?,?,?,?,?,?,?,?)",(reference_number,policy,category,level_number,name,status,remarks,dt_string,employee_id,doc_remarks))
                    cursor.commit()
                    cursor.execute("select * from approved_policy_records where refno=?",(reference_number,))
                    r=cursor.fetchall()
                    html_content = render_template('download_policy1.html',levels=levels,created_by=created_by, records=r)
                    pdfkit.from_string(html_content, 'test.pdf', configuration=config)
                    add_footer('test.pdf', 'final_policy_with_footer.pdf')
                    output_filename = f"{reference_number}.pdf"
                    pdf_file_path = 'final_policy_with_footer.pdf'
                    cursor.execute('select supporting_doc_path from approved_policy_records where refno=?',(reference_number,) )
                    doc_paths=cursor.fetchone()[0]
                    send_status_mail(reference_number,policy,status,email,name,level_number,pdf_file_path,output_filename,doc_paths)
                elif(id==level2):
                    level_number=2
                    cursor.execute("update approved_policy_records set L2A='Declined',L2timestamp=?, Remarks=? ,status='Declined' where refno=?",(dt_string,remarks,reference_number,))
                    conn.commit()
                    cursor.execute("insert into history (refno,policy,category,level_number,level_name,status,comments,timestamp,employee_id,doc_remarks)values(?,?,?,?,?,?,?,?,?,?)",(reference_number,policy,category,level_number,name,status,remarks,dt_string,employee_id,doc_remarks))
                    cursor.commit()
                    cursor.execute("select * from approved_policy_records where refno=?",(reference_number,))
                    r=cursor.fetchall()
                    html_content = render_template('download_policy1.html',levels=levels,created_by=created_by, records=r)
                    pdfkit.from_string(html_content, 'test.pdf', configuration=config)
                    add_footer('test.pdf', 'final_policy_with_footer.pdf')
                    output_filename = f"{reference_number}.pdf"
                    pdf_file_path = 'final_policy_with_footer.pdf'
                    cursor.execute('select supporting_doc_path from approved_policy_records where refno=?',(reference_number,) )
                    doc_paths=cursor.fetchone()[0]
                    send_status_mail(reference_number,policy,status,email,name,level_number,pdf_file_path,output_filename,doc_paths)
                elif(id==level3):
                    level_number=3
                    cursor.execute("update approved_policy_records set L3A='Declined', L3timestamp=?,Remarks=?,status='Declined' where refno=?",(dt_string,remarks,reference_number,))
                    conn.commit()
                    cursor.execute("insert into history (refno,policy,category,level_number,level_name,status,comments,timestamp,employee_id,doc_remarks)values(?,?,?,?,?,?,?,?,?,?)",(reference_number,policy,category,level_number,name,status,remarks,dt_string,employee_id,doc_remarks))
                    cursor.commit()
                    cursor.execute("select * from approved_policy_records where refno=?",(reference_number,))
                    r=cursor.fetchall()
                    html_content = render_template('download_policy1.html',levels=levels,created_by=created_by, records=r)
                    pdfkit.from_string(html_content, 'test.pdf', configuration=config)
                    add_footer('test.pdf', 'final_policy_with_footer.pdf')
                    output_filename = f"{reference_number}.pdf"
                    pdf_file_path = 'final_policy_with_footer.pdf'
                    cursor.execute('select supporting_doc_path from approved_policy_records where refno=?',(reference_number,) )
                    doc_paths=cursor.fetchone()[0]
                    send_status_mail(reference_number,policy,status,email,name,level_number,pdf_file_path,output_filename,doc_paths)
                elif(id==level4):
                    level_number=4
                    cursor.execute("update approved_policy_records set L4A='Declined',L4timestamp=?, Remarks=?,status='Declined' where refno=?",(dt_string,remarks,reference_number,))
                    conn.commit()
                    cursor.execute("insert into history (refno,policy,category,level_number,level_name,status,comments,timestamp,employee_id,doc_remarks)values(?,?,?,?,?,?,?,?,?,?)",(reference_number,policy,category,level_number,name,status,remarks,dt_string,employee_id,doc_remarks))
                    cursor.commit()
                    cursor.execute("select * from approved_policy_records where refno=?",(reference_number,))
                    r=cursor.fetchall()
                    html_content = render_template('download_policy1.html',levels=levels,created_by=created_by, records=r)
                    pdfkit.from_string(html_content, 'test.pdf', configuration=config)
                    add_footer('test.pdf', 'final_policy_with_footer.pdf')
                    output_filename = f"{reference_number}.pdf"
                    pdf_file_path = 'final_policy_with_footer.pdf'
                    cursor.execute('select supporting_doc_path from approved_policy_records where refno=?',(reference_number,) )
                    doc_paths=cursor.fetchone()[0]
                    send_status_mail(reference_number,policy,status,email,name,level_number,pdf_file_path,output_filename,doc_paths)
                else:
                    level_number=5
                    cursor.execute("update approved_policy_records set L5A='Declined', L5timestamp=?,Remarks=?,status='Declined' where refno=?",(dt_string,remarks,reference_number,))
                    conn.commit()
                    cursor.execute("insert into history (refno,policy,category,level_number,level_name,status,comments,timestamp,employee_id,doc_remarks)values(?,?,?,?,?,?,?,?,?,?)",(reference_number,policy,category,level_number,name,status,remarks,dt_string,employee_id,doc_remarks))
                    cursor.commit()
                    cursor.execute("select * from approved_policy_records where refno=?",(reference_number,))
                    r=cursor.fetchall()
                    html_content = render_template('download_policy1.html',levels=levels,created_by=created_by, records=r)
                    pdfkit.from_string(html_content, 'test.pdf', configuration=config)
                    add_footer('test.pdf', 'final_policy_with_footer.pdf')
                    output_filename = f"{reference_number}.pdf"
                    pdf_file_path = 'final_policy_with_footer.pdf'
                    cursor.execute('select supporting_doc_path from approved_policy_records where refno=?',(reference_number,) )
                    doc_paths=cursor.fetchone()[0]
                    send_status_mail(reference_number,policy,status,email,name,level_number,pdf_file_path,output_filename,doc_paths)
                query = """
                SELECT 
        CASE WHEN L1_1A in ('Approved','Declined') THEN level1_1 ELSE NULL END,
        CASE WHEN L1_2A in ('Approved','Declined') THEN level1_2 ELSE NULL END,
        CASE WHEN L1_3A in ('Approved','Declined') THEN level1_3 ELSE NULL END,
        CASE WHEN L1_4A in ('Approved','Declined') THEN level1_4 ELSE NULL END,
        CASE WHEN L1_5A in ('Approved','Declined') THEN level1_5 ELSE NULL END,
        CASE WHEN L1_6A in ('Approved','Declined') THEN level1_6 ELSE NULL END,
        CASE WHEN L1_7A in ('Approved','Declined') THEN level1_7 ELSE NULL END,
        CASE WHEN L2A in ('Approved','Declined') THEN level2 ELSE NULL END,
        CASE WHEN L3A in ('Approved','Declined') THEN level3 ELSE NULL END,
        CASE WHEN L4A in ('Approved','Declined') THEN level4 ELSE NULL END,
        CASE WHEN L5A in ('Approved','Declined') THEN level5 ELSE NULL END
    FROM approved_policy_records where refno=?
    """

                cursor.execute(query, (reference_number,))
                result = cursor.fetchall()
                approved_members = [member for row in result for member in row if member is not None]
                placeholders = ', '.join('?' for _ in approved_members)
                query = f"SELECT email FROM users WHERE name IN ({placeholders})"
                cursor.execute(query, approved_members)
                previous_approvers_mails=[row[0] for row in cursor.fetchall()]  
                cursor.execute("select * from approved_policy_records where refno=?",(reference_number,))
                r=cursor.fetchall()
                html_content = render_template('download_policy1.html',levels=levels,created_by=created_by, records=r)
                pdfkit.from_string(html_content, 'test.pdf', configuration=config)
                add_footer('test.pdf', 'final_policy_with_footer.pdf')
                output_filename = f"{reference_number}.pdf"
                pdf_file_path = 'final_policy_with_footer.pdf'
                cursor.execute('select supporting_doc_path from approved_policy_records where refno=?',(reference_number,) )
                doc_paths=cursor.fetchone()[0]  
                send_status_mail_to_previous_approvers(reference_number,policy,status,previous_approvers_mails,name,level_number,pdf_file_path,output_filename,doc_paths)     
                return render_template('view_pending_policy_requests.html',levels=levels,result=result,path_count=path_count,path_list=path_list,show_decline=True,records2=records2,record=record,person=person,category=category,counts=admin,admins=admin,emps=emps,p_count=p_count,q=q,count1=count1)
        else:
            flash('Session expired. Please log in again.', 'error')
            return render_template("login.html", show_expiry=True)

@app.route('/delete_doc/<string:refno>/<int:path_count>/<int:ind>')
def delete_doc(refno,path_count,ind):
   
    if validate_token(session.get('employee_id'), session.get('token')):
        cursor.execute("select supporting_doc_path from approved_policy_records where refno=?",(refno))
        temp=cursor.fetchone()
        path_string=temp[0]
        print(path_string)
        path_list=path_string.split(';')
        print(path_list)
        resultant_path_list= path_list[:ind]+path_list[ind+1:]
        print(resultant_path_list)
        resultant_string=';'.join(resultant_path_list)
        cursor.execute("update approved_policy_records set supporting_doc_path=? where refno=?",(resultant_string,refno))
        conn.commit()
        cursor.execute("select doc_remarks,timestamp from history where refno=?",(refno))
        temp1=cursor.fetchall()
        print(temp1)
        for t in temp1:
            timestamp=t[1]
            if t[0]:
                st=t[0]
                l=st.split('^')
                print(l)
                resultant_comment_list=l[:ind]+l[ind+1:]
                print(resultant_comment_list)
                resultant_comment_string='^'.join(resultant_comment_list)
                print(resultant_comment_string)
                cursor.execute("update history set doc_remarks=? where refno=? and timestamp=?",(resultant_comment_string,refno,timestamp))
                conn.commit()
 
        #fetchall the comments and delete the comments
        return redirect(url_for('modify_details_policy', reference_number=refno))
       
    else:
        flash('Session expired. Please log in again.', 'error')
        return render_template("login.html", show_expiry=True)            

@app.route('/view_record/<string:reference_number>',methods=['POST'])
def view_pending_records(reference_number):
    name=session.get('name')
    print(reference_number)
    print(name)
    #reference_number=session.get('reference_number')
    session['reference_number']=reference_number
    cursor.execute("select level1,level2,level3,level4,employee_id,category from approved_records where refno=?",(reference_number,))
    q=cursor.fetchone()
    level1=q[0]
    level2=q[1]
    level3=q[2]
    level4=q[3]
    employee_id=q[4]
    category=q[5]
    cursor.execute('select email from users where employee_id=?',(employee_id))
    r=cursor.fetchone()
    email=r[0]
    status='Declined'
     
    cursor.execute("select isIS, ishod from users where name=?",(name,))
    p=cursor.fetchone()
    isIS=p[0]
    ishod=p[1]
    if request.method == 'POST':
        remarks = request.form.get('remarks')
        print(remarks)

        if (name==level1):
            print('level1')
            cursor.execute("update approved_records set L1A='Declined', Remarks=? where refno=?",(remarks,reference_number,))
            conn.commit()
            send_status_mail(reference_number,category,status,email,name,level_number=1)
            if ishod == 'yes' and isIS == 'yes':
                return redirect(url_for('hod_login'))  # Redirect to HOD page
            else:
                return redirect(url_for('is_login'))
        elif(name==level2):
            cursor.execute("update approved_records set L2A='Declined', Remarks=? where refno=?",(remarks,reference_number,))
            conn.commit()
            send_status_mail(reference_number,category,status,email,name,level_number=2)
            if ishod == 'yes' and isIS == 'yes':
                return redirect(url_for('hod_login'))  # Redirect to HOD page
            else:
                return redirect(url_for('is_login'))        
        elif(name==level3):
            cursor.execute("update approved_records set L3A='Declined', Remarks=? where refno=?",(remarks,reference_number,))
            conn.commit()
            send_status_mail(reference_number,category,status,email,name,level_number=3)
            if ishod == 'yes' and isIS == 'yes':
                return redirect(url_for('hod_login'))  # Redirect to HOD page
            else:
                return redirect(url_for('is_login'))        
        elif(name==level4):
            cursor.execute("update approved_records set L4A='Declined', Remarks=? where refno=?",(remarks,reference_number,))
            conn.commit()
            send_status_mail(reference_number,category,status,email,name,level_number=4)
            if ishod == 'yes' and isIS == 'yes':
                return redirect(url_for('hod_login'))  # Redirect to HOD page
            else:
                return redirect(url_for('is_login'))            
        else:
            cursor.execute("update approved_records set L5A='Declined', Remarks=? where refno=?",(remarks,reference_number,))
            conn.commit()
            send_status_mail(reference_number,category,status,email,name,level_number=5)
            if ishod == 'yes' and isIS == 'yes':
                return redirect(url_for('hod_login'))  # Redirect to HOD page
            else:
                return redirect(url_for('is_login'))
            
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

def send_status_mail(reference_number, category, status, email, name, level_number,pdf_file_path, output_filename,document_paths):
    # SMTP server configuration
    SMTP_SERVER = 'appmail.larsentoubro.com'
    SMTP_PORT = 25
    SMTP_USERNAME = 'noreply.das@lntvalves.com'

    # Email subject and message
    subject = f"Status of {category}"
    message = (
        f"Your {category} with reference number: ({reference_number}) "
        f"has status: {status} by {name} (Level {level_number})"
    )

    # Create MIME email message
    msg = MIMEMultipart()
    msg['From'] = SMTP_USERNAME
    msg['To'] = email
    msg['Subject'] = subject
    msg.attach(MIMEText(message, 'plain'))

    with open(pdf_file_path, 'rb') as attachment:
        part = MIMEBase('application', 'octet-stream')
        part.set_payload(attachment.read())
        encoders.encode_base64(part)
        part.add_header('Content-Disposition', f'attachment; filename="{output_filename}"')
        msg.attach(part)
    if document_paths:
        for path in document_paths.split(';'):
            path = path.strip()  # Remove any leading/trailing whitespace
            if path:
                file_name = os.path.basename(path)
                try:
                    with open(path, 'rb') as attachment:
                        part = MIMEBase('application', 'octet-stream')
                        part.set_payload(attachment.read())
                        encoders.encode_base64(part)
                        part.add_header('Content-Disposition', f'attachment; filename="{file_name}"')
                        msg.attach(part)
                except Exception as e:
                    print(f"Error attaching file {file_name}: {e}")

    # Initialize SMTP server
    try:
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)

        # Enable STARTTLS if supported
        try:
            server.starttls()
        except smtplib.SMTPNotSupportedError:
            print("STARTTLS extension not supported by server.")

        # Since the account does not require password authentication, the login step is skipped

        # Convert message to a string and send
        text = msg.as_string()
        server.sendmail(SMTP_USERNAME, email, text)

    except Exception as e:
        print(f"Error sending status email: {e}")

    finally:
        # Quit the server
        server.quit()


@app.route('/view_rec/<string:reference_number>', methods=['POST'])
def view_pending_requests(reference_number):
    name=session.get('name')
    reference_number=session.get('reference_number')
    session['reference_number']=reference_number
    cursor.execute("select level1,level2,level3,level4,employee_id,category,level_number from approved_records where refno=?",(reference_number,))
    q=cursor.fetchone()
    level1=q[0]
    level2=q[1]
    level3=q[2]
    level4=q[3]
    employee_id=q[4]
    category=q[5]
    level_number=q[6]
    cursor.execute('select email from users where employee_id=?',(employee_id))
    r=cursor.fetchone()
    mail=r[0]

    cursor.execute("select isIS, ishod from users where name=?",(name,))
    p=cursor.fetchone()
    isIS=p[0]
    ishod=p[1]
    status='Approved'

    if (name==level1):
        cursor.execute("update approved_records set L1A='Approved', Remarks=null where refno=?",(reference_number,))
        conn.commit()
        if level_number=='1':
            cursor.execute("update approved_records set status=? where refno=?",('Approved',reference_number))
            conn.commit()
        send_status_mail(reference_number,category,status,mail,name,level_number=1)
        if ishod == 'yes' and isIS == 'yes':
            return redirect(url_for('hod_login'))  # Redirect to HOD page
        else:
            return redirect(url_for('is_login'))        
    elif(name==level2):
        cursor.execute("update approved_records set L2A='Approved', Remarks=null where refno=?",(reference_number,))
        conn.commit()
        if level_number=='2':
            cursor.execute("update approved_records set status=? where refno=?",('Approved',reference_number))
            conn.commit()
        send_status_mail(reference_number,category,status,mail,name,level_number=2)
        if ishod == 'yes' and isIS == 'yes':
            return redirect(url_for('hod_login'))  # Redirect to HOD page
        else:
            return redirect(url_for('is_login'))        
    elif(name==level3):
        cursor.execute("update approved_records set L3A='Approved', Remarks=null where refno=?",(reference_number,))
        conn.commit()
        if level_number=='3':
            cursor.execute("update approved_records set status=? where refno=?",('Approved',reference_number))
            conn.commit()
        send_status_mail(reference_number,category,status,mail,name,level_number=3)
        if ishod == 'yes' and isIS == 'yes':
            return redirect(url_for('hod_login'))  # Redirect to HOD page
        else:
            return redirect(url_for('is_login'))        
    elif(name==level4):
        cursor.execute("update approved_records set L4A='Approved', Remarks=null where refno=?",(reference_number,))
        conn.commit()
        if level_number=='4':
            cursor.execute("update approved_records set status=? where refno=?",('Approved',reference_number))
            conn.commit()
        send_status_mail(reference_number,category,status,mail,name,level_number=4)
        if ishod == 'yes' and isIS == 'yes':
            return redirect(url_for('hod_login'))  # Redirect to HOD page
        else:
            return redirect(url_for('is_login'))            
    else:
        cursor.execute("update approved_records set L5A='Approved', Remarks=null where refno=?",(reference_number,))
        conn.commit()
        if level_number=='5':
            cursor.execute("update approved_records set status=? where refno=?",('Approved',reference_number))
            conn.commit()
        send_status_mail(reference_number,category,status,mail,name,level_number=5)
        if ishod == 'yes' and isIS == 'yes':
            return redirect(url_for('hod_login'))  # Redirect to HOD page
        else:
            return redirect(url_for('is_login'))
@app.route('/view_policy_submit/<string:reference_number>/<string:category>', methods=['POST'])
def view_policy_submit(reference_number,category):
    name=session.get('name')
    reference_number=session.get('reference_number')
    session['reference_number']=reference_number
    cursor.execute("select level1,level2,level3,level4,employee_id,policy,level_number from approved_policy_records where refno=?",(reference_number,))
    q=cursor.fetchone()
    level1=q[0]
    level2=q[1]
    level3=q[2]
    level4=q[3]
    employee_id=q[4]
    policy=q[5]
    level_number=q[6]
    cursor.execute('select email from users where employee_id=?',(employee_id))
    r=cursor.fetchone()
    mail=r[0]

    cursor.execute("select isIS, ishod from users where name=?",(name,))
    p=cursor.fetchone()
    isIS=p[0]
    ishod=p[1]
    status='Approved'
    now = datetime.now()
    dt_string = now.strftime("%d/%m/%Y %H:%M:%S")
    if (name==level1):
        cursor.execute("update approved_policy_records set L1A='Approved', Remarks=null,L1timestamp=? where refno=?",(dt_string,reference_number,))
        conn.commit()
        if level_number=='1':
            cursor.execute("update approved_policy_records set status=? where refno=?",('Approved',reference_number))
            conn.commit()
        send_status_mail(reference_number,policy,status,mail,name,level_number=1)
        if ishod == 'yes' and isIS == 'yes':
            return redirect(url_for('hod_login'))  # Redirect to HOD page
        else:
            return redirect(url_for('is_login'))        
    elif(name==level2):
        cursor.execute("update approved_policy_records set L2A='Approved', Remarks=null,L2timestamp=? where refno=?",(dt_string,reference_number,))
        conn.commit()
        if level_number=='2':
            cursor.execute("update approved_policy_records set status=? where refno=?",('Approved',reference_number))
            conn.commit()
        send_status_mail(reference_number,policy,status,mail,name,level_number=2)
        if ishod == 'yes' and isIS == 'yes':
            return redirect(url_for('hod_login'))  # Redirect to HOD page
        else:
            return redirect(url_for('is_login'))        
    elif(name==level3):
        cursor.execute("update approved_policy_records set L3A='Approved', Remarks=null,L3timestamp=? where refno=?",(dt_string,reference_number,))
        conn.commit()
        if level_number=='3':
            cursor.execute("update approved_policy_records set status=? where refno=?",('Approved',reference_number))
            conn.commit()
        send_status_mail(reference_number,policy,status,mail,name,level_number=3)
        if ishod == 'yes' and isIS == 'yes':
            return redirect(url_for('hod_login'))  # Redirect to HOD page
        else:
            return redirect(url_for('is_login'))        
    elif(name==level4):
        cursor.execute("update approved_policy_records set L4A='Approved', Remarks=null,L4timestamp=? where refno=?",(dt_string,reference_number,))
        conn.commit()
        if level_number=='4':
            cursor.execute("update approved_policy_records set status=? where refno=?",('Approved',reference_number))
            conn.commit()
        send_status_mail(reference_number,policy,status,mail,name,level_number=4)
        if ishod == 'yes' and isIS == 'yes':
            return redirect(url_for('hod_login'))  # Redirect to HOD page
        else:
            return redirect(url_for('is_login'))            
    else:
        cursor.execute("update approved_policy_records set L5A='Approved', Remarks=null,L5timestamp=? where refno=?",(dt_string,reference_number,))
        conn.commit()
        if level_number=='5':
            cursor.execute("update approved_policy_records set status=? where refno=?",('Approved',reference_number))
            conn.commit()
        send_status_mail(reference_number,policy,status,mail,name,level_number=5)
        if ishod == 'yes' and isIS == 'yes':
            return redirect(url_for('hod_login'))  # Redirect to HOD page
        else:
            return redirect(url_for('is_login'))
def update_count1():
    cursor.execute("select level1,level2,level3,level4,level5,L1A, L2A, L3A, L4A, L5A from approved_records")
    records=cursor.fetchall()
    employee_id=session.get('employee_id')
    cursor.execute("select name, ishod, isIS from users where employee_id=?",(employee_id,))
    p=cursor.fetchone()
    name=p[0]
    ishod= p[1]
    isIS=p[2]
    session['name']=name
    rec=[]
    for record in records:
        level1 = record[0]
        level2 = record[1]
        level3 = record[2]
        level4 = record[3]
        level5 = record[4]
        L1A = record[5]
        L2A = record[6]
        L3A = record[7]
        L4A = record[8]
        L5A = record[9]

        if (name == level1) and (L1A==None and L2A==None and L3A==None and L4A==None and L5A==None): 
            cursor.execute("select refno, employee_id, name, category, dept from approved_records where level1=? and L1A IS NULL AND L2A IS NULL AND L3A IS NULL AND L4A IS NULL AND L5A IS NULL",(name,))
            temp = cursor.fetchone()
            rec.append(temp)
    
        elif (name == level2) and (L1A=='Approved' and L2A==None and L3A==None and L4A==None and L5A==None): 
            cursor.execute("select refno, employee_id, name, category, dept from approved_records where level2=? and L1A=? AND L2A IS NULL AND L3A IS NULL AND L4A IS NULL AND L5A IS NULL",(name,'Approved',))
            temp= cursor.fetchone()
            print('hello')
            print(temp)
            rec.append(temp)
                
        elif (name == level3) and (L1A=='Approved' and L2A=='Approved' and L3A==None and L4A==None and L5A==None): 
            cursor.execute("select refno, employee_id, name, category, dept from approved_records where level3=? and L1A=? AND L2A=? AND L3A IS NULL AND L4A IS NULL AND L5A IS NULL",(name,'Approved','Approved',))
            temp= cursor.fetchone()
            rec.append(temp)
        elif (name == level4) and (L1A=='Approved' and L2A=='Approved' and L3A=='Approved' and L4A==None and L5A==None): 
            cursor.execute("select refno, employee_id, name, category, dept from approved_records where level4=? and L1A=? AND L2A=? AND L3A=? AND L4A IS NULL AND L5A IS NULL",(name,'Approved','Approved','Approved',))
            temp= cursor.fetchone()
            rec.append(temp)
        elif (name == level5) and (L1A=='Approved' and L2A=='Approved' and L3A=='Approved' and L4A=='Approved' and L5A==None):
            cursor.execute("select refno, employee_id, name, category, dept from approved_records where level5=? and L1A=? AND L2A=? AND L3A=? AND L4A=? AND L5A IS NULL",(name,'Approved','Approved','Approved','Approved',))
            temp= cursor.fetchone()
            rec.append(temp)
        print(rec)
        count1= len(rec)
        session['count1']=count1
def getapprovers(refno):
    cursor.execute("""
        SELECT 
            CASE WHEN L1_1A = 'approved' THEN level1_1 END,
            CASE WHEN L1_2A = 'approved' THEN level1_2 END,
            CASE WHEN L1_3A = 'approved' THEN level1_3 END,
            CASE WHEN L1_4A = 'approved' THEN level1_4 END,
            CASE WHEN L1_5A = 'approved' THEN level1_5 END,
            CASE WHEN L1_6A = 'approved' THEN level1_6 END,
            CASE WHEN L1_7A = 'approved' THEN level1_7 END,
            CASE WHEN L2A = 'Approved' THEN level2 END,
            CASE WHEN L3A = 'Approved' THEN level3 END,
            CASE WHEN L4A = 'Approved' THEN level4 END,
            CASE WHEN L5A = 'Approved' THEN level5 END
        FROM approved_policy_records 
        WHERE refno = ?;
    """, (refno,))
    temp = cursor.fetchone()
    approvers_list = list(filter(None, temp))
    return approvers_list

@app.route('/<path:supporting_doc_path>')
def preview_document(supporting_doc_path):
    # Retrieve refno from session
    refno = session.get('reference_number')
    
    # Initialize approvers list
    approvers = []
    if refno:
        approvers = getapprovers(refno)
    
    # Get approvers' names if there are approvers
    approvers_names = [get_user_info(i) for i in approvers] if approvers else []
    
    parts = supporting_doc_path.split('/')
    filename = parts[-1]
    directory = '\\\\'.join(parts[2:-1]).replace('\\', '/')
    
    # Adjust directory path if necessary
    directory = directory[0:14] + directory[15:]
    full_path = f"{directory}/{filename}"

    # Check if the document is a PDF and if we have approvers
    if filename.endswith('.pdf') and approvers_names:
        # Generate a signature text with approvers' names
        approvers_text = "Approved by: " + ", ".join(approvers_names)
        
        # Call the digital signing function with approvers' names
        signed_pdf_path = send_signed_pdf(full_path, approvers_text)
        
        if signed_pdf_path:
            # Return the signed PDF for download
            return send_file(signed_pdf_path, as_attachment=True, download_name=filename)
        else:
            flash("Failed to sign the PDF. Please try again.", "error")
            return render_template("error_page.html")
    
    # If it's not a PDF or if there are no approvers, return the original file without signing
    return send_file(full_path, as_attachment=False) if filename.endswith(
        ('.xls', '.xlsx', '.docx', '.ppt', '.pptx')
    ) else send_from_directory(directory, filename, as_attachment=False)



def update_count():
    return None
    cursor.execute("select level1,level2,level3,level4,level5,L1A, L2A, L3A, L4A, L5A from approved_policy_records")
    records=cursor.fetchall()
    employee_id=session.get('employee_id')
    cursor.execute("select name, ishod, isIS from users where employee_id=?",(employee_id,))
    p=cursor.fetchone()
    name=p[0]
    ishod= p[1]
    isIS=p[2]
    session['name']=name
    rec=[]
    for record in records:
        level1 = record[0]
        level2 = record[1]
        level3 = record[2]
        level4 = record[3]
        level5 = record[4]
        L1A = record[5]
        L2A = record[6]
        L3A = record[7]
        L4A = record[8]
        L5A = record[9]

        if (name == level1) and (L1A==None and L2A==None and L3A==None and L4A==None and L5A==None): 
            cursor.execute("select refno, employee_id, name,policy, dept from approved_policy_records where level1=? and L1A IS NULL AND L2A IS NULL AND L3A IS NULL AND L4A IS NULL AND L5A IS NULL",(name,))
            temp = cursor.fetchone()
            rec.append(temp)
    
        elif (name == level2) and (L1A=='Approved' and L2A==None and L3A==None and L4A==None and L5A==None): 
            cursor.execute("select refno, employee_id, name, category, dept from approved_policy_records where level2=? and L1A=? AND L2A IS NULL AND L3A IS NULL AND L4A IS NULL AND L5A IS NULL",(name,'Approved',))
            temp= cursor.fetchone()
            print('hello')
            print(temp)
            rec.append(temp)

        elif (name == level3) and (L1A=='Approved' and L2A=='Approved' and L3A==None and L4A==None and L5A==None): 
            cursor.execute("select refno, employee_id, name, category, dept from approved_policy_records where level3=? and L1A=? AND L2A=? AND L3A IS NULL AND L4A IS NULL AND L5A IS NULL",(name,'Approved','Approved',))
            temp= cursor.fetchone()
            rec.append(temp)
        elif (name == level4) and (L1A=='Approved' and L2A=='Approved' and L3A=='Approved' and L4A==None and L5A==None): 
            cursor.execute("select refno, employee_id, name, category, dept from approved_policy_records where level4=? and L1A=? AND L2A=? AND L3A=? AND L4A IS NULL AND L5A IS NULL",(name,'Approved','Approved','Approved',))
            temp= cursor.fetchone()
            rec.append(temp)
        elif (name == level5) and (L1A=='Approved' and L2A=='Approved' and L3A=='Approved' and L4A=='Approved' and L5A==None):
            cursor.execute("select refno, employee_id, name, category, dept from approved_policy_records where level5=? and L1A=? AND L2A=? AND L3A=? AND L4A=? AND L5A IS NULL",(name,'Approved','Approved','Approved','Approved',))
            temp= cursor.fetchone()
            rec.append(temp)
        print(rec)
        count1= len(rec)
        session['count1']=count1
        

@app.route('/view/<string:reference_number>', methods=['POST'])
def approval_request(reference_number):
    if request.method=='POST':
        session['reference_number']=reference_number
        cursor.execute("select * from approved_records where refno=?",(reference_number,))
        record=cursor.fetchone()
        action = request.form.get('action')
        if action=='view':
            return render_template('view_pending_requests.html',record=record)
@app.route('/view_policy_approval/<string:reference_number>/<string:category>/<int:levelnum>', methods=['POST','GET'])
def view_policy_approval(reference_number,category,levelnum):
    name=session.get('name')
    cursor.execute("select name from users_external where status='Active'")
    data=[row[0] for row in cursor.fetchall()]
    print(data)
    if name in data:
        if validate_token1(session.get('email'), session.get('token1')):
            if request.method=='POST' or request.method=='GET':
                session['reference_number']=reference_number
                cursor.execute("select * from approved_policy_records where refno=?",(reference_number,))
                record=cursor.fetchone()
                levels=[]
                levels.append(get_user_info(record[34]))
                levels.append(get_user_info(record[35]))
                levels.append(get_user_info(record[36]))
                levels.append(get_user_info(record[37]))
                levels.append(get_user_info(record[38]))
                levels.append(get_user_info(record[39]))
                levels.append(get_user_info(record[40]))
                levels.append(get_user_info(record[14]))
                levels.append(get_user_info(record[15]))
                levels.append(get_user_info(record[16]))
                levels.append(get_user_info(record[17]))
                body_content = record.body
                print("body_content:",body_content)
                soup = BeautifulSoup(body_content,'html.parser')
                print("soup:",soup)
                print("contents:",soup.contents)
                combined_content = ""
                for element in soup.contents:
                    if isinstance(element, Tag) and element.name == 'div':
                        for child in element.children:
                            if isinstance(child, Tag) and child.name == 'table':
                                # Found a table, let's process it
                                rows = []
                                for tr in child.find_all('tr'):
                                    # Get the text of each cell
                                    cells = [cell.get_text(strip=True) for cell in tr.find_all(['td', 'th'])]
                                    rows.append(cells)
                    
                                combined_content += '<table style="border-collapse: collapse; border: 1px solid black;">'
                                for row in rows:
                                    combined_content += '<tr>'
                                    for cell in row:
                                        combined_content += f'<td style="border: 1px solid black;">{cell}</td>'
                                    combined_content += '</tr>'
                                combined_content += '</table>'
                            else:
                                # Append other content (text, other HTML tags)
                                combined_content += str(child)
                    else:
                        # If not a div, append the content as it is
                        combined_content += str(element)

                cursor.execute("select supporting_doc_path from approved_policy_records where refno=?",(reference_number))
                path_string=cursor.fetchone()[0]
                if path_string:
                    path_list=path_string.split(';')
                    path_count=len(path_list)
                else:
                    path_list=None
                    path_count=0
                print(path_count)
                action = request.form.get('action')
                
                admin=[]
                
                q,p_count=penapp()
                update_count_cm()
                count1=session.get('count1')
                emps=[]
                
                records2=[]
                cursor.execute("SELECT CASE WHEN L1_1A = 'approved' THEN level1_1 END,CASE WHEN L1_2A = 'approved' THEN level1_2 END,CASE WHEN L1_3A = 'approved' THEN level1_3 END,CASE WHEN L1_4A = 'approved' THEN level1_4 END,CASE WHEN L1_5A = 'approved' THEN level1_5 END,CASE WHEN L1_6A = 'approved' THEN level1_6 END,CASE WHEN L1_7A = 'approved' THEN level1_7 END,CASE WHEN L2A = 'Approved' THEN level2 END,CASE WHEN L3A = 'Approved' THEN level3 END,CASE WHEN L4A = 'Approved' THEN level4 END,CASE WHEN L5A = 'Approved' THEN level5 END FROM approved_policy_records WHERE refno = ? ;",(reference_number,))
                temp=cursor.fetchone()

                approvers_list=list(filter(None,temp))
                print(approvers_list)
                formatnames=[]
                if approvers_list:
                    
                    for i in approvers_list:
                        formatnames.append(get_user_info(i))
                if formatnames:
                    approvers_list=formatnames
                if approvers_list:    
                    previous_approvers=', '.join(approvers_list)
                else:
                    previous_approvers= 'No one is approved yet'
                cursor.execute("select doc_remarks,timestamp,level_name from history where refno=?",(reference_number))
                remarks=cursor.fetchall()
                result=[[] for i in range(path_count)]
                for i in range(len(remarks)):
                    temp=remarks[i]
                    if temp[0]:
                        s=temp[0].split('^')
                        for j in range(len(s)):
                            t=[]
                            t.append(s[j])
                            t.append(temp[1])
                            t.append(temp[2])
                            result[j].append(t)
                isexternal='yes'
                if action=='view':

                    return render_template('view_pending_policy_requests.html',combined_content=combined_content,levels=levels,isexternal=isexternal,levelnum=levelnum,result=result,path_list=path_list,path_count=path_count,previous_approvers=previous_approvers,records2=records2,record=record,category=category,counts=admin,admins=admin,emps=emps,p_count=p_count,q=q,count1=count1)
                else:
                    cursor.execute("select * from history where refno=? ORDER BY CONVERT(datetime, timestamp, 103) ",(reference_number,))
                    record=cursor.fetchall()
                    return render_template('view_history.html',isexternal=isexternal,records2=records2,record=record,count=len(record),category=category,counts=admin,admins=admin,emps=emps,p_count=p_count,q=q,count1=count1)
        else:
            flash('Session expired. Please log in again.', 'error')
            cursor.execute("SELECT category FROM category_external")
            categories=[row[0] for row in cursor.fetchall()]
            return render_template("Others.html", show_expiry=True,active_form='login',categories=categories)
    else:
        if validate_token(session.get('employee_id'), session.get('token')):
            if request.method=='POST' or request.method=='GET':
                session['reference_number']=reference_number
                cursor.execute("select * from approved_policy_records where refno=?",(reference_number,))
                record=cursor.fetchone()
                levels=[]
                levels.append(get_user_info(record[34]))
                levels.append(get_user_info(record[35]))
                levels.append(get_user_info(record[36]))
                levels.append(get_user_info(record[37]))
                levels.append(get_user_info(record[38]))
                levels.append(get_user_info(record[39]))
                levels.append(get_user_info(record[40]))
                levels.append(get_user_info(record[14]))
                levels.append(get_user_info(record[15]))
                levels.append(get_user_info(record[16]))
                levels.append(get_user_info(record[17]))
                body_content = record.body
                print("body_content:",body_content)
                soup = BeautifulSoup(body_content,'html.parser')
                print("soup:",soup)
                print("contents:",soup.contents)
                combined_content = ""
                for element in soup.contents:
                    if isinstance(element, Tag) and element.name == 'div':
                        for child in element.children:
                            if isinstance(child, Tag) and child.name == 'table':
                                # Found a table, let's process it
                                rows = []
                                for tr in child.find_all('tr'):
                                    # Get the text of each cell
                                    cells = [cell.get_text(strip=True) for cell in tr.find_all(['td', 'th'])]
                                    rows.append(cells)
                    
                                combined_content += '<table style="border-collapse: collapse; border: 1px solid black;">'
                                for row in rows:
                                    combined_content += '<tr>'
                                    for cell in row:
                                        combined_content += f'<td style="border: 1px solid black;">{cell}</td>'
                                    combined_content += '</tr>'
                                combined_content += '</table>'
                            else:
                                # Append other content (text, other HTML tags)
                                combined_content += str(child)
                    else:
                        # If not a div, append the content as it is
                        combined_content += str(element)
                cursor.execute("select supporting_doc_path from approved_policy_records where refno=?",(reference_number))
                path_string=cursor.fetchone()[0]
                if path_string:
                    path_list=path_string.split(';')
                    path_count=len(path_list)
                else:
                    path_list=None
                    path_count=0
                print(path_count)
                action = request.form.get('action')
                person=findperson(session['employee_id'])
                admin=findadmin(session['employee_id'])
                employee_id=session.get('employee_id')
                q,p_count=penapp()
                update_count_cm()
                count1=session.get('count1')
                emps=userStat(employee_id)
                cursor.execute("select * from admin where employee_id=?",(employee_id))
                records2=cursor.fetchall()
                cursor.execute("SELECT CASE WHEN L1_1A = 'approved' THEN level1_1 END,CASE WHEN L1_2A = 'approved' THEN level1_2 END,CASE WHEN L1_3A = 'approved' THEN level1_3 END,CASE WHEN L1_4A = 'approved' THEN level1_4 END,CASE WHEN L1_5A = 'approved' THEN level1_5 END,CASE WHEN L1_6A = 'approved' THEN level1_6 END,CASE WHEN L1_7A = 'approved' THEN level1_7 END,CASE WHEN L2A = 'Approved' THEN level2 END,CASE WHEN L3A = 'Approved' THEN level3 END,CASE WHEN L4A = 'Approved' THEN level4 END,CASE WHEN L5A = 'Approved' THEN level5 END FROM approved_policy_records WHERE refno = ? ;",(reference_number,))
                temp=cursor.fetchone()
                approvers_list=list(filter(None,temp))
                print(approvers_list)
                formatnames=[]
                if approvers_list:
                    
                    for i in approvers_list:
                        formatnames.append(get_user_info(i))
                if formatnames:
                    approvers_list=formatnames
                if approvers_list:
                    previous_approvers=', '.join(approvers_list)
                else:
                    previous_approvers= 'No one is approved yet'
                cursor.execute("select doc_remarks,timestamp,level_name from history where refno=?",(reference_number))
                remarks=cursor.fetchall()
                result=[[] for i in range(path_count)]
                for i in range(len(remarks)):
                    temp=remarks[i]
                    if temp[0]:
                        s=temp[0].split('^')
                        for j in range(len(s)):
                            t=[]
                            t.append(s[j])
                            t.append(temp[1])
                            t.append(temp[2])
                            result[j].append(t)
                isexternal='no'
                if action=='view':
                    return render_template('view_pending_policy_requests.html',combined_content=combined_content,levels=levels,isexternal=isexternal,levelnum=levelnum,result=result,path_list=path_list,path_count=path_count,previous_approvers=previous_approvers,records2=records2,record=record,person=person,category=category,counts=admin,admins=admin,emps=emps,p_count=p_count,q=q,count1=count1)
                else:
                    cursor.execute("select * from history where refno=? ORDER BY CONVERT(datetime, timestamp, 103) ",(reference_number,))
                    record=cursor.fetchall()
                    return render_template('view_history.html',isexternal=isexternal,records2=records2,record=record,count=len(record),person=person,category=category,counts=admin,admins=admin,emps=emps,p_count=p_count,q=q,count1=count1)
        else:
            flash('Session expired. Please log in again.', 'error')
            return render_template("login.html", show_expiry=True)

@app.route('/process_category',methods=['POST'])
def process_category():
    dept=session.get('dept')
    employee_id=session.get('employee_id')
    session['employee_id']=employee_id
    category=request.form.get('category')
    session['category']=category
    cursor.execute("select * from category_master where category=? and dept=?",(category,dept))
    records=cursor.fetchall()
    person=findperson(employee_id)
    return render_template('raise_approval.html',records=records,person=person)

@app.route('/hod_process_policy',methods=['POST'])
def hod_process_policy():
    dept=session.get('dept')
    employee_id=session.get('employee_id')
    session['employee_id']=employee_id
    category=request.form.get('category')
    policy=request.form.get('policy')
    session['category']=category
    admin=findadmin(employee_id)
    q,p_count=penapp()
    update_count_cm()
    count1=session.get('count1')
    emps=userStat(employee_id)
    if category=='__other__':
        session['category']=request.form.get('new_category')
    if policy != '__other__':
        cursor.execute("select * from policy_master where policy=? and dept=?",(policy,dept))
        records=cursor.fetchall()
        session['policy']=policy
        return render_template('hod_raised_policy_req.html',records=records,counts=admin,admins=admin,emps=emps,p_count=p_count,q=q,count1=count1)
    else:
        session['policy']=request.form.get('new_policy')
    return render_template('hod_raised_policy_req.html',records='notfound',counts=admin,admins=admin,emps=emps,p_count=p_count,q=q,count1=count1)

@app.route('/process_policy',methods=['POST'])
def process_policy():
    if validate_token(session.get('employee_id'), session.get('token')):
        dept=session.get('dept')
        employee_id=session.get('employee_id')
        name=session.get('name')
        session['employee_id']=employee_id
        selected_category = request.form.get('selected_category')
        if selected_category == 'other':
            new_category = request.form.get('new_category')
            session['category'] = new_category
        else:
            session['category'] = selected_category
       
        selected_policy = request.form.get('selected_policy')
        print(selected_policy)
        

        cursor.execute("select * from policy_master where policy=? and employee_id=?", (selected_policy,employee_id))
        records=cursor.fetchall()
        cursor.execute("select level1_1,level1_2,level1_3,level1_4,level1_5,level1_6,level1_7,level2,level3,level4,level5 from policy_master where policy=? and employee_id=?",(selected_policy,employee_id))
        levels = cursor.fetchone()
        
        print(levels)
      
        levels = list(levels)
        
         

            
        if levels:
            # Initialize list to hold names and departments
            user_info_list = []
            
            # Process each level
            for emp_id in levels:
                user_info = get_user_info(emp_id)
                
                # If the user_info is empty, ensure it has a length of 11 characters
                if not user_info:
                    user_info = "" * 11  # A string with 11 spaces
                
                user_info_list.append(user_info)
            
            # Now `user_info_list` contains the names formatted as "name(department)" or empty strings with 11 spaces
            # Pass `user_info_list` to the next HTML page
        else:
            user_info_list = ["" * 11] * 11
        print(user_info_list)
        level_number = 0  # Start with 0 and increment based on conditions
        
        # Check the first seven elements
        sublevels= sum(1 for element in user_info_list[:7] if element != '')
    
        # Check the first seven elements for level calculation
        if sublevels > 0:  # If at least one of the first seven elements is non-empty
            level_number += 1
        
        # Process the remaining elements
        for element in user_info_list[7:]:
            if element != '':  # Only count non-empty elements
                level_number += 1
        print(level_number)
        now = datetime.now()
        dt_string = now.strftime("%d/%m/%Y %H:%M:%S")
        
        admin=findadmin(employee_id)
        person=findperson(employee_id)
        q,p_count=penapp()
        update_count_cm()
        count1=session.get('count1')
        emps=userStat(employee_id)
        cursor.execute("select name,dept,employee_id from users where status='Active'")
        users=[[row[0],row[1],row[2]] for row in cursor.fetchall()]
        cursor.execute("select * from admin where employee_id=?",(employee_id))
        records2=cursor.fetchall()
        
        
            
        return render_template('raise_policy_approval.html',merged_name='',level_number=level_number,users_info_list=user_info_list,records2=records2,users=users,records=records,counts=admin,person=person,admins=admin,emps=emps,p_count=p_count,q=q,count1=count1)
    else:
        flash('Session expired. Please log in again.', 'error')
        return render_template("login.html", show_expiry=True)

from werkzeug.utils import secure_filename
import os
from flask import send_from_directory
 
UPLOAD_FOLDER = '//10.9.142.152/Attachments'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

@app.route('/raise_approval', methods=['POST'])
def raise_approval():
    employee_id=session.get('employee_id')
    category=session.get('category')
    subject = request.form.get('subject')
    body = request.form.get('body')
    cost = request.form.get('cost')
    travel = request.form.get('travel')
    supporting_doc = request.files['supportingDoc']
    if supporting_doc:
        filename = secure_filename(supporting_doc.filename)
        supporting_doc_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        supporting_doc.save(supporting_doc_path)
        flash("Supporting document uploaded successfully", "success")
    else:
        supporting_doc_path = None
    cursor.execute("select name,dept from users where employee_id=?",(employee_id,))
    q=cursor.fetchone()
    name=q[0]
    dept1=q[1]
    refno=generate_reference_number()
    cursor.execute("select level1,level2, level3,level4,level5,level_number from category_master where category=? and employee_id=?",(category,employee_id,))
    a=cursor.fetchone()
    level1=a[0]
    level2=a[1]
    level3=a[2]
    level4=a[3]
    level5=a[4]
    level_number=a[5]
    now = datetime.now()
    print("now =", now)
    dt_string = now.strftime("%d/%m/%Y %H:%M:%S")
    print("date and time =", dt_string)
    cursor.execute("insert into approved_records (employee_id,category,name, subject, body, cost, travel,refno,dept,level1,level2,level3,level4,level5,level_number,supporting_doc_path) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",(employee_id,category,name,subject,body,cost,travel,refno,dept1,level1,level2,level3,level4,level5,level_number,supporting_doc_path,))
    conn.commit()
    # Fetch level values from category_master
    cursor.execute('select dept from category_master where category=? and employee_id= ?',(category,employee_id))
    details=cursor.fetchone()
    dept=details[0]
    
    # Assuming you have a connection to the users table, fetch email IDs
    emails = []  # Create an empty list to store email addresses

# Assuming you have a cursor object that retrieves email addresses from a database
    cursor.execute('SELECT email FROM users WHERE name IN (?, ?, ?, ?, ?)', (level1, level2, level3, level4, level5))
    email_records = cursor.fetchall()

    for record in email_records:
        emails.append(record[0])
        print(emails)
    send_email_levels(emails,employee_id,refno,category, level1,level2,level3,level4,level5,name,dept,pdf_file_path)
    
    cursor.execute("select ishod,isIS from users where employee_id=?",(employee_id,))
    r=cursor.fetchone()
    ishod= r[0]
    isIS=r[1]
    if ishod == 'yes' and isIS == 'yes':
        return redirect(url_for('hod_login'))  # Redirect to HOD page
    elif ishod == 'no' and isIS == 'yes':
        return redirect(url_for('is_login'))   # Redirect to IS page
    else:
        return redirect(url_for('emp_login'))
from flask import send_from_directory
@app.route('/<path:filename>')
def download_document(filename):
    print("haihai")
    directory = "/uploads"
    return send_from_directory(directory, filename)

@app.route('/raise_policy_approval1', methods=['POST'])
def raise_policy_approval1():
    if validate_token(session.get('employee_id'), session.get('token')):
        employee_id = session.get('employee_id')
        category = request.form.get('category')
        policy = request.form.get('policy')
        name = session.get('name')
        now = datetime.now()
        subject = request.form.get('subject')
        others=request.form.get('selectedUsers')
        print(others)
        body = request.form.get('editor_content')
        refno=generate_reference_number()
        dt_string = now.strftime("%d/%m/%Y %H:%M:%S")
        option = request.form.get('option')
        supporting_docs = request.files.getlist('supportingDoc')
        if supporting_docs:
            uploaded_files=[]
            for file in supporting_docs:
                if file:
                    filename = secure_filename(file.filename)
                    supporting_doc_path = os.path.join(app.config['UPLOAD_FOLDER'], filename).replace('\\','/')
                    file.save(supporting_doc_path)
                    print(supporting_doc_path)
                    uploaded_files.append(supporting_doc_path)
                    flash(f"Supporting document {filename} uploaded successfully", "success")
        else:
            supporting_doc_path = None
        if uploaded_files:
            paths_string = ';'.join(uploaded_files)
        else:
            paths_string = None
        cursor.execute("select name,dept from users where employee_id=?",(employee_id,))
        q=cursor.fetchone()
        name=q[0]
        dept=q[1]
        # refno=generate_reference_number()
        routeselection = request.form.get('routeselection')
        print(routeselection)
        if routeselection == 'Create Route':
            levels01 = request.form.get('savedLevels')
            print(levels01)
            levels = int(levels01)
            sub_levels01 = request.form.get('numsub', '').strip()
            sub_levels = int(sub_levels01)
            print(sub_levels)
            level_data = []
            sub_level_data = []

            for i in range(1, levels + 1):
                level = request.form.get(f'level{i}')
                level_data.append(level)
                if i == 1:
                    for j in range(1, sub_levels + 1):
                        sub_level = request.form.get(f'sublevel1SubLevel{j}')
                        sub_level_data.append(sub_level)

            # Pad with blanks if needed
            level_data += [''] * (5 - levels)
            sub_level_data += [''] * (7 - sub_levels)

            # Combine and clean
            nresult = level_data + sub_level_data
            result = list(filter(None, nresult))
            set_result = set(result)
            print(level_data)
            print(sub_level_data)
            level_data = [row.split('^')[2] if row and len(row.split('^')) > 2 else '' for row in level_data]
            sub_level_data=[row.split('^')[2] if row and len(row.split('^')) > 2 else '' for row in sub_level_data]
            level_data = level_data[1:]
            print(level_data)
            print(sub_level_data) 
             
            if option == 'yes':
                policy=request.form.get('routeName')   
                cursor.execute('insert into policy_master (employee_id,name,dept,policy,createdon,level_number,level1_number,level2,level3,level4,level5) values (?,?,?,?,?,?,?,?,?,?,?)',(employee_id,name,dept,policy,dt_string,levels,sub_levels)+tuple(level_data))
                cursor.commit()
                cursor.execute('update policy_master set level1_1=?,level1_2=?,level1_3=?,level1_4=?,level1_5=?,level1_6=?,level1_7=?  where policy=? and employee_id = ?',tuple(sub_level_data) + (policy,employee_id))
                cursor.commit()

            level1_1=sub_level_data[0]
            level2=level_data[0]
            level3=level_data[1]
            level4=level_data[2]
            level5=level_data[3]
            level_number=levels
            level1_number=sub_levels
            level1_2=sub_level_data[1]
            level1_3=sub_level_data[2]
            level1_4=sub_level_data[3]
            level1_5=sub_level_data[4]
            level1_6=sub_level_data[5]
            level1_7=sub_level_data[6]          
        else:
            selectedroutestr = request.form.get('routeSelect')
            selectedroutelist = selectedroutestr.split('||')
            print(selectedroutelist)
            policy = selectedroutelist[1]
            cursor.execute("select level1_1,level2, level3,level4,level5,level_number,level1_number,level1_2,level1_3,level1_4,level1_5,level1_6,level1_7 from policy_master where policy=? and employee_id=?",(policy,employee_id,))
            a=cursor.fetchone()
            print(a)
            level1_1=a[0]
            level2=a[1]
            level3=a[2]
            level4=a[3]
            level5=a[4]
            level_number=a[5]
            level1_number=a[6]
            level1_2=a[7]
            level1_3=a[8]
            level1_4=a[9]
            level1_5=a[10]
            level1_6=a[11]
            level1_7=a[12]
          
        cursor.execute("insert into approved_policy_records (employee_id,category,policy,name, subject, body,refno,dept,level2,level3,level4,level5,level_number,supporting_doc_path,createdon,level1_number,level1_1,level1_2,level1_3,level1_4,level1_5,level1_6,level1_7) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",(employee_id,category,policy,name,subject,body,refno,dept,level2,level3,level4,level5,level_number,paths_string,dt_string,level1_number,level1_1,level1_2,level1_3,level1_4,level1_5,level1_6,level1_7))
        conn.commit()
        emails = []  # Create an empty list to store email addresses
   
    # Assuming you have a cursor object that retrieves email addresses from a database
        cursor.execute('SELECT email FROM users WHERE employee_id IN (?,?,?,?,?,?,?, ?, ?, ?,?)', (level1_1,level1_2,level1_3,level1_4,level1_5,level1_6,level1_7,level2, level3, level4, level5))
        email_records = cursor.fetchall()
        cursor.execute('select email from users_external where external_id in (?,?,?,?,?,?,?, ?, ?, ?,?)', (level1_1,level1_2,level1_3,level1_4,level1_5,level1_6,level1_7,level2, level3, level4, level5))
        email_external_records=cursor.fetchall()
        email_records.extend(email_external_records)
        for record in email_records:
            emails.append(record[0])
            print(emails)
        cursor.execute("select * from approved_policy_records where refno=?",(refno,))
        records=cursor.fetchall()
        cursor.execute("select * from approved_policy_records where refno=?",(refno,))
        record=cursor.fetchone()
        created_by=get_user_info(record[4])
        levels=[]
        levels.append(get_user_info(record[34]))
        levels.append(get_user_info(record[35]))
        levels.append(get_user_info(record[36]))
        levels.append(get_user_info(record[37]))
        levels.append(get_user_info(record[38]))
        levels.append(get_user_info(record[39]))
        levels.append(get_user_info(record[40]))
        levels.append(get_user_info(record[14]))
        levels.append(get_user_info(record[15]))
        levels.append(get_user_info(record[16]))
        levels.append(get_user_info(record[17]))
        html_content = render_template('download_policy1.html',levels=levels,created_by=created_by, records=records)
        pdfkit.from_string(html_content, 'test.pdf', configuration=config)
        add_footer('test.pdf', 'final_policy_with_footer.pdf')
        output_filename = f"{refno}.pdf"
        pdf_file_path = 'final_policy_with_footer.pdf'
        cursor.execute('select supporting_doc_path from approved_policy_records where refno=?',(refno,) )
        doc_paths=cursor.fetchone()[0]
        cursor.execute("select email from users where employee_id=?",employee_id)
        mail=cursor.fetchone()
        # send_email_levels(emails,employee_id,refno,category, level1_1,level1_2,level1_3,level1_4,level1_5,level1_6,level1_7,level2,level3,level4,level5,name,dept,pdf_file_path,output_filename,doc_paths)
        # send_email_to_initiator(mail,employee_id,refno,category, level1_1,level1_2,level1_3,level1_4,level1_5,level1_6,level1_7,level2,level3,level4,level5,name,dept,pdf_file_path,output_filename,doc_paths)
        # send_info_mail(others,employee_id,refno,category,name,dept,level1_1,level1_2,level1_3,level1_4,level1_5,level1_6,level1_7,level2,level3,level4,level5,pdf_file_path,output_filename,doc_paths)
        admin=findadmin(employee_id)
        person=findperson(employee_id)
        q,p_count=penapp()
        update_count_cm()
        count1=session.get('count1')
        emps=userStat(employee_id)
        cursor.execute("select name,dept,employee_id from users where status='Active'")
        users=[[row[0],row[1],row[2]] for row in cursor.fetchall()]
        cursor.execute("select * from admin where employee_id=?",(employee_id))
        records2=cursor.fetchall()
        records=[]
        cursor.execute("select * from policy_master where employee_id = ?",(employee_id))
        # cursor.execute("select * from policy_master")
        policies = cursor.fetchall()
        print(policies)
        return render_template('raise_policy_approval.html',show_popup=True,refno=refno,policies=policies,records=records,records2=records2,users=users,counts=admin,person=person,admins=admin,emps=emps,p_count=p_count,q=q,count1=count1)

    else:
        flash('Session expired. Please log in again.', 'error')
        return render_template("login.html", show_expiry=True)
@app.route('/raise_policy_approval', methods=['POST'])
def raise_policy_approval():
    if validate_token(session.get('employee_id'), session.get('token')):
        employee_id=session.get('employee_id')
        category=session.get('category')
        dept=session.get('dept')
        name=session.get('name')
        now = datetime.now()
        dt_string = now.strftime("%d.%m.%Y %H:%M:%S")
        option = request.form.get('option')
        policy = request.form.get('policy')
        subject = request.form.get('subject')
        body = request.form.get('editor_content')
        cost = request.form.get('cost')
        travel = request.form.get('travel')
        others=request.form.getlist('other')
        print(others)
        supporting_docs = request.files.getlist('supportingDoc')
        if supporting_docs:
            uploaded_files=[]
            for file in supporting_docs:
                if file:
                    filename = secure_filename(file.filename)
                    supporting_doc_path = os.path.join(app.config['UPLOAD_FOLDER'], filename).replace('\\','/')
                    file.save(supporting_doc_path)
                    print(supporting_doc_path)
                    uploaded_files.append(supporting_doc_path)
                    flash(f"Supporting document {filename} uploaded successfully", "success")
        else:
            supporting_doc_path = None
        if uploaded_files:
            paths_string = ';'.join(uploaded_files)
        else:
            paths_string = None
        cursor.execute("select name,dept from users where employee_id=?",(employee_id,))
        q=cursor.fetchone()
        name=q[0]
        dept1=q[1]
        refno=generate_reference_number()
        cursor.execute("select level1_1,level2, level3,level4,level5,level_number,level1_number,level1_2,level1_3,level1_4,level1_5,level1_6,level1_7 from policy_master where policy=? and employee_id=?",(policy,employee_id,))
        a=cursor.fetchone()
        level1_1=a[0]
        level2=a[1]
        level3=a[2]
        level4=a[3]
        level5=a[4]
        level_number=a[5]
        level1_number=a[6]
        level1_2=a[7]
        level1_3=a[8]
        level1_4=a[9]
        level1_5=a[10]
        level1_6=a[11]
        level1_7=a[12]
        now = datetime.now()
        dt_string = now.strftime("%d/%m/%Y %H:%M:%S")
        cursor.execute("select category_name from category where category_name=? and employee_id=?",(category,employee_id))
        q=cursor.fetchone()
        print("Category table")
        print(q)
        if not(q) or category not in q:
            cursor.execute("Insert into category (employee_id,dept,category_name,name,createdon) values (?,?,?,?,?)",(employee_id,dept,category,name,dt_string))  
            conn.commit()
        cursor.execute("insert into approved_policy_records (employee_id,category,policy,name, subject, body, cost, travel,refno,dept,level2,level3,level4,level5,level_number,supporting_doc_path,createdon,level1_number,level1_1,level1_2,level1_3,level1_4,level1_5,level1_6,level1_7) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",(employee_id,category,policy,name,subject,body,cost,travel,refno,dept1,level2,level3,level4,level5,level_number,paths_string,dt_string,level1_number,level1_1,level1_2,level1_3,level1_4,level1_5,level1_6,level1_7))
        conn.commit()
        # Fetch level values from category_master
        cursor.execute('select dept from category where category_name=?',(category))
        details=cursor.fetchone()
        dept=details[0]
   
        # Assuming you have a connection to the users table, fetch email IDs
        emails = []  # Create an empty list to store email addresses
   
    # Assuming you have a cursor object that retrieves email addresses from a database
        cursor.execute('SELECT email FROM users WHERE employee_id IN (?,?,?,?,?,?,?, ?, ?, ?,?)', (level1_1,level1_2,level1_3,level1_4,level1_5,level1_6,level1_7,level2, level3, level4, level5))
        email_records = cursor.fetchall()
        cursor.execute('select email from users_external where external_id in (?,?,?,?,?,?,?, ?, ?, ?,?)', (level1_1,level1_2,level1_3,level1_4,level1_5,level1_6,level1_7,level2, level3, level4, level5))
        email_external_records=cursor.fetchall()
        email_records.extend(email_external_records)
        for record in email_records:
            emails.append(record[0])
            print(emails)
        cursor.execute("select * from approved_policy_records where refno=?",(refno,))
        records=cursor.fetchall()
        cursor.execute("select * from approved_policy_records where refno=?",(refno,))
        record=cursor.fetchone()
        created_by=get_user_info(record[4])
        levels=[]
        levels.append(get_user_info(record[34]))
        levels.append(get_user_info(record[35]))
        levels.append(get_user_info(record[36]))
        levels.append(get_user_info(record[37]))
        levels.append(get_user_info(record[38]))
        levels.append(get_user_info(record[39]))
        levels.append(get_user_info(record[40]))
        levels.append(get_user_info(record[14]))
        levels.append(get_user_info(record[15]))
        levels.append(get_user_info(record[16]))
        levels.append(get_user_info(record[17]))
        html_content = render_template('download_policy1.html',levels=levels,created_by=created_by, records=records)
        pdfkit.from_string(html_content, 'test.pdf', configuration=config)
        add_footer('test.pdf', 'final_policy_with_footer.pdf')
        output_filename = f"{refno}.pdf"
        pdf_file_path = 'final_policy_with_footer.pdf'
        cursor.execute('select supporting_doc_path from approved_policy_records where refno=?',(refno,) )
        doc_paths=cursor.fetchone()[0]
        cursor.execute("select email from users where employee_id=?",employee_id)
        mail=cursor.fetchone()
        # send_email_levels(emails,employee_id,refno,category, level1_1,level1_2,level1_3,level1_4,level1_5,level1_6,level1_7,level2,level3,level4,level5,name,dept,pdf_file_path,output_filename,doc_paths)
        # send_email_to_initiator(mail,employee_id,refno,category, level1_1,level1_2,level1_3,level1_4,level1_5,level1_6,level1_7,level2,level3,level4,level5,name,dept,pdf_file_path,output_filename,doc_paths)
        # send_info_mail(others,employee_id,refno,category,name,dept,level1_1,level1_2,level1_3,level1_4,level1_5,level1_6,level1_7,level2,level3,level4,level5,pdf_file_path,output_filename,doc_paths)
       
       
        cursor.execute("select ishod,isIS from users where employee_id=?",(employee_id,))
        r=cursor.fetchone()
        ishod= r[0]
        isIS=r[1]
        dept=session.get('dept')
        employee_id=session['employee_id']
        cursor.execute("SELECT DISTINCT policy FROM policy_master WHERE employee_id=?", (employee_id,))
        policies = [row[0] for row in cursor.fetchall()]
        cursor.execute("select distinct category_name from category where employee_id=?",(employee_id,))
        categories=[row[0] for row in cursor.fetchall()]
        print(categories)
       
        admin=findadmin(session['employee_id'])
        person=findperson(session['employee_id'])
        q,p_count=penapp()
        update_count_cm()
        count1=session.get('count1')
        emps=userStat(session['employee_id'])
        cursor.execute("select * from admin where employee_id=?",(employee_id))
        records2=cursor.fetchall()
        return render_template('searchpolicy.html',show_popup=True,refno=refno,records2=records2,categories=categories,policies=policies,counts=admin,person=person,admins=admin,emps=emps,p_count=p_count,q=q,count1=count1)
    else:
        flash('Session expired. Please log in again.', 'error')
        return render_template("login.html", show_expiry=True)

@app.route('/approve_category/<string:category_name>', methods=['GET', 'POST'])
def approve_category(category_name):
    session['category_name']=category_name
    if request.method == 'POST':
        # Fetch the record based on the reference number
        conn=pyodbc.connect('DRIVER={SQL Server};SERVER=LTVLCL62751\SQLEXPRESS;DATABASE=Sample;')

        cursor = conn.cursor()
        cursor.execute("SELECT * FROM category WHERE category_name = ?", (category_name,))
        record = cursor.fetchone()

        if not record:
            flash("Record not found", "error")
            return redirect('/hod_category_master')
        
        action = request.form.get('action')
      
        if action == 'approve':
            cursor.execute("UPDATE category SET stat = 'Approved' WHERE category_name = ?", (category_name,))
            conn.commit()
            cursor.execute("Select employee_id,category_name,stat,dept from category where category_name = ?", (category_name,))
            p=cursor.fetchone()
            employee_id=p[0]
            category=p[1]
            stat=p[2]
            dept=p[3]
            cursor.execute("Select email from users where employee_id=?",(employee_id,))
            q=cursor.fetchone()
            email=q[0]
            if email:
                send_emp_email(email,category,stat)
                flash("Record approved successfully", "success")
                cursor.execute("SELECT count(*) FROM category WHERE dept = ? AND (stat IS NULL OR stat = '')", (dept,))
                q = cursor.fetchone()
                count=q[0]
                session['count']=count
                return redirect('/hod_category_master')
        elif action == 'decline':
            cursor.execute("UPDATE category SET stat = 'Declined' WHERE category_name = ?", (category_name,))
            conn.commit()
            cursor.execute("Select employee_id,category_name,stat,dept from category where category_name = ?", (category_name,))
            p=cursor.fetchone()
            employee_id=p[0]
            category=p[1]
            dept=p[3]
            stat=p[2]
            cursor.execute("Select email from users where employee_id=?",(employee_id,))
            q=cursor.fetchone()
            email=q[0]
            if email:
                send_emp_email(email,category,stat)
                flash("Record declined successfully", "success")
                cursor.execute("SELECT count(*) FROM category WHERE dept = ? AND (stat IS NULL OR stat = '')", (dept,))
                q = cursor.fetchone()
                count=q[0]
                session['count']=count
                return redirect('/hod_category_master')
            
        return redirect('/hod_category_master')
@app.route('/modify/<string:category>', methods=['GET', 'POST'])
def modify_record(category):
    session['category']=category
    if request.method == 'POST':
        # Fetch the record based on the reference number
        conn=pyodbc.connect('DRIVER={SQL Server};SERVER=LTVLCL62751\SQLEXPRESS;DATABASE=Sample;')

        cursor = conn.cursor()
        cursor.execute("SELECT * FROM category_master WHERE category = ?", (category,))
        record = cursor.fetchone()

        if not record:
            flash("Record not found", "error")
            return redirect('/hod_requests')
        
        

        action = request.form.get('action')

        if action == 'modify':
            return render_template('modify_record.html',record=record)        
        elif action == 'approve':
            cursor.execute("UPDATE category_master SET stat = 'Approved' WHERE category = ?", (category,))
            conn.commit()
            cursor.execute("Select employee_id,category,stat,dept from category_master where category = ?", (category,))
            p=cursor.fetchone()
            employee_id=p[0]
            category=p[1]
            stat=p[2]
            dept=p[3]
            cursor.execute("Select email from users where employee_id=?",(employee_id,))
            q=cursor.fetchone()
            email=q[0]
            if email:
                send_emp_email(email,category,stat)
                flash("Record approved successfully", "success")
                cursor.execute("SELECT count(*) FROM category_master WHERE dept = ? AND (stat IS NULL OR stat = '')", (dept,))
                q = cursor.fetchone()
                count=q[0]
                session['count']=count
                return redirect(url_for('hod_login'))
        elif action == 'decline':
            cursor.execute("UPDATE category_master SET stat = 'Declined' WHERE category = ?", (category,))
            conn.commit()
            cursor.execute("Select employee_id,category,stat from category_master where category = ?", (category,))
            p=cursor.fetchone()
            employee_id=p[0]
            category=p[1]
            stat=p[2]
            cursor.execute("Select email from users where employee_id=?",(employee_id,))
            q=cursor.fetchone()
            email=q[0]
            if email:
                send_emp_email(email,category,stat)
                flash("Record declined successfully", "success")
                cursor.execute("SELECT count(*) FROM category_master WHERE dept = ? AND (stat IS NULL OR stat = '')", (dept,))
                q = cursor.fetchone()
                count=q[0]
                session['count']=count
                return redirect(url_for('hod_login'))
            
        return redirect('/hod_requests')
    
@app.route('/modify_policy/<string:policy>', methods=['GET', 'POST'])
def modify_policy(policy):
    session['policy']=policy
    admin=findadmin(session['employee_id'])
    if request.method == 'POST':
        # Fetch the record based on the reference number
        employee_id=session.get('employee_id')
        conn=pyodbc.connect('DRIVER={SQL Server};SERVER=LTVLCL62751\SQLEXPRESS;DATABASE=Sample;')

        cursor = conn.cursor()
        cursor.execute("SELECT * FROM policy_master WHERE policy = ?", (policy,))
        record = cursor.fetchone()
        admin=findadmin(employee_id) 
        q,p_count=penapp()
        update_count_cm()
        count1=session.get('count1')
        emps=userStat(employee_id)
        if not record:
            flash("Record not found", "error")
            return redirect('/hod_policy_master')
        
        

        action = request.form.get('action')

        if action == 'modify':
            return render_template('modify_policy.html',record=record,counts=admin,admins=admin,emps=emps,p_count=p_count,q=q,count1=count1)       
        elif action == 'approve':
            cursor.execute("UPDATE policy_master SET stat = 'Approved' WHERE policy = ? ", (policy,))
            conn.commit()
            cursor.execute("Select employee_id,policy,stat,dept from policy_master where policy = ?", (policy,))
            p=cursor.fetchone()
            employee_id=p[0]
            category=p[1]
            stat=p[2]
            dept=p[3]
            cursor.execute("Select email from users where employee_id=?",(employee_id,))
            q=cursor.fetchone()
            email=q[0]
            if email:
                send_emp_email(email,category,stat)
                flash("Record approved successfully", "success")
                cursor.execute("SELECT count(*) FROM policy_master WHERE dept = ? AND (stat IS NULL OR stat = '')", (dept,))
                q = cursor.fetchone()
                count=q[0]
                session['count']=count
                return redirect('/hod_policy_master')
        elif action == 'decline':
            cursor.execute("UPDATE policy_master SET stat = 'Declined' WHERE policy= ?", (policy,))
            conn.commit()
            cursor.execute("Select employee_id,policy,stat,dept from policy_master where policy = ?", (policy,))
            p=cursor.fetchone()
            employee_id=p[0]
            dept=p[3]
            policy=p[1]
            stat=p[2]
            cursor.execute("Select email from users where employee_id=?",(employee_id,))
            q=cursor.fetchone()
            email=q[0]
            if email:
                send_emp_email(email,policy,stat)
                flash("Record declined successfully", "success")
                cursor.execute("SELECT count(*) FROM policy_master WHERE dept = ? AND (stat IS NULL OR stat = '')", (dept,))
                q = cursor.fetchone()
                count=q[0]
                session['count']=count
                return redirect('/hod_policy_master')
            
        return redirect('/hod_policy_master')
    
@app.route('/modify_r', methods=['POST'])
def modify_r():
    try:
        conn=pyodbc.connect('DRIVER={SQL Server};SERVER=LTVLCL62751\SQLEXPRESS;DATABASE=Sample;')

        cursor = conn.cursor()
        
        # Fetch records with null 'stat' value in the specified department
        cursor.execute("SELECT * FROM category WHERE dept = ? AND stat IS NULL", (session.get('dept'),))
        records = cursor.fetchall()

        # Update 'stat' to 'Approved' for each record
        cursor.execute("UPDATE category SET stat = 'Approved' WHERE dept = ? AND stat IS NULL", (session.get('dept'),))
        conn.commit()

        # Notify users and perform additional actions
        flash("All records with a null 'stat' value have been approved", "success")

        # Send emails to each employee
        for record in records:
            employee_id = record.employee_id
            category = record.category
            stat = 'Approved'  # Assuming you want to use 'Approved' as the status in the email

            cursor.execute("SELECT email FROM users WHERE employee_id=?", (employee_id,))
            result = cursor.fetchone()

            if result:
                email = result[0]
                send_emp_email(email, category, stat)

        return redirect('/hod_category_master')

    except Exception as e:
        print("Error:", str(e))
        flash("Error occurred while approving records", "error")
        return redirect('/hod_category_master')

@app.route('/modify_r_policy', methods=['POST'])
def modify_r_policy():
    try:
        conn=pyodbc.connect('DRIVER={SQL Server};SERVER=LTVLCL62751\SQLEXPRESS;DATABASE=Sample;')

        cursor = conn.cursor()
        
        # Fetch records with null 'stat' value in the specified department
        cursor.execute("SELECT * FROM policy_master WHERE dept = ? AND stat IS NULL", (session.get('dept'),))
        records = cursor.fetchall()

        # Update 'stat' to 'Approved' for each record
        cursor.execute("UPDATE policy_master SET stat = 'Approved' WHERE dept = ? AND stat IS NULL", (session.get('dept'),))
        conn.commit()

        # Notify users and perform additional actions
        flash("All records with a null 'stat' value have been approved", "success")

        # Send emails to each employee
        for record in records:
            employee_id = record.employee_id
            policy = record.policy
            stat = 'Approved'  # Assuming you want to use 'Approved' as the status in the email

            cursor.execute("SELECT email FROM users WHERE employee_id=?", (employee_id,))
            result = cursor.fetchone()

            if result:
                email = result[0]
                send_emp_email(email, policy, stat)

        return redirect('/hod_policy_master')

    except Exception as e:
        print("Error:", str(e))
        flash("Error occurred while approving records", "error")
        return redirect('/hod_policy_master')



import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

def send_emp_email(email, category, stat):
    # SMTP server configuration
    SMTP_SERVER = 'appmail.larsentoubro.com'
    SMTP_PORT = 25
    SMTP_USERNAME = 'noreply.das@lntvalves.com'

    # Email subject and message
    subject = f"Status on Approval Request: {category}"
    message = f"Your category master: {category} has been {stat}."

    # Create MIME email message
    msg = MIMEMultipart()
    msg['From'] = SMTP_USERNAME
    msg['To'] = email
    msg['Subject'] = subject
    msg.attach(MIMEText(message, 'plain'))

    # Initialize SMTP server
    try:
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)

        # Enable STARTTLS if supported
        try:
            server.starttls()
        except smtplib.SMTPNotSupportedError:
            print("STARTTLS extension not supported by server.")

        # Since the account does not require password authentication, the login step is skipped

        # Convert message to a string and send
        text = msg.as_string()
        server.sendmail(SMTP_USERNAME, email, text)

    except Exception as e:
        print(f"Error sending email: {e}")

    finally:
        # Quit the server
        server.quit()




import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

def send_email(to_email, employee_id, category, dept):
    # SMTP server configuration
    SMTP_SERVER = 'appmail.larsentoubro.com'
    SMTP_PORT = 25
    SMTP_USERNAME = 'noreply.das@lntvalves.com'

    # Email subject and message
    subject = f"New Approval Request for {category} in {dept} Department"
    message = (
        f"Employee: {employee_id} has requested approval for {category}.\n\n"
        "Please log in to approve."
    )

    # Create MIME email message
    msg = MIMEMultipart()
    msg['From'] = SMTP_USERNAME
    msg['To'] = to_email
    msg['Subject'] = subject
    msg.attach(MIMEText(message, 'plain'))

    # Initialize SMTP server
    try:
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)

        # Enable STARTTLS if supported
        try:
            server.starttls()
        except smtplib.SMTPNotSupportedError:
            print("STARTTLS extension not supported by server.")

        # Since the account does not require password authentication, the login step is skipped

        # Convert message to a string and send
        text = msg.as_string()
        server.sendmail(SMTP_USERNAME, to_email, text)

    except Exception as e:
        print(f"Error sending email: {e}")

    finally:
        # Quit the server
        server.quit()

@app.route('/forgot_password1', methods=['GET', 'POST'])

def forgot_password1():

 
    error_message=None
    if request.method == 'POST':

        mail=request.form['EmailId']

        session['EmailId']=mail

        otp = str(random.randint(1000, 9999))

        session['otp'] = otp  # Store OTP in session for verification

   # Send the OTP via email

        cursor.execute("select * from users_external where email=?",mail)

        user_data=cursor.fetchone()

        if user_data:

            try:

                send_otp_email(mail, otp)

 

                return render_template("email_verification1.html", mail=mail)

 

            except Exception as e:

 

                flash(f"Error sending OTP via email: {str(e)}", "error")

        else:

            error_message="Account not found on this emailID.Re-enter emailID linked with UserID"

           

 

            return render_template("forgot_password1.html",error_message=error_message)

        #return render_template('email_verification.html', email=mail)

    return render_template('forgot_password1.html')

@app.route('/forgot_password', methods=['GET', 'POST'])

def forgot_password():

 
    error_message=None
    if request.method == 'POST':

        mail=request.form['EmailId']

        session['EmailId']=mail

        otp = str(random.randint(1000, 9999))

        session['otp'] = otp  # Store OTP in session for verification

   # Send the OTP via email

        cursor.execute("select * from users where email=?",mail)

        user_data=cursor.fetchone()

        if user_data:

            try:

                send_otp_email(mail, otp)

 

                return render_template("email_verification.html", mail=mail)

 

            except Exception as e:

 

                flash(f"Error sending OTP via email: {str(e)}", "error")

        else:

            error_message="Account not found on this emailID.Re-enter emailID linked with UserID"

           

 

            return render_template("forgot_password.html",error_message=error_message)

        #return render_template('email_verification.html', email=mail)

    return render_template('forgot_password.html')
@app.route('/verify_reset_otp', methods=['POST'])

def verify_reset_otp():
    error_message=None

    user_otp = request.form['otp']

    stored_otp = session.get('otp')

    mail=session.get('EmailId')

    if user_otp == stored_otp:

        # OTP is correct, proceed to the new password creation page

        return render_template('new_password.html')

    else:

        # Incorrect OTP, show an error message

        error_message = "Invalid OTP. Please try again."

        return render_template("email_verification.html", mail=mail,error_message=error_message)
@app.route('/verify_reset_otp1', methods=['POST'])

def verify_reset_otp1():
    error_message=None

    user_otp = request.form['otp']

    stored_otp = session.get('otp')

    mail=session.get('EmailId')

    if user_otp == stored_otp:

        # OTP is correct, proceed to the new password creation page

        return render_template('new_password1.html')

    else:

        # Incorrect OTP, show an error message

        error_message = "Invalid OTP. Please try again."

        return render_template("email_verification1.html", mail=mail,error_message=error_message)
@app.route('/update_password1', methods=['POST'])
 
def update_password1():
    error_message=None
 
    # Retrieve the new password from the form and update it in the database
 
    # Update the password in the database for the user associated with the email
 
    if request.method == 'POST':
 
        new_password = request.form['new_password']
 
        confirm_password = request.form['confirm_password']
 
 
 
        # Ensure that the new password matches the confirmed password
 
        if new_password != confirm_password:
 
            error_message = "Passwords do not match. Please try again."
 
            return render_template("new_password1.html", error_message=error_message)
       
        if not is_strong_password(new_password):
                error_message = "Password is not strong enough. Please choose a stronger password."
                return render_template("new_password1.html", error_message=error_message)
 
 
        # Get the email associated with the user from the session or form
 
        mail=session['EmailId']  # Assuming you stored the email during OTP verification
 
 
 
        # Update the password in the database for the user associated with the email
 
        try:
 
            update_password_in_database1(mail, new_password)  # Implement this function
 
            return render_template("new_password1.html", show_popup=True)  # Redirect to a login page or success page
 
        except Exception as e:
 
            flash(f"Error updating password: {str(e)}", "error")
 
            return render_template("new_password1.html")
 
    # Redirect to a success page or login page
    cursor.execute("SELECT category FROM category_external")
    categories=[row[0] for row in cursor.fetchall()]
    return render_template('Others.html',active_form='login',categories=categories)
@app.route('/update_password', methods=['POST'])
 
def update_password():
    error_message=None
 
    # Retrieve the new password from the form and update it in the database
 
    # Update the password in the database for the user associated with the email
 
    if request.method == 'POST':
 
        new_password = request.form['new_password']
 
        confirm_password = request.form['confirm_password']
 
 
 
        # Ensure that the new password matches the confirmed password
 
        if new_password != confirm_password:
 
            error_message = "Passwords do not match. Please try again."
 
            return render_template("new_password.html", error_message=error_message)
       
        if not is_strong_password(new_password):
                error_message = "Password is not strong enough. Please choose a stronger password."
                return render_template("new_password.html", error_message=error_message)
 
 
        # Get the email associated with the user from the session or form
 
        mail=session['EmailId']  # Assuming you stored the email during OTP verification
 
 
 
        # Update the password in the database for the user associated with the email
 
        try:
 
            update_password_in_database(mail, new_password)  # Implement this function
 
            return render_template("new_password.html", show_popup=True)  # Redirect to a login page or success page
 
        except Exception as e:
 
            flash(f"Error updating password: {str(e)}", "error")
 
            return render_template("new_password.html")
 
    # Redirect to a success page or login page
 
    return render_template('login.html')

@app.route('/returned')
def returned():
    return render_template('/index.html')

@app.route('/madadmin')
def madadmin():
    if validate_token(session.get('employee_id'), session.get('token')):
        r=session.get('role')
        if r=='1':
            employee_id=session.get('employee_id')
            cursor.execute('select employee_id from admin where employee_id!=?',(employee_id))
            records=cursor.fetchall()
            person=findperson(employee_id)
            admin=findadmin(employee_id)
            q,p_count=penapp()
            update_count_cm()
            count1=session.get('count1')
            emps=userStat(employee_id)
            cursor.execute("select * from admin where employee_id=?",(employee_id))
            records2=cursor.fetchall()
            return render_template('manageadmin.html',records2=records2,records=records,person=person,counts=admin,admins=admin,emps=emps,p_count=p_count,q=q,count1=count1)
        else:
            active_item = 'home'
            employee_id=session.get('employee_id')
            person=findperson(session['employee_id'])
            admin=findadmin(session['employee_id'])
            q, p_count = penapp()
            update_count_cm()
            count1 = session.get('count1')
            emps = userStat(employee_id)
            cursor.execute("select * from admin where employee_id=?", (employee_id,))
            records2 = cursor.fetchall()
            return render_template('index1.html',show_adminpopup=True,active_item=active_item, admins=admin, emps=emps, p_count=p_count, q=q, count1=count1, records2=records2,person=person)
    else:
        flash('Session expired. Please log in again.', 'error')
        return render_template('manageadmin.html',show_expiry=True)

@app.route('/manageadmin/<string:employee_id>',methods=['post'])
def manageadmin(employee_id):
    if validate_token(session.get('employee_id'), session.get('token')):
        cursor.execute("delete from admin where employee_id=?",(employee_id))
        conn.commit()
        employee=session.get('employee_id')
        cursor.execute("select * from admin where employee_id=?",(employee))
        records=cursor.fetchall()
        admin=findadmin(employee_id)
        q,p_count=penapp()
        update_count_cm()
        count1=session.get('count1')
        emps=userStat(employee_id)
        return render_template('manageadmin.html',show_popup=True)
    else:
        flash('Session expired. Please log in again.', 'error')
        return render_template('manageadmin.html',show_expiry=True)
def update_password_in_database1(mail, new_password):

    try:

        # Define your database connection details
        conn=pyodbc.connect('DRIVER={SQL Server};SERVER=LTVLCL62751\SQLEXPRESS;DATABASE=Sample;')


       

        # Create a cursor for executing SQL commands

        cursor = conn.cursor()

        hashed_password = bcrypt.hashpw(new_password.encode('utf-8'), bcrypt.gensalt())

        # Define the SQL query to update the password based on the user's email

        update_query = "UPDATE users_external SET password = ? WHERE email = ?"

       

        # Execute the query with the new password and user's email

        cursor.execute(update_query, (hashed_password,mail ))

       

        # Commit the transaction to save the changes in the database

        conn.commit()

 

        # Close the database connection

        conn.close()

       

        # Password update successful

        return True

    except Exception as e:

        # Handle any exceptions (e.g., database connection error)

        print("Error updating password:", str(e))

        return False
def update_password_in_database(mail, new_password):

    try:

        # Define your database connection details
        conn=pyodbc.connect('DRIVER={SQL Server};SERVER=LTVLCL62751\SQLEXPRESS;DATABASE=Sample;')


       

        # Create a cursor for executing SQL commands

        cursor = conn.cursor()

        hashed_password = bcrypt.hashpw(new_password.encode('utf-8'), bcrypt.gensalt())

        # Define the SQL query to update the password based on the user's email

        update_query = "UPDATE users SET password = ? WHERE email = ?"

       

        # Execute the query with the new password and user's email

        cursor.execute(update_query, (hashed_password,mail ))

       

        # Commit the transaction to save the changes in the database

        conn.commit()

 

        # Close the database connection

        conn.close()

       

        # Password update successful

        return True

    except Exception as e:

        # Handle any exceptions (e.g., database connection error)

        print("Error updating password:", str(e))

        return False


@app.route('/signup', methods=['GET','POST'])

def signup():

    error_message=None

    if request.method == 'POST':

        employee_id = request.form['employee_id']

        # Retrieve user data from the database based on the entered Employee ID

        conn=pyodbc.connect('DRIVER={SQL Server};SERVER=LTVLCL62751\SQLEXPRESS;DATABASE=Sample;')


        cursor = conn.cursor()

        cursor.execute("SELECT name, email, mobile FROM users WHERE employee_id=?", (employee_id,))

        user_data = cursor.fetchone()

       

        print("hai1")

        print(user_data)

        if user_data:

           

            print("hai")

            name, email, mobile = user_data

            print(email)

            password = request.form['password']    

            if not is_strong_password(password):

                error_message = "Password is not strong enough. Please choose a stronger password."

                return render_template("signup.html", error_message=error_message)

            otp = str(random.randint(1000, 9999))

            session['email']=email

            print(otp)

            session['otp'] = otp  # Store OTP in session for verification

            # Send the OTP via email

            send_otp_email(email, otp)

            print("hello")

            return render_template("otp_verification.html", name=name, email=email, employee_id=employee_id, password=password, mobile=mobile)

        else:

            error_message="Employee ID not found in the database. Please try again."

    return render_template('signup.html',error_message=error_message)


@app.route('/fetch_user_data', methods=['POST'])

def fetch_user_data():

    employee_id = request.form['employee_id']

    conn=pyodbc.connect('DRIVER={SQL Server};SERVER=LTVLCL62751\SQLEXPRESS;DATABASE=Sample;')


    cursor = conn.cursor()

    # Retrieve user data from the database based on the entered Employee ID

    cursor.execute("SELECT name, email, mobile FROM users WHERE employee_id=?", (employee_id,) )

    user_data = cursor.fetchone()

    q1=cursor.fetchone()

    cursor.execute("select * from users where employee_id=? and password is not null",(employee_id,))

    q2=cursor.fetchone()

    if user_data:

        if not(q2):

            name, email, mobile = user_data

            return jsonify({'name': name, 'email': email, 'mobile': mobile,'user':1,'pass':0})

        else:

            name, email, mobile = user_data

            print("password present")

            return jsonify({'name': name, 'email': email, 'mobile': mobile,'user':1,'pass':1})

    else:

        return jsonify({'user':0})

@app.route('/fetch_data',methods=['POST'])   
def fetch_data():
    employee_id = request.form['employee_id']

    conn=pyodbc.connect('DRIVER={SQL Server};SERVER=LTVLCL62751\SQLEXPRESS;DATABASE=Sample;')


    cursor = conn.cursor()

    # Retrieve user data from the database based on the entered Employee ID

    cursor.execute("SELECT name, email, mobile,dept ,ishod, isIS, ISps FROM users WHERE employee_id=?", (employee_id,) )

    user_data = cursor.fetchone()
    name,email,mobile,dept,ishod,isIS,ISps=user_data
    

    if user_data:

        name, email, mobile, dept,ishod,isIS,ISps = user_data
        

        return jsonify({'name': name, 'email': email, 'mobile': mobile,'dept':dept,'ishod':ishod,'isIS':isIS,'ISps':ISps})

    else:

        return jsonify({})
    
@app.route('/modifyadminuser/<string:employee_id1>')
def modifyadminuser1(employee_id1):
    if validate_token(session.get('employee_id'), session.get('token')):
        cursor.execute("select * from users where employee_id=?",(employee_id1))
        records=cursor.fetchall()
        employee_id=session.get('employee_id')
        person=findperson(session['employee_id'])
        admin=findadmin(session['employee_id'])
        q,p_count=penapp()
        update_count_cm()
        count1=session.get('count1')
        emps=userStat(employee_id)
        departments = fetch_departments_from_database()
        cursor.execute("select * from admin where employee_id=?",(employee_id))
        records2=cursor.fetchall()
        return render_template('moduser1.html',records2=records2,records=records,departments=departments,person=person,counts=admin,admins=admin,emps=emps,p_count=p_count,q=q,count1=count1)
    else:
        flash('Session expired. Please log in again.', 'error')
        return render_template('moduser1.html',show_expiry=True)
@app.route('/modifyadminuser')
def modifyadminuser():
    person=findperson(session['employee_id'])
    admin=findadmin(session['employee_id'])
    employee_id=session.get('employee_id')
    q,p_count=penapp()
    update_count_cm()
    count1=session.get('count1')
    emps=userStat(employee_id)
    departments = fetch_departments_from_database()
    return render_template('moduser.html',departments=departments,person=person,counts=admin,admins=admin,emps=emps,p_count=p_count,q=q,count1=count1)
@app.route('/.well-known/appspecific/com.chrome.devtools.json')
def devtools_ignore():
    return '', 204  # Return No Content instead of 404

@app.route("/get_policy_data")
def get_policy_data():
    employee_id = request.args.get("employee_id")
    policy = request.args.get("policy")

    if not employee_id or not policy:
        return jsonify({"success": False, "error": "Missing parameters"})

    cursor.execute("SELECT * FROM policy_master WHERE employee_id = ? AND policy = ?", (employee_id, policy))
    row = cursor.fetchone()

    if row:
        level_number = row[4]           # level_number
        level1_number = row[11]         # level1_number

        levels = {}
        for i in range(1, 5): 
            val = row[5 + i]
            if val:
                # levels[f"level{i+1}"] = get_user_mergeddata(val)
                levels[i] = get_user_mergeddata(val)
        sublevels = {}
        # sublevels[f"sublevel1_1"] = get_user_mergeddata(row[5])
        sublevels[0] = get_user_mergeddata(row[5])
        for i in range(1, 7): 
            val = row[11 + i]
            if val:
                # sublevels[f"sublevel1_{i}"] = get_user_mergeddata(val)
                sublevels[i] = get_user_mergeddata(val)
        
        return jsonify({
            "success": True,
            "level_number": level_number,
            "level1_number": level1_number,
            "levels": levels,
            "sublevels": sublevels
        })
    else:
        return jsonify({"success": False, "error": "Policy not found"})


@app.route('/fetch_hod_data3', methods=['POST'])
def fetch_hod_data3():
 
   
    conn=pyodbc.connect('DRIVER={SQL Server};SERVER=LTVLCL62751\SQLEXPRESS;DATABASE=Sample;')
 
    cursor = conn.cursor()
   
    cursor.execute("SELECT name FROM users WHERE status='Active'")
    data=[row[0] for row in cursor.fetchall()]
    
    cursor.execute("select name from users_external where status='Active'")
    data2=[row[0] for row in cursor.fetchall()]
   
    data.extend(data2)
    employee_id=session.get('employee_id')
    cursor.execute("select name,dept,employee_id from users where status='Active' and employee_id <> ?",(employee_id))
    data = ['^'.join([str(row[0] or ''), str(row[1] or ''), str(row[2] or '')]) for row in cursor.fetchall()]
    
    cursor.execute("select name,category,external_id from users_external where status = 'Active'")
    external_users = ['^'.join([str(row[0] or ''), str(row[1] or ''), str(row[2] or '')]) for row in cursor.fetchall()]
    data.extend(external_users)
    return jsonify(data)


@app.route('/fetch_hod_data', methods=['POST'])
def fetch_hod_data():
    dept = session.get('dept')
    employee_id = request.form['emp']
    
    conn=pyodbc.connect('DRIVER={SQL Server};SERVER=LTVLCL62751\SQLEXPRESS;DATABASE=Sample;')

    cursor = conn.cursor()
    
    cursor.execute("select ishod, isIS, ISps from users where employee_id=?", (employee_id,))
    user_data = cursor.fetchone()
    print("User Data:", user_data)
    if user_data:
        isHOD, isIS, ISps = user_data
        
        level_data = {}
        
        if isHOD!="yes" and isIS!="yes":
            cursor.execute('select name from users where employee_id=?', (ISps,))
            option1 = [row[0] for row in cursor.fetchall()]
            cursor.execute('select name from users where isHOD=? and dept=?',('yes',dept))
            option2 = [row[0] for row in cursor.fetchall()]
            level_data['Level1']= option1+option2
            print("Level1 Data:", level_data['Level1'])


            cursor.execute('select name from users where isHOD=? and dept=?', ('yes', dept))
            option3 = [row[0] for row in cursor.fetchall()]
            cursor.execute('select name from users where isHOD=? and dept!=?', ('yes', dept))
            option4 = [row[0] for row in cursor.fetchall()]
            level_data['Level2']= option3+option4

            cursor.execute('select name from users where isHOD=? and dept!=?', ('yes', dept))
            level_data['Level3'] = [row[0] for row in cursor.fetchall()]
            
            cursor.execute('select name from users where isHOD=? and dept!=?', ('yes', dept))
            level_data['Level4'] = [row[0] for row in cursor.fetchall()]
            
            cursor.execute('select name from users where isHOD=? and dept!=?', ('yes', dept))
            level_data['Level5'] = [row[0] for row in cursor.fetchall()]
        elif isHOD!="yes" and isIS!="no":
            cursor.execute('select name from users where isHOD=? and dept=?', ('yes', dept))
            level_data['Level1'] = [row[0] for row in cursor.fetchall()]
            
            cursor.execute('select name from users where isHOD=? and dept!=?', ('yes', dept))
            level_data['Level2'] = [row[0] for row in cursor.fetchall()]
            
            cursor.execute('select name from users where isHOD=? and dept!=?', ('yes', dept))
            level_data['Level3'] = [row[0] for row in cursor.fetchall()]
            
            cursor.execute('select name from users where isHOD=? and dept!=?', ('yes', dept))
            level_data['Level4'] = [row[0] for row in cursor.fetchall()]
            
            cursor.execute('select name from users where isHOD=? and dept!=?', ('yes', dept))
            level_data['Level5'] = [row[0] for row in cursor.fetchall()]
        else:
            cursor.execute('select name from users where ishod=? and dept!=?', ('yes', dept))
            
            level_data['Level1'] = [row[0] for row in cursor.fetchall()]
            
            cursor.execute('select name from users where ishod=? and dept!=?', ('yes', dept))
            level_data['Level2'] = [row[0] for row in cursor.fetchall()]
            
            cursor.execute('select name from users where ishod=? and dept!=?', ('yes', dept))
            level_data['Level3'] = [row[0] for row in cursor.fetchall()]
            
            cursor.execute('select name from users where ishod=? and dept!=?', ('yes', dept))
            level_data['Level4'] = [row[0] for row in cursor.fetchall()]
            
            cursor.execute('select name from users where ishod=? and dept!=?', ('yes', dept))
            level_data['Level5'] = [row[0] for row in cursor.fetchall()]
        
        return jsonify(level_data)
    
@app.route('/fetch_hod_data1', methods=['POST'])
def fetch_hod_data1():
    category=session.get('category')
    
    conn=pyodbc.connect('DRIVER={SQL Server};SERVER=LTVLCL62751\SQLEXPRESS;DATABASE=Sample;')

    cursor = conn.cursor()

    cursor.execute("select employee_id, dept from category_master where category=?", (category,))
    q=cursor.fetchone()
    employee_id= q[0]
    dept= q[1]
    
    cursor.execute("select isHOD, isIS, ISps from users where employee_id=?", (employee_id,))
    user_data = cursor.fetchone()
    print("User Data:", user_data)
    if user_data:
        isHOD, isIS, ISps = user_data
        
        level_data = {}
        
        if isHOD!="yes" and isIS!="yes":
            cursor.execute('select name from users where employee_id=?', (ISps,))
            option1 = [row[0] for row in cursor.fetchall()]
            cursor.execute('select name from users where isHOD=? and dept=?',('yes',dept))
            option2 = [row[0] for row in cursor.fetchall()]
            level_data['Level1']= option1+option2
            print("Level1 Data:", level_data['Level1'])


            cursor.execute('select name from users where isHOD=? and dept=?', ('yes', dept))
            option3 = [row[0] for row in cursor.fetchall()]
            cursor.execute('select name from users where isHOD=? and dept!=?', ('yes', dept))
            option4 = [row[0] for row in cursor.fetchall()]
            level_data['Level2']= option3+option4

            cursor.execute('select name from users where isHOD=? and dept!=?', ('yes', dept))
            level_data['Level3'] = [row[0] for row in cursor.fetchall()]
            
            cursor.execute('select name from users where isHOD=? and dept!=?', ('yes', dept))
            level_data['Level4'] = [row[0] for row in cursor.fetchall()]
            
            cursor.execute('select name from users where isHOD=? and dept!=?', ('yes', dept))
            level_data['Level5'] = [row[0] for row in cursor.fetchall()]
        elif isHOD!="yes" and isIS!="no":
            cursor.execute('select name from users where isHOD=? and dept=?', ('yes', dept))
            level_data['Level1'] = [row[0] for row in cursor.fetchall()]
            
            cursor.execute('select name from users where isHOD=? and dept!=?', ('yes', dept))
            level_data['Level2'] = [row[0] for row in cursor.fetchall()]
            
            cursor.execute('select name from users where isHOD=? and dept!=?', ('yes', dept))
            level_data['Level3'] = [row[0] for row in cursor.fetchall()]
            
            cursor.execute('select name from users where isHOD=? and dept!=?', ('yes', dept))
            level_data['Level4'] = [row[0] for row in cursor.fetchall()]
            
            cursor.execute('select name from users where isHOD=? and dept!=?', ('yes', dept))
            level_data['Level5'] = [row[0] for row in cursor.fetchall()]
        else:
            cursor.execute('select name from users where isHOD=? and dept!=?', ('yes', dept))
            level_data['Level1'] = [row[0] for row in cursor.fetchall()]
            
            cursor.execute('select name from users where isHOD=? and dept!=?', ('yes', dept))
            level_data['Level2'] = [row[0] for row in cursor.fetchall()]
            
            cursor.execute('select name from users where isHOD=? and dept!=?', ('yes', dept))
            level_data['Level3'] = [row[0] for row in cursor.fetchall()]
            
            cursor.execute('select name from users where isHOD=? and dept!=?', ('yes', dept))
            level_data['Level4'] = [row[0] for row in cursor.fetchall()]
            
            cursor.execute('select name from users where isHOD=? and dept!=?', ('yes', dept))
            level_data['Level5'] = [row[0] for row in cursor.fetchall()]
        
        return jsonify(level_data)
    
@app.route('/fetch_hod_data2', methods=['POST'])
def fetch_hod_data2():
    policy=session.get('policy')
    
    conn=pyodbc.connect('DRIVER={SQL Server};SERVER=LTVLCL62751\SQLEXPRESS;DATABASE=Sample;')

    cursor = conn.cursor()

    cursor.execute("select employee_id, dept from policy_master where policy=?", (policy,))
    q=cursor.fetchone()
    employee_id= q[0]
    dept= q[1]
    
    cursor.execute("select isHOD, isIS, ISps from users where employee_id=?", (employee_id,))
    user_data = cursor.fetchone()
    print("User Data:", user_data)
    if user_data:
        isHOD, isIS, ISps = user_data
        
        level_data = {}
        
        if isHOD!="yes" and isIS!="yes":
            cursor.execute('select name from users where employee_id=?', (ISps,))
            option1 = [row[0] for row in cursor.fetchall()]
            cursor.execute('select name from users where isHOD=? and dept=?',('yes',dept))
            option2 = [row[0] for row in cursor.fetchall()]
            level_data['Level1']= option1+option2
            print("Level1 Data:", level_data['Level1'])


            cursor.execute('select name from users where isHOD=? and dept=?', ('yes', dept))
            option3 = [row[0] for row in cursor.fetchall()]
            cursor.execute('select name from users where isHOD=? and dept!=?', ('yes', dept))
            option4 = [row[0] for row in cursor.fetchall()]
            level_data['Level2']= option3+option4

            cursor.execute('select name from users where isHOD=? and dept!=?', ('yes', dept))
            level_data['Level3'] = [row[0] for row in cursor.fetchall()]
            
            cursor.execute('select name from users where isHOD=? and dept!=?', ('yes', dept))
            level_data['Level4'] = [row[0] for row in cursor.fetchall()]
            
            cursor.execute('select name from users where isHOD=? and dept!=?', ('yes', dept))
            level_data['Level5'] = [row[0] for row in cursor.fetchall()]
        elif isHOD!="yes" and isIS!="no":
            cursor.execute('select name from users where isHOD=? and dept=?', ('yes', dept))
            level_data['Level1'] = [row[0] for row in cursor.fetchall()]
            
            cursor.execute('select name from users where isHOD=? and dept!=?', ('yes', dept))
            level_data['Level2'] = [row[0] for row in cursor.fetchall()]
            
            cursor.execute('select name from users where isHOD=? and dept!=?', ('yes', dept))
            level_data['Level3'] = [row[0] for row in cursor.fetchall()]
            
            cursor.execute('select name from users where isHOD=? and dept!=?', ('yes', dept))
            level_data['Level4'] = [row[0] for row in cursor.fetchall()]
            
            cursor.execute('select name from users where isHOD=? and dept!=?', ('yes', dept))
            level_data['Level5'] = [row[0] for row in cursor.fetchall()]
        else:
            cursor.execute('select name from users where isHOD=? and dept!=?', ('yes', dept))
            level_data['Level1'] = [row[0] for row in cursor.fetchall()]
            
            cursor.execute('select name from users where isHOD=? and dept!=?', ('yes', dept))
            level_data['Level2'] = [row[0] for row in cursor.fetchall()]
            
            cursor.execute('select name from users where isHOD=? and dept!=?', ('yes', dept))
            level_data['Level3'] = [row[0] for row in cursor.fetchall()]
            
            cursor.execute('select name from users where isHOD=? and dept!=?', ('yes', dept))
            level_data['Level4'] = [row[0] for row in cursor.fetchall()]
            
            cursor.execute('select name from users where isHOD=? and dept!=?', ('yes', dept))
            level_data['Level5'] = [row[0] for row in cursor.fetchall()]
        
        return jsonify(level_data)

@app.route('/active/<string:employee_id>')
def active(employee_id):
    if validate_token(session.get('employee_id'), session.get('token')):
        cursor.execute("select name from users where employee_id=?",(employee_id))
        name=cursor.fetchone()[0]
        now = datetime.now()
        dt_string = now.strftime("%d/%m/%Y,%H:%M:%S")
        cursor.execute("insert into employee_log(employee_id,name,date,status) values(?,?,?,?)",(employee_id,name,dt_string,'Active'))
        cursor.execute("update users set status=? where employee_id=?",('Active',employee_id))
        conn.commit()
        return redirect(url_for('modiuser'))
    else:
        flash('Session expired. Please log in again.', 'error')
        return render_template("login.html", show_expiry=True)
@app.route('/inactive/<string:employee_id>')
def inactive(employee_id):

    if validate_token(session.get('employee_id'), session.get('token')):
        cursor.execute("select name from users where employee_id=?",(employee_id))
        name=cursor.fetchone()[0]
        now = datetime.now()
        dt_string = now.strftime("%d/%m/%Y,%H:%M:%S")
        cursor.execute("insert into employee_log(employee_id,name,date,status) values(?,?,?,?)",(employee_id,name,dt_string,'Inactive'))
        cursor.execute("update users set status=? where employee_id=?",('Inactive',employee_id))
        conn.commit()
        return redirect(url_for('modiuser'))
    else:
        flash('Session expired. Please log in again.', 'error')
        return render_template("login.html", show_expiry=True)
@app.route('/resend_otp', methods=['POST'])
def resend_otp():
    new_otp = str(random.randint(1000, 9999))
    session['otp'] = new_otp
    email = session.get('email')  # Retrieve email from JSON payload
    send_otp_email(email, new_otp)
    return 'OTP resent successfully', 200
def id_exists_in_db(id_to_check):
    # Assuming you're using SQLite; replace with your actual DB connection and query
    cursor.execute("select count(1) from users_external where external_id=?",(id_to_check))
    exists = cursor.fetchone()[0]
    return exists > 0
def get_user_info(employee_id):
    if not employee_id:
        return ""  # Empty string for missing IDs
    
    # First, check in the internal users table
    cursor.execute("SELECT name, dept FROM users WHERE employee_id=?", (employee_id,))
    result = cursor.fetchone()

    if result:
        name, dept = result
        return f"{name}({dept})"
    else:
        # If not found, check in the external users table
        cursor.execute("SELECT name, category FROM users_external WHERE external_id=?", (employee_id,))
        result = cursor.fetchone()

        if result:
            name, category = result
            return f"{name}({category})"
        else:
            return ""  # Empty string if not found in either table
def get_user_mergeddata(employee_id):
    if not employee_id:
        return ""
    
    # Query the users table
    cursor.execute("SELECT name, COALESCE(dept, '') FROM users WHERE employee_id=?", (employee_id,))
    result = cursor.fetchone()

    if result:
        name, dept = result
        return f"{name}^{dept}^{employee_id}"
    else:
        # If not found, check in the external users table
        cursor.execute("SELECT name, COALESCE(category, '') FROM users_external WHERE external_id=?", (employee_id,))
        result = cursor.fetchone()

        if result:
            name, category = result
            return f"{name}^{category}^{employee_id}"
        else:
            return ""  # Empty string if not found in either table
def generate_unique_id_external():
    # Define the character set: digits and uppercase letters
    char_set = string.ascii_uppercase + string.digits
    
    while True:
        # Generate a random 4-character alphanumeric ID
        new_id = ''.join(random.choices(char_set, k=4))
        
        # Check if this ID already exists in the database
        if not id_exists_in_db(new_id):
            session['external_id']=new_id
            return new_id
@app.route('/verify_otp1', methods=['POST'])
def verify_otp1():
    error_message=None
    user_otp = request.form['otp']
    stored_otp = session.get('otp')
    conn=pyodbc.connect('DRIVER={SQL Server};SERVER=LTVLCL62751\SQLEXPRESS;DATABASE=Sample;')
 
    cursor = conn.cursor()
 
    if user_otp == stored_otp:
        # OTP is correct, proceed with user registration
 
        name = request.form['name']
        password = request.form['password']
        category=request.form['category']
        mobile=request.form['mobile']
        email=request.form['email']
        hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
 
        external_id=generate_unique_id_external()
        cursor.execute("insert into users_external(external_id,category,name,email,mobile,password) values(?,?,?,?,?,?)", (external_id,category,name,email,mobile,hashed_password))
        cursor.execute("update users_external set status=? where email=?",('Active',email))
        now = datetime.now()
        dt_string = now.strftime("%d/%m/%Y,%H:%M:%S")
        cursor.execute("insert into others_log(email,name,category,date,status) values(?,?,?,?,?)",(email,name,category,dt_string,'Active'))
        conn.commit()
        conn.close()
 
        return render_template("otp_verification1.html", show_popup=True, name=name, email=request.form['email'], category=request.form['category'], password=password, mobile=request.form['mobile'])
    else:
        # Incorrect OTP, show an error message
        error_message = "Invalid OTP. Please try again."
        return render_template("otp_verification1.html", error_message=error_message)   
@app.route('/verify_otp', methods=['POST'])
def verify_otp():
    error_message=None
    user_otp = request.form['otp']
    stored_otp = session.get('otp')
    conn=pyodbc.connect('DRIVER={SQL Server};SERVER=LTVLCL62751\SQLEXPRESS;DATABASE=Sample;')
 
    cursor = conn.cursor()
 
    if user_otp == stored_otp:
        # OTP is correct, proceed with user registration
 
        employee_id = request.form['employee_id']
        password = request.form['password']
        hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
        cursor.execute("select name from users where employee_id=?",(employee_id))
        name=cursor.fetchone()[0]
        cursor.execute("UPDATE users SET password=? WHERE employee_id=?", (hashed_password, employee_id))
        cursor.execute("update users set status=? where employee_id=?",('Active',employee_id))
        now = datetime.now()
        dt_string = now.strftime("%d/%m/%Y,%H:%M:%S")
        cursor.execute("insert into employee_log(employee_id,name,date,status) values(?,?,?,?)",(employee_id,name,dt_string,'Active'))
        conn.commit()
        conn.close()
 
        return render_template("otp_verification.html", show_popup=True, name=name, email=request.form['email'], employee_id=employee_id, password=password, mobile=request.form['mobile'])
    else:
        # Incorrect OTP, show an error message
        error_message = "Invalid OTP. Please try again."
        return render_template("otp_verification.html", error_message=error_message)

@app.route('/otp_match')
def otp_match():
    return render_template('/login.html')
@app.route('/otp_match1')
def otp_match1():
    cursor.execute("SELECT category FROM category_external")
    #categories = cursor.fetchall()
    categories=[row[0] for row in cursor.fetchall()]
    return render_template('/Others.html',active_form='login',categories=categories)
def is_strong_password(password):
    # Implement password strength criteria (e.g., length, uppercase, lowercase, digits)
    return bool(re.match(r'^(?=.*[a-z])(?=.*[A-Z])(?=.*\d).{8,}$', password))


#if __name__ == '__main__':
#    app.run(host='10.9.142.153',port=5001)

if __name__ == '__main__':
    app.run(debug=True)
    # app.run(host='devdas.lntvalves.com', port=443, ssl_context=('D:/SSL/Certificate.crt', 'D:/SSL/Private Key.key'))
    