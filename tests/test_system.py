import sys
import unittest
import json

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(BASE_DIR))

from app import app
from models import db, User
from chatbot import get_chatbot_response
from matching import normalize_city
from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)


class LifeLinkTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        app.config["TESTING"] = True

        cls.client = app.test_client()

    def test_01_homepage(self):

        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)

    def test_02_registration_page(self):

        response = self.client.get("/register")

        self.assertEqual(response.status_code, 200)

    def test_03_login_page(self):

        response = self.client.get("/login")

        self.assertEqual(response.status_code, 200)

    def test_04_health_api(self):

        response = self.client.get("/api/health")

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.get_json()["status"],
            "online"
        )

    def test_05_dashboard_protection(self):

        response = self.client.get("/dashboard")

        self.assertIn(
            response.status_code,
            [302, 401, 403]
        )

    def test_06_profile_protection(self):

        response = self.client.get("/profile")

        self.assertIn(
            response.status_code,
            [302, 401, 403]
        )

    def test_07_blood_request_protection(self):

        response = self.client.get("/blood-requests")

        self.assertIn(
            response.status_code,
            [302, 401, 403]
        )

    def test_08_create_request_protection(self):

        response = self.client.get("/create-request")

        self.assertIn(
            response.status_code,
            [302, 401, 403]
        )

    def test_09_donor_search_protection(self):

        response = self.client.get("/find-donors")

        self.assertIn(
            response.status_code,
            [302, 401, 403]
        )

    def test_10_chatbot_protection(self):

        response = self.client.get("/chatbot")

        self.assertIn(
            response.status_code,
            [302, 401, 403]
        )

    def test_11_admin_analytics_protection(self):

        response = self.client.get("/admin/analytics")

        self.assertIn(
            response.status_code,
            [302, 401, 403]
        )

    def test_12_admin_prediction_protection(self):

        response = self.client.get("/admin/predictions")

        self.assertIn(
            response.status_code,
            [302, 401, 403]
        )

    def test_13_password_hashing(self):

        password = "DemoPassword@123"

        hashed_password = generate_password_hash(
            password
        )

        self.assertNotEqual(
            password,
            hashed_password
        )

        self.assertTrue(
            check_password_hash(
                hashed_password,
                password
            )
        )

        self.assertFalse(
            check_password_hash(
                hashed_password,
                "WrongPassword"
            )
        )

    def test_14_database_connection(self):

        with app.app_context():

            count = User.query.count()

            self.assertGreaterEqual(count, 0)

    def test_15_city_normalization(self):

        result = normalize_city("  CHENNAI  ")

        self.assertEqual(result, "chennai")

    def test_16_ml_model_exists(self):

        model_path = (
            BASE_DIR / "ml" / "demand_model.joblib"
        )

        self.assertTrue(model_path.is_file())

    def test_17_ml_metrics_exists(self):

        metrics_path = (
            BASE_DIR / "ml" / "model_metrics.json"
        )

        self.assertTrue(metrics_path.is_file())

        with open(
            metrics_path,
            "r",
            encoding="utf-8"
        ) as file:

            metrics = json.load(file)

        self.assertIn("mae", metrics)
        self.assertIn("rmse", metrics)
        self.assertIn("r2", metrics)

    def test_18_chatbot_response(self):

        response = get_chatbot_response("Hello")

        self.assertIsInstance(response, str)

        self.assertGreater(len(response), 0)

    def test_19_chatbot_empty_input(self):

        response = get_chatbot_response("")

        self.assertEqual(
            response,
            "Please enter a question."
        )

    def test_20_chatbot_emergency_response(self):

        response = get_chatbot_response(
            "Medical emergency"
        )

        self.assertIn(
            "emergency",
            response.lower()
        )

        self.assertIn(
            "academic",
            response.lower()
        )

    def test_21_chatbot_long_message(self):

        response = get_chatbot_response(
            "a" * 501
        )

        self.assertIn(
            "500",
            response
        )

    def test_22_invalid_page(self):

        response = self.client.get(
            "/page-that-does-not-exist"
        )

        self.assertEqual(response.status_code, 404)

    def test_23_secret_key(self):

        self.assertTrue(
            app.config.get("SECRET_KEY")
        )

    def test_24_session_cookie_security(self):

        self.assertTrue(
            app.config.get(
                "SESSION_COOKIE_HTTPONLY"
            )
        )

    def test_25_csrf_protection(self):

        with app.test_client() as client:

            response = client.post(
                "/register",
                data={}
            )

            self.assertEqual(
                response.status_code,
                400
            )


if __name__ == "__main__":

    print("\n====================================")
    print("     LifeLink Automated Testing")
    print("====================================\n")

    unittest.main(verbosity=2)