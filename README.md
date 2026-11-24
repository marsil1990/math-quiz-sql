# Overview

Math Quiz Networking is a math practice app with a React Native client and a Python server. The app lets users choose arithmetic or equations, answer questions, and see their final score. The server loads the questions from `data/questions.json` and checks each answer. The app counts correct answers using the results from the server.

I built this project to learn how a mobile app communicates with a server. I reused the interface from my original math practice app and added network requests to load topics and questions and check answers on another device. I also learned how to troubleshoot local IP addresses, firewall settings, and CORS when testing in a browser.

### How to run the app

1. Install Python 3, Node.js, and Expo Go on the devices where you will use them. Open the project folder on your computer and run `npm install`.
2. Connect your computer and iPhone to the same Wi-Fi network. On Windows, run `ipconfig` and find the IPv4 address of your active Wi-Fi adapter. Set `BASE_URL` in `services/api.js` to `http://YOUR_PC_IP:8000`, replacing `YOUR_PC_IP` with that address.
3. From the project folder, start the Python server in one terminal.

   ```powershell
   python server.py
   ```

4. In a second terminal, start the Expo client.

   ```powershell
   npx expo start --go
   ```

5. Scan the Expo QR code with your iPhone camera and open the project in Expo Go. Use the same Expo account in Expo Go and the Expo CLI. Keep both terminals running.
6. Choose a topic, type a numerical answer, and tap **Check answer**. The app sends your answer to the server and moves to the next question. After the last question, you can see your score and try again.

To check the Python connection from your iPhone, open `http://YOUR_PC_IP:8000/topics` in Safari. If it does not load, verify the IP address and check that Windows Firewall allows inbound TCP traffic on port 8000 for your private Wi-Fi network.

[Software Demo Video](https://www.youtube.com/watch?v=YOUR_VIDEO_ID)

# Network Communication

The project uses a **client-server architecture**. The React Native app is the client. It sends HTTP requests with `fetch` to the Python server. The server processes each request and returns a response that the app uses to show topics, display questions, or update the score.

The Python server uses **HTTP over TCP on port 8000**. Expo uses a separate development server, normally on port **8081**, to load the app on the phone.

The server sends JSON responses. The answer request also sends a JSON body. Correct answers stay in the server's question file.

| Request                           | What the server returns                                                                                      |
| --------------------------------- | ------------------------------------------------------------------------------------------------------------ |
| `GET /topics`                     | The available topic names.                                                                                   |
| `GET /questions?topic=arithmetic` | The questions for the selected topic, including each question's ID and text.                                 |
| `POST /answer`                    | Whether the answer is correct and a feedback message. The client sends the question ID and numerical answer. |

For example, the app sends this JSON body to `POST /answer`.

```json
{ "question_id": 1, "answer": 8 }
```

An example response is shown below.

```json
{ "correct": true, "message": "Correct!" }
```

# Development Environment

I developed the project on Windows using Visual Studio Code, Python 3.13, and Node.js with npm. I used Expo Go to test the app on my iPhone.

The client is written in JavaScript using React Native and Expo. It uses `fetch` for HTTP requests and `AbortController` to stop a request that takes too long. The server is written in Python and uses the standard library modules `http.server`, `json`, `urllib.parse`, `pathlib`, and `math`.

# Useful Websites

- [Python HTTP Server Documentation](https://docs.python.org/3/library/http.server.html)
- [React Native Networking](https://reactnative.dev/docs/network)
- [Expo Guide to Running a Project on a Device](https://docs.expo.dev/get-started/start-developing/)

# Future Work

- Let users enter the server address from a settings screen.
- Show whether each answer is correct before moving to the next question.
- Save quiz results so users can track their progress over time.
