"""
Official Mandi Seeder Wrapper
Calls mandi_sync.seed_mandi_database() for authentic Agmarknet and Google retail rates.
"""

from mandi_sync import seed_mandi_database

if __name__ == "__main__":
    result = seed_mandi_database()
    print("Seed Mandi completed successfully:", result)
