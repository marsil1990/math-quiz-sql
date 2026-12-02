# Overview

Math Quiz is a mobile app that helps users practice mathematics by answering questions from different topics. I expanded the app by connecting it to a Python server and a SQLite relational database. The app now retrieves topics and questions from the database instead of keeping all the questions in the JavaScript code.

Users select a topic, answer questions, and receive feedback. The app also has a Manage Quiz screen where an administrator can enter an admin key to add topics and questions, edit existing questions, and delete questions. These actions send HTTP requests to the Python server, which runs SQL commands and returns the results to the app.

My purpose in writing this software was to learn how to connect a mobile app to a relational database through a server. I practiced creating related tables, writing SQL queries, and using Python to insert, retrieve, update, and delete data. I also learned more about handling requests and updating the app after database changes.

[Software Demo Video](https://youtu.be/6C2BisRWdQE)

# Relational Database

I used SQLite for this project. SQLite stores the database in a local file and works with Python through the built-in sqlite3 library.

The database contains two related tables:

- **topics:** Stores each topic's unique ID and name. Topic names must be unique.
- **questions:** Stores each question's unique ID, question text, numeric answer, and topic_id.

The topic_id column in the questions table is a foreign key that refers to the id column in the topics table. This relationship allows one topic to have many questions.

The software uses SQL to:

- Insert new topics and questions.
- Retrieve topics and questions for the quiz.
- Update a question's text, answer, and topic.
- Delete questions.
- Join the topics and questions tables to retrieve questions by topic.

The database code is in database.py. The server.py file receives requests from the app, calls the database functions, and sends JSON responses.

# Development Environment

I developed this software using Visual Studio Code on Windows. I used Expo to run the React Native app and tested it in a web browser and on an iPhone using Expo Go. I used Git and GitHub to manage and store the source code.

The project uses the following languages and libraries:

- **JavaScript:** Handles the app's interface, state, and requests to the server.
- **React Native:** Provides the components used to build the mobile interface.
- **Expo:** Provides tools for running and testing the app.
- **Python:** Runs the server and handles database operations.
- **sqlite3:** Connects Python to the SQLite database.
- **http.server:** Handles HTTP requests in the Python server.
- **SQL:** Creates tables and inserts, retrieves, updates, and deletes data.

# Useful Websites

- [Python sqlite3 Documentation](https://docs.python.org/3/library/sqlite3.html)
- [SQLite Documentation](https://www.sqlite.org/docs.html)
- [Python http.server Documentation](https://docs.python.org/3/library/http.server.html)
- [React Native Documentation](https://reactnative.dev/docs/getting-started)
- [Expo Documentation](https://docs.expo.dev/)
- [React Documentation](https://react.dev/learn)

# Future Work

- Improve the appearance and organization of the Manage Quiz screen.
- Add a confirmation message before deleting a question.
- Improve error messages for connection problems and invalid input.
- Replace the shared admin key with individual administrator accounts.
- Store quiz results so users can review their progress.
- Deploy the server so the app can connect from outside my local network.
