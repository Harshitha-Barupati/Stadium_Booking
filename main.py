import datetime
import hashlib

from bson import ObjectId
from flask import Flask, render_template, request, session, redirect, flash
import pymongo

WEEK_DAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']

my_client = pymongo.MongoClient('mongodb://localhost:27017')
my_database = my_client["Stadium_Ticket_New"]
admin_collection = my_database['admin']
game_host_collection = my_database['game_hosts']
booking_collection = my_database['bookings']
stadium_collection = my_database['stadiums']
customer_collection = my_database['customers']
team_collection = my_database['teams']
game_schedule_collection = my_database['game_schedules']
payments_collection = my_database['payments']

import os

APP_ROOT = os.path.dirname(os.path.abspath(__file__))
APP_ROOT = APP_ROOT + "/static/picture"

app = Flask(__name__)
app.secret_key = "Course_Enrolment"

query = {}
count = admin_collection.count_documents(query)
if count == 0:
    query = {"username":"admin", "password":"admin"}
    admin_collection.insert_one(query)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/admin_login")
def admin_login():
    return render_template("admin_login.html")


@app.route("/admin_login_action",methods=['post'])
def admin_login_action():
    username = request.form.get("username")
    password = request.form.get("password")
    if username == 'admin' and password == 'admin':
        session['role'] = 'admin'
        return render_template("admin_home.html", username=username)
    else:
        return render_template("msg.html", msg='Invalid Login Details',color='text-danger')


@app.route("/admin_home")
def admin_home():
    return render_template("admin_home.html")


@app.route("/logout")
def logout():
    return render_template("index.html")


@app.route("/customer_login")
def customer_login():
    return render_template("customer_login.html")


@app.route("/customer_login_action", methods=['post'])
def customer_login_action():
    email = request.form.get("email")
    password = request.form.get("password")
    myquery = {"email": email, "password": password}
    total_count = customer_collection.count_documents(myquery)
    if total_count > 0:
        results = customer_collection.find(myquery)
        for result in results:
            session['customer_id'] = str(result['_id'])
            session['role'] = 'customer'
            return redirect("/customer_home")

    else:
        return render_template("msg.html", msg="Invalid login details", color='text-danger')


@app.route("/customer_reg")
def customer_reg():
    customer = customer_collection.find({})
    return render_template("customer_reg.html", customer=customer)


@app.route("/customer_reg_action", methods=['post'])
def customer_reg_action():
    customer_id = request.form.get('customer_id')
    first_name = request.form.get("first_name")
    last_name = request.form.get("last_name")
    email = request.form.get("email")
    phone = request.form.get("phone")
    zipcode = request.form.get("zipcode")
    dob = request.form.get("dob")
    city = request.form.get("city")
    state = request.form.get("state")
    address = request.form.get("address")
    password = request.form.get("password")
    password2 = request.form.get("password2")
    # if password != password2:
    #     flash("Confirm password and New Password Not Matched")
    #     return render_template("msg.html", msg="confirm password must be same")
    if customer_id == None or customer_id == "":
        total_count = customer_collection.count_documents({'$or': [{"email": email}, {"phone": phone}]})
        if total_count > 0:
            return render_template("msg.html", msg='Details Already exists', color='text-danger')
        else:
            query = ({"first_name": first_name, "last_name": last_name, "state": state,
                      "zipcode": zipcode, "address": address,dob:"dob", "city": city, "email": email, "phone": phone,
                      "password": password})
            customer_collection.insert_one(query)
            return render_template('msg.html', msg='Customer Registered Successfully', color='text-success')


@app.route("/customer_home")
def customer_home():
    customer_id = session['customer_id']
    query = {"_id": ObjectId(customer_id)}
    customer = customer_collection.find_one(query)
    return render_template("customer_home.html", customer=customer)


@app.route("/game_host_login")
def game_host_login():
    return render_template("game_host_login.html")


@app.route("/game_host_login_action", methods=['post'])
def game_host_login_action():
    email = request.form.get("email")
    password = request.form.get("password")
    query = {"email": email, "password": password}
    count = game_host_collection.count_documents(query)
    if count > 0:
        game_host = game_host_collection.find_one(query)
        if game_host["status"] == 'Not Verified':
            return render_template("msg.html", msg="Your Account Not Verified")
        else:
            session['game_host_id'] = str(game_host["_id"])
            session['role'] = 'game_host'
            return redirect("/game_host_home")
    else:
        return render_template("msg.html", msg="Invalid login details", color='text-danger')


@app.route("/game_host_reg")
def game_host_reg():
    game_host = game_host_collection.find({})
    return render_template("game_host_reg.html", game_host=game_host)


@app.route("/game_host_reg_action", methods=['post'])
def game_host_reg_action():
    game_host_id = request.form.get('game_host_id')
    first_name = request.form.get("first_name")
    last_name = request.form.get("last_name")
    email = request.form.get("email")
    phone = request.form.get("phone")
    zipcode = request.form.get("zipcode")
    city = request.form.get("city")
    state = request.form.get("state")
    address = request.form.get("address")
    password = request.form.get("password")
    # status = request.form.get("status")
    # password2 = request.form.get("password2")
    # if password != password2:
    #     flash("Confirm password and New Password Not Matched")
    #     return render_template("msg.html", msg="confirm password must be same")
    if game_host_id == None or game_host_id == "":
        total_count = game_host_collection.count_documents({'$or': [{"email": email}, {"phone": phone}]})
        if total_count > 0:
            return render_template("msg.html", msg='Details Already exists', color='text-danger')
        else:
            query = ({"first_name": first_name, "last_name": last_name, "state": state,
                      "zipcode": zipcode, "address": address, "city": city, "email": email, "phone": phone,
                      "password": password,"status": "Not Verified"})
            game_host_collection.insert_one(query)
            return render_template('msg.html', msg='The Game Host Registered Successfully', color='text-success')


@app.route("/game_host_home")
def game_host_home():
    game_host_id = session['game_host_id']
    query = {"_id": ObjectId(game_host_id)}
    game_host = game_host_collection.find_one(query)
    return render_template("game_host_home.html", game_host=game_host)


@app.route("/view_game_hosts")
def view_game_hosts():
    game_hosts = game_host_collection.find()
    game_hosts = list(game_hosts)
    return render_template("view_game_hosts.html",game_hosts=game_hosts)


@app.route("/verify_game_host")
def verify_game_host():
    game_host_id = request.args.get("game_host_id")
    query1 = {"_id": ObjectId(game_host_id)}
    query2 ={"$set": {"status": "Verified"}}
    game_host_collection.update_one(query1,query2)
    return redirect("/view_game_hosts")


@app.route("/not_verify_game_host")
def not_verify_game_host():
    game_host_id = request.args.get("game_host_id")
    query1 = {"_id": ObjectId(game_host_id)}
    query2 ={"$set": {"status": "Not Verified"}}
    game_host_collection.update_one(query1,query2)
    return redirect("/view_game_hosts")


@app.route("/toggle_game_host_status")
def toggle_game_host_status():
    game_host_id = request.args.get("game_host_id")
    new_status = request.args.get("status")
    query = {"_id": ObjectId(game_host_id)}
    update = {"$set": {"status": new_status}}
    game_host_collection.update_one(query, update)
    return redirect("/view_game_hosts")


@app.route("/add_stadiums")
def add_stadiums():
    stadiums = stadium_collection.find()
    stadiums = list(stadiums)

    return render_template("add_stadiums.html",stadiums=stadiums)


@app.route("/add_stadium")
def add_stadium():
    return render_template("add_stadium.html")

@app.route("/add_stadiums_action",methods=['post'])
def add_stadiums_action():
    stadium_name = request.form.get("stadium_name")
    location = request.form.get("location")
    established = request.form.get("established")
    orchestra = request.form.get("orchestra")
    balcony = request.form.get("balcony")
    mezzanine = request.form.get("mezzanine")
    capacity = request.form.get("capacity")
    query = {"stadium_name": stadium_name}
    count = stadium_collection.count_documents(query)
    if count > 0:
        return render_template("msg.html", msg='Stadium Already Exists', color='text-danger')

    query = {
        "stadium_name": stadium_name,
        "location":location,
        "established": established,
        "orchestra": orchestra,
        "balcony": balcony,
        "mezzanine": mezzanine,
        "capacity": capacity
    }
    stadium_collection.insert_one(query)
    return redirect("/add_stadiums")


@app.route("/teams")
def teams():
    teams = team_collection.find()
    teams = list(teams)
    return render_template("teams.html",teams=teams)


@app.route("/add_team")
def add_team():
    return render_template("add_team.html")


@app.route("/team_action", methods=['post'])
def team_action():
    team_name = request.form.get("team_name")
    no_of_players = request.form.get("no_of_players")
    query = {"team_name": team_name}
    count = team_collection.count_documents(query)
    if count > 0:
        return render_template("msg.html", msg='Team Already Exists', color='text-danger')
    query = {"team_name":team_name,"no_of_players":no_of_players}
    team_collection.insert_one(query)
    return redirect("/teams")


@app.route("/view_teams")
def view_teams():
    teams = team_collection.find()
    teams = list(teams)
    return render_template("view_teams.html",teams=teams)


@app.route("/add_schedules")
def add_schedules():
    from_date_str = request.args.get("from_date")
    stadium_id = request.args.get("stadium_id")

    # Convert from_date string to date object (or use today's date)
    if from_date_str:
        from_date = datetime.datetime.strptime(from_date_str, "%Y-%m-%d").date()
    else:
        from_date = datetime.date.today()

    # Fetch stadium info
    stadium = stadium_collection.find_one({"_id": ObjectId(stadium_id)})

    # Get logged-in host (if session exists)
    game_host_id = session.get('game_host_id')

    # Fetch only verified game hosts
    game_hosts = game_host_collection.find({"status": 'Verified'})

    # Find already scheduled games on the same date
    scheduled_games = game_schedule_collection.find({"from_date": str(from_date)})
    busy_team_ids = set()

    for game in scheduled_games:
        busy_team_ids.add(ObjectId(game["home_team_id"]))
        busy_team_ids.add(ObjectId(game["away_team_id"]))

    # Fetch only available teams (not already scheduled)
    teams = list(team_collection.find({"_id": {"$nin": list(busy_team_ids)}}))

    return render_template("add_schedule.html",
                           stadium=stadium,
                           teams=teams,
                           stadium_id=stadium_id,
                           game_host_id=game_host_id,
                           game_hosts=game_hosts,
                           from_date=from_date)

@app.route("/add_schedule_action", methods=["POST"])
def add_schedule_action():
    if session['role']=='admin':
        game_host_id = ObjectId(request.form.get("game_host_id"))
        from_date = request.form.get("from_date")
        from_time = request.form.get("from_time")
        to_time = request.form.get("to_time")
        stadium_id = ObjectId(request.form.get("stadium_id"))
        home_team_id = ObjectId(request.form.get("home_team_id"))
        away_team_id = ObjectId(request.form.get("away_team_id"))
        if str(home_team_id) == str(away_team_id):
            return render_template("msg2.html", msg="From and away teams should not be samw")

        # Check for schedule conflicts on the same day and stadium
        conflict = game_schedule_collection.find_one({
            "stadium_id": stadium_id,
            "from_date": from_date,
            "$or": [
                {
                    "$and": [
                        {"from_time": {"$lt": to_time}},
                        {"to_time": {"$gt": from_time}}
                    ]
                }
            ]
        })

        if conflict:
            return render_template("msg2.html", msg="Time conflict with existing schedule!", color="text-success")

        # If no conflict, insert the new schedule
        schedule = {
            "stadium_id": stadium_id,
            "home_team_id": home_team_id,
            "away_team_id": away_team_id,
            "game_name": request.form.get("game_name"),
            "game_host_id": (game_host_id),
            "from_date": from_date,
            "from_time": from_time,
            "to_time": to_time,
            "orchestra_price": int(request.form.get("orchestra_price")),
            "balcony_price": int(request.form.get("balcony_price")),
            "mezzanine_price": int(request.form.get("mezzanine_price")),
            "status": "Published",
            "capacity": int(request.form.get("capacity")),
            "orchestra_seats_available": int(request.form.get("orchestra_seats_available")),
            "balcony_seats_available": int(request.form.get("balcony_seats_available")),
            "mezzanine_seats_available": int(request.form.get("mezzanine_seats_available")),
        }

        game_schedule_collection.insert_one(schedule)

        return render_template("msg2.html", msg="Game Schedule Added Successfully", color="text-success")
    elif session['role']=='game_host':
        game_host_id = session['game_host_id']
        from_date = request.form.get("from_date")
        from_time = request.form.get("from_time")
        to_time = request.form.get("to_time")
        stadium_id = ObjectId(request.form.get("stadium_id"))
        home_team_id = ObjectId(request.form.get("home_team_id"))
        away_team_id = ObjectId(request.form.get("away_team_id"))
        if str(home_team_id) == str(away_team_id):
            return render_template("msg2.html", msg="From and away teams should not be samw")

        # 1. Check for time conflict in same stadium
        time_conflict = game_schedule_collection.find_one({
            "stadium_id": stadium_id,
            "from_date": from_date,
            "$or": [
                {
                    "$and": [
                        {"from_time": {"$lt": to_time}},
                        {"to_time": {"$gt": from_time}}
                    ]
                }
            ]
        })

        if time_conflict:
            return render_template("msg2.html", msg="Time conflict with existing schedule!", color="text-success")

        # 2. Check if either team is already scheduled on the same date
        team_conflict = game_schedule_collection.find_one({
            "from_date": from_date,
            "$or": [
                {"home_team_id": ObjectId(home_team_id)},
                {"away_team_id": ObjectId(home_team_id)},
                {"home_team_id": ObjectId(away_team_id)},
                {"away_team_id": ObjectId(away_team_id)}
            ]
        })

        if team_conflict:
            return render_template("msg2.html", msg="One or both teams already have a game scheduled today.",
                                   color="text-danger")

        # If no conflict, insert the new schedule
        schedule = {
            "stadium_id": stadium_id,
            "home_team_id": home_team_id,
            "away_team_id": away_team_id,
            "game_name": request.form.get("game_name"),
            "game_host_id": ObjectId(game_host_id),
            "from_date": from_date,
            "from_time": from_time,
            "to_time": to_time,
            "orchestra_price": int(request.form.get("orchestra_price")),
            "balcony_price": int(request.form.get("balcony_price")),
            "mezzanine_price": int(request.form.get("mezzanine_price")),
            "status": "Published",
            "capacity": int(request.form.get("capacity")),
            "orchestra_seats_available": int(request.form.get("orchestra_seats_available")),
            "balcony_seats_available": int(request.form.get("balcony_seats_available")),
            "mezzanine_seats_available": int(request.form.get("mezzanine_seats_available")),
        }

        game_schedule_collection.insert_one(schedule)

        return render_template("msg2.html", msg="Game Schedule Added Successfully", color="text-success")


@app.route("/view_schedule")
def view_schedule():
    query = {}
    stadium_id = request.args.get("stadium_id")
    if session['role']=='admin':
        query = {"stadium_id":ObjectId(stadium_id)}
    elif session['role']=="game_host":
        query = {"stadium_id":ObjectId(stadium_id)}

    game_schedules = game_schedule_collection.find(query)
    game_schedules = list(game_schedules)
    return render_template("view_schedule.html",get_time_format=get_time_format,get_stadium_by_stadium_id=get_stadium_by_stadium_id,get_game_host_by_game_host_id=get_game_host_by_game_host_id,game_schedules=game_schedules,get_home_team_by_home_team_id=get_home_team_by_home_team_id,get_away_team_by_away_team_id=get_away_team_by_away_team_id)


def get_home_team_by_home_team_id(home_team_id):
    home_team = team_collection.find_one({"_id":ObjectId(home_team_id)})
    return home_team


def get_away_team_by_away_team_id(away_team_id):
    away_team = team_collection.find_one({"_id":ObjectId(away_team_id)})
    return away_team


def get_stadium_by_stadium_id(stadium_id):
    print(stadium_id)
    stadium = stadium_collection.find_one({"_id":ObjectId(stadium_id)})
    print(stadium)
    return stadium


def get_game_host_by_game_host_id(game_host_id):
    game_host = game_host_collection.find_one({"_id":ObjectId(game_host_id)})
    return game_host


@app.route("/search_schedules")
def search_schedules():
    from bson import ObjectId
    import datetime

    # Get current date
    today = datetime.date.today()

    # Get date and stadium from query parameters
    date_str = request.args.get("date")  # format: 'YYYY-MM-DD'
    stadium_id = request.args.get("stadium_id")
    query = {}

    # Convert date string to date object
    selected_date = None
    if date_str:
        try:
            selected_date = datetime.datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            pass  # invalid format

    # Customer role - only future or today's games
    if session['role'] == 'customer':
        query_conditions = [{"status": "Published"}]
        if selected_date:
            query_conditions.append({"from_date": {"$eq": str(selected_date)}})
        if stadium_id:
            query_conditions.append({"stadium_id": ObjectId(stadium_id)})

        query = {"$and": query_conditions} if query_conditions else {}

    # Game host role - can view all (past, present, future)
    elif session['role'] == 'game_host':
        query_conditions = []
        if selected_date:
            query_conditions.append({"from_date": {"$eq": str(selected_date)}})
        if stadium_id:
            query_conditions.append({"stadium_id": ObjectId(stadium_id)})

        query = {"$and": query_conditions} if query_conditions else {}

    # Fetch game schedules
    game_schedules = game_schedule_collection.find(query)
    stadiums = stadium_collection.find()

    return render_template(
        "search_schedules.html",
        isMezzanineAvailable=isMezzanineAvailable,
        isBalconyAvailable=isBalconyAvailable,
        stadiums=stadiums,
        str=str,
        game_schedules=game_schedules,
        get_stadium_by_stadium_id=get_stadium_by_stadium_id,
        get_home_team_by_home_team_id=get_home_team_by_home_team_id,
        get_away_team_by_away_team_id=get_away_team_by_away_team_id,
        get_from_date_format=get_from_date_format,
        get_game_host_by_game_host_id=get_game_host_by_game_host_id,
        isOrchestraAvailable=isOrchestraAvailable,
        date=date_str,
        get_time_format=get_time_format,today=today
    )


@app.route("/cancel_ticket")
def cancel_ticket():
    print("hhhhhhhhhhhhh")
    booking_id = request.args.get("booking_id")
    seat_number = int(request.args.get("seat_number"))

    if booking_id and seat_number is not None:
        # Update the status of the specific ticket in the array
        result = booking_collection.update_one(
            {
                "_id": ObjectId(booking_id),
                "tickets.seat_number": seat_number
            },
            {
                "$set": {
                    "tickets.$.status": "Cancelled",
                    "cancelled_date": datetime.datetime.now()
                }
            }
        )
        booking = booking_collection.find_one({"_id": ObjectId(booking_id)})
        seat_type = booking['seat_type']
        game_schedule_id = booking['game_schedule_id']
        game_schedule = game_schedule_collection.find_one({"_id": ObjectId(game_schedule_id)})
        if seat_type == "orchestra":
            ticket_price = game_schedule['orchestra_price']
        elif seat_type == 'mezzanine':
            ticket_price = game_schedule['mezzanine_price']
        elif seat_type == "balcony":
            ticket_price = game_schedule['balcony_price']
        payment = payments_collection.find_one({"booking_id": ObjectId(booking_id)})
        print(payment)
        if payment:
            card_type = payment['card_type']
            card_number = payment['card_number']
            card_holder_name = payment['card_holder_name']
            cvv = payment['cvv']
            expire_date = payment['expire_date']
            status = 'Payment Refunded'
            customer_id = payment['customer_id']
            amount = ticket_price
            refund_amount = float(amount) * 85 / 100
            host_amount = float(amount) * 10 / 100
            admin_amount = float(amount) * 5 / 100

            payments_collection.insert_one({
                "booking_id": ObjectId(booking_id),
                "customer_id": ObjectId(customer_id),
                "status": status,
                "expire_date": expire_date,
                "cvv": cvv,
                "card_holder_name": card_holder_name,
                "card_number": card_number,
                "card_type": card_type,
                "amount": amount,
                "refund_amount": refund_amount,
                "host_amount": host_amount,
                "admin_amount": admin_amount
            })

        if result.modified_count > 0:
            return render_template("msg2.html",msg="Ticket cancelled successfully.")
        else:
            return render_template("msg2.html",msg="Ticket cancellation failed. Ticket not found or already cancelled.")

    return redirect("/bookings")
def get_time_format(time):
    time = datetime.datetime.strptime(time,"%H:%M")
    return time
def get_from_date_format(from_date):
    from_date = datetime.datetime.strptime(from_date,"%Y-%m-%d")
    print(from_date)
    return from_date

@app.route("/book_tickets")
def book_tickets():
    schedule_id = request.args.get("schedule_id")
    schedule = game_schedule_collection.find_one({"_id":ObjectId(schedule_id)})
    stadium = stadium_collection.find_one({"_id":ObjectId(schedule['stadium_id'])})
    seat_type = request.args.get('seat_type')
    total_seats = 0
    price_per_seat = 0
    persons_count = 0
    if seat_type == 'orchestra':
        total_seats = stadium['orchestra']
        price_per_seat = schedule['orchestra_price']

    elif seat_type == 'balcony':
        total_seats = stadium['balcony']
        price_per_seat = schedule['balcony_price']

    elif seat_type == 'mezzanine':
        total_seats = stadium['mezzanine']
        price_per_seat = schedule['mezzanine_price']

    total_seats = int(total_seats)
    price_per_seat = int(price_per_seat)

    return render_template("book_tickets.html",schedule_id=schedule_id,total_seats=total_seats,price_per_seat=price_per_seat,schedule=schedule,seat_type=seat_type,get_stadium_by_stadium_id=get_stadium_by_stadium_id,get_home_team_by_home_team_id=get_home_team_by_home_team_id,get_away_team_by_away_team_id=get_away_team_by_away_team_id,is_seat_booked=is_seat_booked)

# def is_seat_booked(seat_number, schedule_id, seat_type):
#     query = {"selected_seats": seat_number, "game_schedule_id": ObjectId(schedule_id), "seat_type": seat_type, "status": "Booked"}
#     count = booking_collection.count_documents(query)
#     if count != 0:
#         return True
#     return False

def is_seat_booked(seat_number, schedule_id, seat_type):
    query = {
        "game_schedule_id": ObjectId(schedule_id),
        "seat_type": seat_type,
        "tickets": {
            "$elemMatch": {
                "seat_number": int(seat_number),
                "status": "Booked"
            }
        }
    }
    count = booking_collection.count_documents(query)
    return count != 0


@app.route("/book_tickets2")
def book_tickets2():
    schedule_id=request.args.get("schedule_id")
    seat_type=request.args.get("seat_type")
    total_seats = request.args.get("total_seats")
    price_per_seat=request.args.get("price_per_seat")
    persons_count=request.args.get("persons_count")
    selected_seats=[]
    for i in range(1,int(total_seats)+1):
        selected_seat=request.args.get("seat"+ str(i))
        if selected_seat != None :
            selected_seats.append(i)
    print(selected_seats)
    if len(selected_seats) == 0:
        return render_template("message.html",message="choose seats")
    booking_date=datetime.datetime.now()
    price=len(selected_seats)*int(price_per_seat)
    status='Payment Pending'
    customer_id=session['customer_id']


    query={"booking_date":booking_date,"total_price":price,"status":status,"game_schedule_id":ObjectId(schedule_id),"no_of_tickets":len(selected_seats),"customer_id":ObjectId(customer_id), "selected_seats": selected_seats,"seat_type":seat_type}
    result=booking_collection.insert_one(query)
    booking_id=result.inserted_id
    query={"_id":ObjectId(booking_id)}
    booking=booking_collection.find_one(query)


    return render_template("book_tickets2.html",booking=booking,selected_seats=selected_seats, price=price)


@app.route("/book_tickets3")
def book_tickets3():
    booking_id = request.args.get("booking_id")
    price = request.args.get("price")
    card_type = request.args.get("card_type")
    card_number = request.args.get("card_number")
    holder_name = request.args.get("holder_name")
    cvv = request.args.get("cvv")
    expire_date = request.args.get("expire_date")
    query={"_id":ObjectId(booking_id)}
    booking=booking_collection.find_one(query)
    selected_array = []
    for selected_seat in booking["selected_seats"]:
        name=request.args.get("name"+str(selected_seat))
        query={"customer_name":name,"status":"Booked","seat_number":selected_seat,"booking_id":ObjectId(booking_id)}

        booking_collection.update_one({"_id": ObjectId(booking_id)}, {"$push": {'tickets': query}})
    query1={"_id":ObjectId(booking_id)}
    query2={"$set":{"status":"Booked"}}
    booking_collection.update_one(query1,query2)
    query={"card_type":card_type,"card_number":card_number,"card_holder_name":holder_name,"cvv":cvv,"expire_date":expire_date,"amount":price,"booking_id":ObjectId(booking_id),"status":'Payment Success',"customer_id":ObjectId(session['customer_id'])}
    payments_collection.insert_one(query)
    return render_template("msg2.html",msg="Tickets Booked Successfully")


@app.route("/bookings")
def bookings():
    query = {}
    if session['role']=="customer":
        query = {"customer_id":ObjectId(session['customer_id'])}
    elif session['role']=='game_host':
        query = {"game_host_id":ObjectId(session['game_host_id'])}
        game_schedules = game_schedule_collection.find(query)
        game_schedules = list(game_schedules)
        if len(game_schedules)==0:
            return render_template('msg2.html',msg='Booking Not Avaialble')
        game_schedules2 = []
        for game_schedule in game_schedules:
            game_schedules2.append({'game_schedule_id':ObjectId(game_schedule['_id'])})
        query = {"$or":game_schedules2}
    elif session['role']=='admin':
        query = {}
    bookings = booking_collection.find(query)
    return render_template("bookings.html",bookings=bookings,get_schedule_by_schedule_id=get_schedule_by_schedule_id,get_home_team_by_home_team_id=get_home_team_by_home_team_id,get_away_team_by_away_team_id=get_away_team_by_away_team_id,get_stadium_by_stadium_id=get_stadium_by_stadium_id,get_customer_by_customer_id=get_customer_by_customer_id)

def get_customer_by_customer_id(customer_id):
    cuatomer = customer_collection.find_one({'_id':ObjectId(customer_id)})
    return cuatomer

def get_schedule_by_schedule_id(game_schedule_id):
    game_schedule  = game_schedule_collection.find_one({"_id":ObjectId(game_schedule_id)})
    return game_schedule

@app.route("/payments")
def payments():
    booking_id = request.args.get("booking_id")

    payments = payments_collection.find({'booking_id':ObjectId(booking_id)})
    return render_template("payments.html",payments=payments,get_customer_by_booking_id=get_customer_by_booking_id)

def get_customer_by_booking_id(booking_id):
    booking = booking_collection.find_one({"_id":ObjectId(booking_id)})
    customer = customer_collection.find_one({"_id":ObjectId(booking['customer_id'])})
    return customer

from bson import ObjectId
from flask import request, render_template

@app.route("/cancel_booking", methods=['POST'])
def cancel_booking():
    booking_id = request.form.get("booking_id")

    # Step 1: Cancel the booking
    booking_collection.update_one(
        {"_id": ObjectId(booking_id)},
        {
            "$set": {
                "status": "Cancelled",
                "tickets.$[].status": "Cancelled"  # Will not work directly; see manual loop below
            }
        }
    )

    # Step 2: Cancel all tickets inside the 'tickets' array manually
    booking = booking_collection.find_one({"_id": ObjectId(booking_id)})
    if booking and "tickets" in booking:
        updated_tickets = []
        for ticket in booking["tickets"]:
            ticket["status"] = "Cancelled"
            updated_tickets.append(ticket)
        booking_collection.update_one(
            {"_id": ObjectId(booking_id)},
            {"$set": {"tickets": updated_tickets}}
        )

    # Step 3: Process the refund
    payment = payments_collection.find_one({"booking_id": ObjectId(booking_id)})
    if payment:
        card_type = payment['card_type']
        card_number = payment['card_number']
        card_holder_name = payment['card_holder_name']
        cvv = payment['cvv']
        expire_date = payment['expire_date']
        status = 'Payment Refunded'
        customer_id = payment['customer_id']
        amount = payment['amount']
        refund_amount = float(amount) * 85 / 100
        host_amount = float(amount) * 10 / 100
        admin_amount = float(amount) * 5 / 100

        payments_collection.insert_one({
            "booking_id": ObjectId(booking_id),
            "customer_id": ObjectId(customer_id),
            "status": status,
            "expire_date": expire_date,
            "cvv": cvv,
            "card_holder_name": card_holder_name,
            "card_number": card_number,
            "card_type": card_type,
            "amount": amount,
            "refund_amount": refund_amount,
            "host_amount": host_amount,
            "admin_amount": admin_amount
        })

    return render_template("msg2.html", msg="Booking Cancelled")



def isOrchestraAvailable(schedule_id,from_date,orchestra_seats_available):
    print(orchestra_seats_available)
    remaining_orchestra_seats_available=0
    no_of_tickets=0
    query  = {"game_schedule_id":ObjectId(schedule_id),"status":'Booked',"seat_type":"orchestra"}
    bookings = booking_collection.find(query)
    for booking in bookings:
        no_of_tickets = len(booking['tickets'])
    remaining_orchestra_seats_available = int(orchestra_seats_available)-int(no_of_tickets)

    return remaining_orchestra_seats_available


def isBalconyAvailable(schedule_id,from_date,orchestra_seats_available):
    remaining_Balcony_seats_available = 0
    no_of_tickets = 0
    query = {"game_schedule_id": ObjectId(schedule_id), "status": 'Booked', "seat_type": "balcony"}
    bookings = booking_collection.find(query)
    for booking in bookings:
        no_of_tickets = len(booking['tickets'])
    remaining_Balcony_seats_available = int(orchestra_seats_available) - int(no_of_tickets)

    return remaining_Balcony_seats_available

def isMezzanineAvailable(schedule_id,from_date,orchestra_seats_available):
    remaining_mezzanine_seats_available = 0
    no_of_tickets = 0
    query = {"game_schedule_id": ObjectId(schedule_id), "status": 'Booked', "seat_type": "mezzanine"}
    bookings = booking_collection.find(query)
    for booking in bookings:
        no_of_tickets = len(booking['tickets'])
    remaining_mezzanine_seats_available = int(orchestra_seats_available) - int(no_of_tickets)

    return remaining_mezzanine_seats_available

@app.route("/edit_schedule")
def edit_schedule():
    schedule_id = request.args.get("schedule_id")
    schedule = game_schedule_collection.find_one({"_id":ObjectId(schedule_id)})
    return render_template("edit_schedule.html",schedule=schedule,schedule_id=schedule_id)

@app.route("/edit_schedules_action",methods=['post'])
def edit_schedules_action():
    orchestra_price = request.form.get("orchestra_price")
    balcony_price = request.form.get('balcony_price')
    mezzanine_price = request.form.get("mezzanine_price")
    schedule_id = request.form.get("schedule_id")
    query = {"$set":{"orchestra_price":orchestra_price,"balcony_price":balcony_price,"mezzanine_price":mezzanine_price}}
    game_schedule_collection.update_one({"_id":ObjectId(schedule_id)},query)
    return redirect("/search_schedules")

app.run(debug=True)



