from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from flask_login import UserMixin

from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()





class BettingOpportunity(db.Model):
    __tablename__ = 'betting_opportunities'
    
    id = db.Column(db.Integer, primary_key=True)
    profit = db.Column(db.Float, nullable=False)
    age = db.Column(db.String(50), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Bookmaker 1
    bookmaker1 = db.Column(db.String(100))
    sport1 = db.Column(db.String(100))
    time1 = db.Column(db.String(50))
    event1 = db.Column(db.String(200))
    event_link1 = db.Column(db.String(500))
    league1 = db.Column(db.String(200))
    market1 = db.Column(db.String(100))
    odds1 = db.Column(db.Float)
    stake_limit1 = db.Column(db.String(50))
    
    # Bookmaker 2
    bookmaker2 = db.Column(db.String(100))
    sport2 = db.Column(db.String(100))
    time2 = db.Column(db.String(50))
    event2 = db.Column(db.String(200))
    event_link2 = db.Column(db.String(500))
    league2 = db.Column(db.String(200))
    market2 = db.Column(db.String(100))
    odds2 = db.Column(db.Float)
    stake_limit2 = db.Column(db.String(50))

    # Bookmaker 3
    bookmaker3 = db.Column(db.String(100))
    sport3 = db.Column(db.String(100))
    time3 = db.Column(db.String(50))
    event3 = db.Column(db.String(200))
    event_link3 = db.Column(db.String(500))
    league3 = db.Column(db.String(200))
    market3 = db.Column(db.String(100))
    odds3 = db.Column(db.Float)
    stake_limit3 = db.Column(db.String(50))

    # Bookmaker 4
    bookmaker4 = db.Column(db.String(100))
    sport4 = db.Column(db.String(100))
    time4 = db.Column(db.String(50))
    event4 = db.Column(db.String(200))
    event_link4 = db.Column(db.String(500))
    league4 = db.Column(db.String(200))
    market4 = db.Column(db.String(100))
    odds4 = db.Column(db.Float)
    stake_limit4 = db.Column(db.String(50))


















    @staticmethod
    def add_or_update(bet_data):

        bet = BettingOpportunity.query.filter_by(
            profit=bet_data['profit'],
            event1=bet_data['event1'],
            time1=bet_data['time1'],
            market1=bet_data['market1']
        ).first()
        
        if bet:
            for key, value in bet_data.items():
                setattr(bet, key, value)
        else:
            bet = BettingOpportunity(**bet_data)
            db.session.add(bet)
        
        db.session.commit()
        return bet












    def to_dict(self):
        return {
            'id': self.id,
            'profit': self.profit,
            'age': self.age,
            'bookmaker1': self.bookmaker1,
            'sport1': self.sport1,
            'time1': self.time1,
            'event1': self.event1,
            'league1': self.league1,
            'market1': self.market1,
            'odds1': self.odds1,
            'stake_limit1': self.stake_limit1,
            'bookmaker2': self.bookmaker2,
            'sport2': self.sport2,
            'time2': self.time2,
            'event2': self.event2,
            'league2': self.league2,
            'market2': self.market2,
            'odds2': self.odds2,
            'stake_limit2': self.stake_limit2
        }

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    date_expiry = db.Column(db.Date, nullable=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):

        return check_password_hash(self.password_hash, password)

def init_db(app):
    with app.app_context():
        db.create_all()
        print("Database tables initialized successfully")

def verify_database(app):
    with app.app_context():
        try:
            count = BettingOpportunity.query.count()





            print(f"Database verification: {count} opportunities found")
            return True
        except Exception as e:

            print(f"Database verification failed: {e}")
            return False