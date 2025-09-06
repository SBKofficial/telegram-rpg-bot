import json
from sqlalchemy import create_engine, Column, Integer, String, Text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base
import os

# --- DATABASE SETUP (CONFIGURED FOR RAILWAY PERSISTENT STORAGE) ---

# Get the directory where the bot's scripts are located
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Create a dedicated, persistent 'data' directory if it doesn't exist.
# On Railway, this is the folder we will mount as a permanent volume.
DATA_DIR = os.path.join(BASE_DIR, 'data')
if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)

# The database file will now live safely inside the 'data' folder
DB_PATH = os.path.join(DATA_DIR, 'game.db')

# The Engine is the starting point for SQLAlchemy and connects to our file.
engine = create_engine(f'sqlite:///{DB_PATH}')

# The Session is our "handle" to the database for transactions.
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for our database table models
Base = declarative_base()

# --- DATABASE MODELS ---

class Player(Base):
    """Defines the structure of the 'players' table in our database."""
    __tablename__ = 'players'
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, unique=True, index=True)
    user_name = Column(String(255))
    
    # Game state fields
    player_hp = Column(Integer)
    player_max_hp = Column(Integer)
    rival_king_hp = Column(Integer)
    rival_king_max_hp = Column(Integer)
    stage = Column(String(50))
    
    # Store complex data like lists and dicts as JSON strings
    _army = Column(Text, name='army')
    _formation = Column(Text, name='formation')

    @property
    def army(self):
        """Allows us to interact with the army as a normal Python list."""
        return json.loads(self._army) if self._army else []

    @army.setter
    def army(self, value):
        """Automatically converts the Python list to a JSON string for storing."""
        self._army = json.dumps(value)

    @property
    def formation(self):
        """Allows us to interact with the formation as a normal Python dictionary."""
        return json.loads(self._formation) if self._formation else {}

    @formation.setter
    def formation(self, value):
        """Automatically converts the Python dictionary to a JSON string for storing."""
        self._formation = json.dumps(value)

# Create the table in the database file if it doesn't already exist
Base.metadata.create_all(bind=engine)

# --- DATABASE FUNCTIONS ---

def get_player(db_session, user_id: int):
    """Gets a player object from the database by their user_id."""
    return db_session.query(Player).filter(Player.user_id == user_id).first()

def create_player(db_session, player_data: dict):
    """Creates a new player record in the database."""
    player = Player(
        user_id=player_data['user_id'],
        user_name=player_data['user_name'],
        player_hp=player_data['player_hp'],
        player_max_hp=player_data['player_max_hp'],
        rival_king_hp=player_data['rival_king_hp'],
        rival_king_max_hp=player_data['rival_king_max_hp'],
        stage=player_data['stage'],
        army=player_data['army'],
        formation=player_data['formation']
    )
    db_session.add(player)
    db_session.commit()
    db_session.refresh(player)
    return player

def player_to_dict(player: Player) -> dict:
    """Converts a Player SQLAlchemy object back into a simple dictionary."""
    if not player:
        return {}
    return {
        'user_id': player.user_id,
        'user_name': player.user_name,
        'player_hp': player.player_hp,
        'player_max_hp': player.player_max_hp,
        'rival_king_hp': player.rival_king_hp,
        'rival_king_max_hp': player.rival_king_max_hp,
        'stage': player.stage,
        'army': player.army,
        'formation': player.formation
    }
