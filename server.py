import json
import math
import os
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlsplit, parse_qs
from pathlib import Path
import database
from hmac import compare_digest

from dotenv import load_dotenv

load_dotenv(Path(__file__).with_name(".env"))

# Find questions.json beside this Python file.
#This works even if Python is started from another directory.

QUESTIONS_PATH = Path(__file__).parent / "data" / "questions.json"

#These origins are allowed to read responses in a web browser
#Native Expo Go does not need browser CORS permissions
ALLOWED_ORIGINS = {
    "http://localhost:8081",
    "http://127.0.0.1:8081",
    "http://192.168.1.7:8081",
    "http://192.168.1.3:8000",
   
}

def is_number(value):
    #Accept finite numbers and exclude True and False.
    try:
        return type(value) in (int, float) and math.isfinite(value)
    except OverflowError:
        return False
        


#Open the file and convert its JSON content into Python list.
with QUESTIONS_PATH.open("r", encoding="utf-8") as file:
    QUESTIONS = json.load(file)


#Create a dictonary so we can find a question by its ID.
BY_ID = dict()    
for i in QUESTIONS:
    BY_ID[i["id"]] = i


class QuizHandler(BaseHTTPRequestHandler):
    #Handle requests from the client and send quiz responses.
    
    def cors_headers(self):
        #Add browser permission headers for known origins
        origin = self.headers.get('Origin')
        if origin in ALLOWED_ORIGINS:
            self.send_header(
                "Access-Control-Allow-Origin",
                origin
            )
            # Tell caches that the response depends on the origin
            self.send_header("Vary", "Origin")
    def convert_to_json_and_send(self, data, status=200):
        #Convert Python data into JSON and send it
        response = json.dumps(data, allow_nan=False).encode("utf-8")
        self.send_response(status)
        self.send_header(
            "Content-Type",
            "application/json; charset=utf-8"
        )
        
        self.send_header(
            "Content-Length",
            str(len(response))
        )

        self.cors_headers()
        self.end_headers()

        # Send the response body.
        self.wfile.write(response)
    def do_GET(self):
        # Return the server message, topics, or questions.
        # Separate the path from query parameters.
        url = urlsplit(self.path)
        
        if url.path == "/":
            self.convert_to_json_and_send({"message": "Math Quiz Server is running"})
            
        elif url.path == "/topics":
            #A set removes repeated topic names.
            self.convert_to_json_and_send({
                "topics":database.list_topics(),
            })
        elif url.path == "/questions":
           # If there is not topic parameter, return questions from all topics
           topic = parse_qs(url.query).get("topic", [None])[0]
           self.convert_to_json_and_send({
               "questions": database.list_questions(topic)
           })
        
        else:
             self.convert_to_json_and_send({
                "error": "Endpoint not found"
            }, 404)
            
        
    def do_OPTIONS(self):
        # Allow the browser to check permission before sending JSON.
        self.send_response(204)
        self.cors_headers()
        self.send_header("Access-Control-Allow-Methods", "GET, POST, DELETE, PUT, OPTIONS")
        self.send_header(
        "Access-Control-Allow-Headers",
        "Content-Type, Authorization"
    )
        self.send_header("Content-Length", "0")
        self.end_headers()
    
    def read_json(self):
        length = int(self.headers.get("Content-Length", "0"))
        if not 0 < length <= 8192:
            raise ValueError("Invalid body size")
        data = json.loads(self.rfile.read(length).decode("utf-8"))
        if not isinstance(data, dict):
            raise ValueError("Expected a JSON object")

        return data
    
    def do_POST(self):
        path = urlsplit(self.path).path
        if path not in ("/answer", "/topics", "/questions", "/admin/verify"):
            self.convert_to_json_and_send({"error": "Endpoint not found"}, 404)
            return

        # Adding topics and questions requires the key configured on the server:
        if path != "/answer":
            key = os.environ.get("QUIZ_ADMIN_KEY")
            if not key:
                self.convert_to_json_and_send({"error": "Admin access is disabled"}, 403)
                return
            
            expected = f"Bearer {key}".encode("utf-8")
            supplied = self.headers.get("Authorization", "").encode("utf-8")
            if not compare_digest(supplied, expected):
                self.convert_to_json_and_send({"error": "Invalid admin key"}, 401)
                return 
        
        try:
            data = self.read_json()
        except ValueError:
            self.convert_to_json_and_send({"error": "Invalid request body"}, 400)
            return
        if path == "/admin/verify":
            return self.verifyKey(data)
        if path == "/answer":
            self.check_answer(data)
        elif path == "/topics":
            self.create_topic(data)    
        else:
            self.create_question(data)
    def check_answer(self, data):
        question_id = data.get("question_id")
        print(question_id)
        if type(question_id) is not int or not -(2**63) <= question_id < 2**63:
            self.convert_to_json_and_send({"error": "Question not found"}, 404)
            return
        
        correct_answer = database.find_answer(question_id)
        if correct_answer is None:
            self.convert_to_json_and_send({"error": "Question not found"}, 404)
            return
        
        answer = data.get("answer")
        if not is_number(answer):
            self.convert_to_json_and_send({"error": "Answer must be a finite number"}, 400)
            return
        
        correct = answer == correct_answer
        self.convert_to_json_and_send({
            "correct": correct,
            "message": "Correct!" if correct else "Incorrect.",
        })
    
    def create_topic(self, data):
        name = data.get("name")
        if not isinstance(name, str) or not name.strip():
            self.convert_to_json_and_send({"error": "Enter a topic name"}, 400)
            return
        name = name.strip()
        if not database.add_topic(name):
            self.convert_to_json_and_send({"error": "This topic already exists"}, 409)
            return

        self.convert_to_json_and_send({"name": name}, 201)

    def create_question(self, data):
        topic = data.get("topic")
        question = data.get("question")
        answer = data.get("answer")

        if not isinstance(topic, str) or not isinstance(question, str) or not question.strip():
            self.convert_to_json_and_send(
                {"error": "Select a topic and enter a question"}, 400
            )
            return

        if not is_number(answer):
            self.convert_to_json_and_send({"error": "Answer must be a finite number"}, 400)
            return

        question_id = database.add_question(topic, question.strip(), float(answer))
        if question_id is None:
            self.convert_to_json_and_send({"error": "Topic not found"}, 404)
            return

        self.convert_to_json_and_send({"id": question_id}, 201)
        
    def verifyKey(self, data):
        key = os.environ.get("QUIZ_ADMIN_KEY")
        if key == data.get("key"):
            self.convert_to_json_and_send({"verify":True})
        else:
            self.convert_to_json_and_send({"verify":False})
            
    def do_DELETE(self):
        path = urlsplit(self.path).path
        if path != "/delete":
            self.convert_to_json_and_send({"error": "Endpoint not found"}, 404)
            return

        # Deleting questions requires the key configured on the server:
         # Check the admin key before deleting.
        key = os.environ.get("QUIZ_ADMIN_KEY")
        if not key:
            self.convert_to_json_and_send({"error": "Admin access is disabled"}, 403)
            return
            
        expected = f"Bearer {key}".encode("utf-8")
        supplied = self.headers.get("Authorization", "").encode("utf-8")
        if not compare_digest(supplied, expected):
            self.convert_to_json_and_send({"error": "Invalid admin key"}, 401)
            return 

        
        try:
            data = self.read_json()
        except ValueError:
            self.convert_to_json_and_send({"error": "Invalid request body"}, 400)
            return
        
        question_id = data.get("questionId")
        if type(question_id) is not int or not 0 < question_id < 2**63:
            self.convert_to_json_and_send({"error": "Invalid question ID"}, 400)
            return
       
        deleted =  database.deleteQuestion(question_id)
        if not deleted:
            self.convert_to_json_and_send({"error": "Question not found"}, 404)
            return

        self.convert_to_json_and_send({"message": "Question deleted"})
        
    def do_PUT(self):
        path = urlsplit(self.path)
        if path.path != "/edit/question":
            self.convert_to_json_and_send({"error": "Endpoint not found"}, 404)
            return

        
            # Check the admin key before deleting.
        key = os.environ.get("QUIZ_ADMIN_KEY")
        if not key:
            self.convert_to_json_and_send({"error": "Admin access is disabled"}, 403)
            return
            
        expected = f"Bearer {key}".encode("utf-8")
        supplied = self.headers.get("Authorization", "").encode("utf-8")
        if not compare_digest(supplied, expected):
            self.convert_to_json_and_send({"error": "Invalid admin key"}, 401)
            return 
        
        try:
            data = self.read_json()
        except ValueError:
            self.convert_to_json_and_send({"error": "Invalid request body"}, 400)
            return
        
        print(data)
        question_id = data.get("questionid")
        if type(question_id) is not int or not 0 < question_id < 2**63:
            self.convert_to_json_and_send({"error": "Invalid question ID"}, 400)
            return
        
        answer  = data.get("answer")
        if not is_number(answer):
                    self.convert_to_json_and_send({"error": "Answer must be a finite number"}, 400)
                    return
        topic = data.get("topic")
        question = data.get("question")
        if not isinstance(topic, str) or not isinstance(question, str) or not question.strip():
                    self.convert_to_json_and_send(
                        {"error": "Select a topic and enter a question"}, 400
                    )
                    return
        
        edit =  database.editQuestion(question_id, question, answer, topic)
        if not edit:
            self.convert_to_json_and_send({"error": "Question not found"}, 404)
            return

        self.convert_to_json_and_send({"message": "Question Edited"})
    
        
                        
    
            
if __name__ == "__main__":
    database.initialize_database()
    database.seed_questions(QUESTIONS_PATH)

    with HTTPServer(("0.0.0.0", 8000), QuizHandler) as server:
        print("Local test: http://127.0.0.1:8000/topics")
        print("Press Ctrl+C to stop.")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nServer stopped.")