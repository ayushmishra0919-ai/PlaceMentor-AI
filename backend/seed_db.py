"""CLI helper to seed the PlaceMentor AI database with synthetic demo data."""

import argparse
from app import create_app
from app.services.seed_service import seed_demo_data


def main():
    parser = argparse.ArgumentParser(description="Seed PlaceMentor AI with demo data.")
    parser.add_argument(
        "--reset",
        action="store_true",
        help="Drop and recreate all tables before seeding (destructive!).",
    )
    args = parser.parse_args()

    app = create_app()
    with app.app_context():
        summary = seed_demo_data(reset=args.reset)
        print("PlaceMentor AI synthetic demo data seeded successfully:")
        for key, value in summary.items():
            print(f"  {key}: {value}")


if __name__ == "__main__":
    main()
