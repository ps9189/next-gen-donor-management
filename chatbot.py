from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
import random
import re


INTENTS = {

    "greeting": {
        "patterns": [
            "hello",
            "hi",
            "hey",
            "good morning",
            "good evening",
            "how are you"
        ],
        "responses": [
            "Hello! I am the LifeLink AI Assistant. How can I help you?",
            "Welcome to LifeLink! Ask me about blood donation or website features."
        ]
    },

    "donation": {
        "patterns": [
            "how to donate blood",
            "I want to donate blood",
            "blood donation process",
            "become a donor",
            "where can I donate blood"
        ],
        "responses": [
            "Register as a donor on LifeLink, complete your profile and update your availability. Actual blood donation must be arranged through an authorized blood bank."
        ]
    },

    "eligibility": {
        "patterns": [
            "who can donate blood",
            "am I eligible to donate",
            "blood donation eligibility",
            "age for blood donation",
            "requirements to donate blood"
        ],
        "responses": [
            "Donation eligibility depends on age, weight, health, medical history and local guidelines. An authorized blood bank must assess your eligibility before donation."
        ]
    },

    "blood_groups": {
        "patterns": [
            "what are the blood groups",
            "types of blood",
            "list blood groups",
            "different blood types",
            "ABO blood group"
        ],
        "responses": [
            "The eight common blood groups are A+, A-, B+, B-, AB+, AB-, O+ and O-. Medical compatibility must be confirmed by qualified healthcare professionals."
        ]
    },

    "request_blood": {
        "patterns": [
            "how to request blood",
            "create blood request",
            "request blood in website",
            "I need to submit a blood request",
            "recipient blood request"
        ],
        "responses": [
            "Log in as a recipient, open your Dashboard and select Request Blood. Enter the required details and submit your fictional demonstration request."
        ]
    },

    "find_donor": {
        "patterns": [
            "how to find donors",
            "search blood donors",
            "find donor in Chennai",
            "donor matching",
            "search available donors"
        ],
        "responses": [
            "Log in as a recipient and select Find Donors. Choose a blood group and city to search for available demo donors. Matching scores do not establish medical compatibility."
        ]
    },

    "availability": {
        "patterns": [
            "update availability",
            "change donor availability",
            "I am available",
            "disable availability",
            "enable donor availability"
        ],
        "responses": [
            "Log in as a donor, open your Dashboard and locate the Availability section. You can enable or disable your availability there."
        ]
    },

    "registration": {
        "patterns": [
            "how to register",
            "create account",
            "sign up",
            "new user registration",
            "join LifeLink"
        ],
        "responses": [
            "Open the LifeLink homepage and select Register. Choose Donor or Recipient and complete the registration form using fictional information."
        ]
    },

    "login": {
        "patterns": [
            "how to login",
            "sign in",
            "access my account",
            "open my dashboard",
            "login to website"
        ],
        "responses": [
            "Select Login on the LifeLink homepage and enter your registered email address and password."
        ]
    },

    "prediction": {
        "patterns": [
            "machine learning prediction",
            "predict blood demand",
            "how does ML work",
            "random forest model",
            "blood demand forecast"
        ],
        "responses": [
            "LifeLink uses Random Forest Regression to demonstrate monthly blood demand prediction using synthetic data. Administrators can access this feature through ML Predictions. It is not a validated medical forecast."
        ]
    },

    "analytics": {
        "patterns": [
            "what is analytics",
            "view statistics",
            "blood donation charts",
            "analytics dashboard",
            "donor statistics"
        ],
        "responses": [
            "The administrator analytics dashboard visualizes registered users, donor availability and blood request statistics."
        ]
    },

    "about": {
        "patterns": [
            "what is LifeLink",
            "about this project",
            "purpose of LifeLink",
            "tell me about LifeLink",
            "donor management system"
        ],
        "responses": [
            "LifeLink is an academic donor management system developed by Parkesh S. It demonstrates donor registration, blood requests, donor matching, analytics, machine learning and NLP."
        ]
    },

    "thanks": {
        "patterns": [
            "thank you",
            "thanks",
            "thank you so much",
            "great help",
            "helpful"
        ],
        "responses": [
            "You are welcome! Let me know if you have another question.",
            "Happy to help! Thank you for using LifeLink."
        ]
    },

    "goodbye": {
        "patterns": [
            "bye",
            "goodbye",
            "see you later",
            "exit",
            "talk later"
        ],
        "responses": [
            "Goodbye! Thank you for visiting LifeLink."
        ]
    }
}


# Prepare NLP training data

training_sentences = []
training_labels = []

for intent, details in INTENTS.items():

    for pattern in details["patterns"]:

        training_sentences.append(pattern)

        training_labels.append(intent)


# Create NLP classification model

chatbot_model = Pipeline([

    (
        "vectorizer",
        TfidfVectorizer(
            lowercase=True,
            ngram_range=(1, 2)
        )
    ),

    (
        "classifier",
        LogisticRegression(
            max_iter=1000,
            C=20,
            random_state=42
        )
    )

])


# Train chatbot model

chatbot_model.fit(
    training_sentences,
    training_labels
)


def get_chatbot_response(message):

    message = message.strip()

    if not message:

        return "Please enter a question."

    if len(message) > 500:

        return "Please keep your question within 500 characters."

    # Emergency-related messages

    emergency_pattern = (
        r"\b(emergency|ambulance|accident|"
        r"bleeding|dying|immediately|"
        r"unconscious|urgent|critical)\b"
    )

    if re.search(
        emergency_pattern,
        message.lower()
    ):

        return (
            "LifeLink is an academic demonstration, "
            "not an emergency medical service. "
            "For a real medical emergency, contact "
            "emergency services or the nearest hospital immediately."
        )

    # Predict user intent

    probabilities = chatbot_model.predict_proba(
        [message]
    )[0]

    best_index = probabilities.argmax()

    confidence = float(
        probabilities[best_index]
    )

    intent = chatbot_model.classes_[best_index]

    # Fallback response

    if confidence < 0.35:

        return (
            "I am not sure I understood your question. "
            "You can ask me about registration, blood donation, "
            "donor matching, blood requests or LifeLink features."
        )

    return random.choice(
        INTENTS[intent]["responses"]
    )