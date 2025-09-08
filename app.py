from flask import Flask,render_template,request,Response
import pymysql
from otp_validation import otp
#--------------------- DATABASE SETUP ---------------------------------------------------------------
db_config = {
    "host":"localhost",
    "user":"root",
    "password":"DBpassword@1234",
    "database":"ECOMMERCE" # DATABASE NAME IS ECOMMERCE 
}
#-----------------------------------------------------------------------------------------------------
#-------------- SETTING ROUTES TO  DIFFERENT INDIVIDUAL HTML FILES ----------------------------------------

app=Flask(__name__)
@app.route("/")
def indexpage():
    return render_template("index.html",)

@app.route("/userhome/<username>")
def USERHOMEpage(username):
    return render_template("USER_HOME.html",username=username)

@app.route("/latest_releases")
def latestreleasepage():
    return render_template("Latest_Releases.html")

@app.route("/accessories")
def accesoriespage():
    return render_template("accessories.html")

@app.route("/offers")
def offerspage():
    return render_template("offers.html")

@app.route("/contact")
def contactpage():
    return render_template("contact.html")

@app.route("/login")
def loginpage():
    return render_template("login.html")

@app.route("/signup")
def SignUppage():
    return render_template("signup.html")

@app.route("/addtocart")
def addtocartpage():
    return render_template("addtocart.html")

@app.route("/forgotloginenter")
def forgotloginenter():
    return render_template("forgotlogin.html")

@app.route("/user_latest_releases/<username>")
def user_latest(username):
    return render_template("USER_LATEST_RELEASES.html",username=username)

@app.route("/user_accessories/<username>")
def accerories_user(username):
    return render_template("USER_ACCESSORIES.html",username=username)
@app.route("/user_offers/<username>")
def user_offers(username):
    return render_template("USER_OFFERS.html",username=username)
@app.route("/user_contact/<username>")
def user_contact(username):
    return render_template("USER_CONTACT.html",username=username)

#--------------------------------------------------------------------------------------------------------------------

#---------------------- SIGNUP PAGE VALIDATION ---------------------------------------------------------------------- 

#----------------------> SEND OTP TO THE USER ENTERED EMAIL ID
@app.route("/send-otp",methods=["POST","GET"])
def sendotp():
    email=request.form["email"]
    print(email)
    global server_otp
    server_otp=otp(email)
    return render_template("/signup.html",msg=f"OTP SENT TO {email}",email=email)

@app.route("/signupverify",methods=["POST","GET"])
def signupverify():
    username=request.form["username"]
    pic=request.form["profile_pic"]
    name=request.form["name"]
    email=request.form["email"]
    mobile=request.form["mobile"]
    user_otp=request.form["otp"]
    pwd=request.form["password"]
    cpwd=request.form["cpassword"]
    print("server otp: ",server_otp,type(server_otp))
    print("user otp:",user_otp,type(user_otp))
    if pwd!=cpwd:
        return render_template("/signup.html",msg="Password and Confirm Password Should be Same",email=email)

    if server_otp==user_otp:
         #-----------------if server otp = user otp then insert the details in mysql users table
         try:
             #------------ if user exists then it raises a error--------------------
             conn=pymysql.connect(**db_config)
             cursor=conn.cursor()
             query = "INSERT INTO USERS VALUES (%s,%s,%s,%s,%s,%s); "
             cursor.execute(query,(username,name,email,mobile,pwd,pic))
             conn.commit()
             conn.close()
             return render_template("/signup.html",msg="Registered Successfully!!!")
         #------------------------------------------------------------------------------
         except:
              #------------ if user exists then it says to go for login-----------------------
             return render_template("/signup.html",msg="User Already Exists Go of Login")
    else:

        return render_template("/signup.html",msg=f"Invalid! Again OTP SENT TO {email}",email=email)

#--------------------- Login page Data Validation --------------------------------------------
@app.route("/loginvalidation",methods=["POST","GET"])
def loginvalidation():
    loginemail=request.form["loginemail"]
    pwd=request.form["password"]
    conn=pymysql.connect(**db_config)
    cursor=conn.cursor()
    query = "SELECT password,username FROM users where email = %s ;"
    cursor.execute(query,(loginemail))
    data11=cursor.fetchone()
    conn.close()
    print(data11)
    try:
        if data11[0]==pwd:
            return render_template("/USER_HOME.html",username=loginemail)
        else:
            return render_template("/login.html",msg="Invalid Login")
    except:
        return render_template("/login.html",msg="Invalid Login check email")

#--------------------------> FORGOT LOGIN CREDENTIALS 
@app.route("/forgotlogin",methods=["POST","GET"])
def forgotlogin():
    forgot_email=request.form["loginemail"]
    conn=pymysql.connect(**db_config)
    cursor=conn.cursor()
    query = "SELECT email FROM users where email = %s or username = %s ;"
    cursor.execute(query,(forgot_email,forgot_email))
    data=cursor.fetchone()
    print(data)
    conn.close()
    if data is None:
        return render_template("/signup.html",msg="You are not a registered user")
    global forgotserver_otp
    forgotserver_otp=otp(data[0])
    return render_template("/forgotlogin.html",msg=f"OTP SENT TO {forgot_email}",loginemail=data[0])

@app.route("/forgotloginverify",methods=["POST","GET"])
def forgotloginverify():
    forgot_email=request.form["loginemail"]
    pwd=request.form["password"]
    cpwd=request.form["cpassword"]
    userotp=request.form["otp"]
    if forgotserver_otp == userotp:
        if pwd!=cpwd:
            return render_template("/forgotlogin.html",msg1="Password & Confirm Password Should be Same")
        conn=pymysql.connect(**db_config)
        cursor=conn.cursor()
        query = "UPDATE USERS SET PASSWORD = %s where email=%s; "
        cursor.execute(query,(pwd,forgot_email))
        conn.commit()
        conn.close()
        return render_template("/forgotlogin.html",msg1="OTP is Valid Please Welcome Dear User")
    return render_template("/forgotlogin.html",msg1=f"OTP invalid",loginemail=forgot_email)

#----------- ADD TO CART WINDOW ------------------------------------------------------------------
@app.route("/addtocartitems",methods=["POST","GET"])
def addtocartitems():
    username=request.form["username"]
    item=request.form["item"]
    image=request.form["image"]
    price=request.form["price"]
    print(username)
    print(item)
    print(image)
    print(price)
    conn=pymysql.connect(**db_config)
    cursor=conn.cursor()
    query = "SELECT ITEM FROM ORDERS WHERE USERNAME = %s AND ITEM = %s;"
    cursor.execute(query,(username,item))
    data=cursor.fetchone()
    print(data)
    conn.close()
    if data is None:
        conn=pymysql.connect(**db_config)
        cursor=conn.cursor()
        query = "INSERT INTO ORDERS(USERNAME,ITEM,IMAGE,PRICE) VALUES (%s,%s,%s,%s); "
        cursor.execute(query,(username,item,image,price))
        conn.commit()
        conn.close()
        return render_template("USER_HOME.html",username=username)
    else:
        conn=pymysql.connect(**db_config)
        cursor=conn.cursor()
        query = "UPDATE ORDERS set QUANTITY = QUANTITY+1  WHERE USERNAME = %s AND ITEM = %s; "
        cursor.execute(query,(username,item))
        conn.commit()
        conn.close()

    return render_template("USER_HOME.html",username=username)

@app.route("/fetchItemsToCart/<username>",methods=["POST","GET"])
def fetchcartitems(username):
    conn=pymysql.connect(**db_config)
    cursor=conn.cursor()
    query = "SELECT *  FROM ORDERS WHERE USERNAME = %s ;"
    cursor.execute(query,(username))
    data=cursor.fetchall()
    print(username)
    print(data)
    conn.close()
    if len(data)!=0:
        return render_template("addtocart.html",items=data,username=username)
    else:
        return "<script>alert('no items in cart')</script>"
    


@app.route("/profilefetch/<username>")
def profilefetch(username):
    conn=pymysql.connect(**db_config)
    cursor=conn.cursor()
    query="SELECT * FROM USERS WHERE email = %s;"
    cursor.execute(query,(username))
    data=cursor.fetchone()
    conn.close()
    print(data)
    return render_template("/profile.html",username=username,fullname=data[1],email=data[2],mobile=data[3])

#------------------- DELETE ITEMS FROM THE CART -----------------------------------------
@app.route("/deleteitems/<username>",methods=["POST","GET"])
def deleteitems(username):
    item=request.form["item"]
    conn=pymysql.connect(**db_config)
    cursor=conn.cursor()
    query = "DELETE FROM ORDERS WHERE USERNAME = %s AND ITEM = %s; "
    cursor.execute(query,(username,item))
    conn.commit()
    conn.close()
    conn=pymysql.connect(**db_config)
    cursor=conn.cursor()
    query="SELECT * FROM ORDERS WHERE USERNAME = %s;"
    cursor.execute(query,(username))
    data=cursor.fetchall()
    conn.close()
    print(data)
    return render_template("addtocart.html",items=data,username=username)

#----------------- PAYMENT SUCCESS THEN DATA IS STORED IN USER PURCHASED HISTORY ----------------------------------------------------------------
@app.route("/success",methods=["POST","GET"])
def success():
    username=request.form["username"]
    conn=pymysql.connect(**db_config)
    cursor=conn.cursor()
    query="INSERT INTO PURCHASED(USERNAME,PRODUCT_ID,PRODUCT_NAME,PRODUCT_PRICE,QUANTITY) SELECT USERNAME,ORDER_ID,ITEM,PRICE,QUANTITY FROM ORDERS;"
    cursor.execute(query,)
    conn.commit()
    conn.close()
    

    conn=pymysql.connect(**db_config)
    cursor=conn.cursor()
    query="DELETE FROM ORDERS WHERE USERNAME = %s;"
    cursor.execute(query,(username))
    conn.commit()
    conn.close()
    return render_template("USER_HOME.html",username=username)

#------------------ FAILURE OF PAYMENT ------------------------------------------------------------------------------------------------------------------------

@app.route("/failure",methods=["POST","GET"])
def failure():
    username=request.form["username"]
    conn=pymysql.connect(**db_config)
    cursor=conn.cursor()
    query="SELECT * FROM ORDERS WHERE USERNAME = %s;"
    cursor.execute(query,(username))
    data=cursor.fetchall()
    conn.close()
    
    if len(data) == 0:
        return render_template("USER_HOME.html",username=username,msg="noproduct")
    else:
        return render_template("addtocart.html",items=data,username=username)
@app.route("/success1",methods=["POST","GET"])
def success1():
    username=request.form["username"]
    productname=request.form["productname"]
    productid=request.form["productid"]
    price=request.form["price"]
    print(username)
    print(productname)
    print(productid)
    print(price)


    username=request.form["username"]
    conn=pymysql.connect(**db_config)
    cursor=conn.cursor()
    query="INSERT INTO PURCHASED(USERNAME,PRODUCT_ID,PRODUCT_NAME,PRODUCT_PRICE,QUANTITY) VALUES(%s,%s,%s,%s,%s);"
    cursor.execute(query,(username,productid,productname,price,1))
    conn.commit()
    conn.close()

    return render_template("USER_HOME.html",username=username)
                 
                         
    
app.run()