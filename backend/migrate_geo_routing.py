"""
Database migration script to add geo-routing fields.
Run this after updating models.py to add the new columns.
"""
from sqlalchemy import create_engine, text
from app.core.config import settings

def migrate_database():
    """Add nullable geo-routing columns to existing complaint table"""
    engine = create_engine(str(settings.SQLALCHEMY_DATABASE_URI))
    
    with engine.connect() as conn:
        # Add new columns (nullable - safe for existing data)
        try:
            conn.execute(text("""
                ALTER TABLE complaint 
                ADD COLUMN IF NOT EXISTS district VARCHAR,
                ADD COLUMN IF NOT EXISTS assigned_agent_id INTEGER,
                ADD COLUMN IF NOT EXISTS routing_status VARCHAR DEFAULT 'Pending'
            """))
            
            # Add foreign key constraint
            conn.execute(text("""
                ALTER TABLE complaint
                ADD CONSTRAINT fk_complaint_agent 
                FOREIGN KEY (assigned_agent_id) 
                REFERENCES municipalagent(id)
            """))
            
            # Add index on district for faster queries
            conn.execute(text("""
                CREATE INDEX IF NOT EXISTS idx_complaint_district 
                ON complaint(district)
            """))
            
            conn.commit()
            print("✅ Migration completed successfully!")
            
        except Exception as e:
            print(f"❌ Migration error: {e}")
            print("Note: If tables already exist, this is expected.")

if __name__ == "__main__":
    migrate_database()
