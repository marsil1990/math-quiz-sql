import { StatusBar } from "expo-status-bar";
import { View, Text, Button } from "react-native";
import { useState, useEffect } from "react";
import { getQuestions, getTopics, submitAnswer } from "./services/api";

import HomeScreen from "./components/HomeScreen";
import QuizScreen from "./components/QuizScreen";
import ManageQuizScreen from "./components/ManageQuizScreen";
import styles from "./styles";

//Choose wich screen to show.

export default function App() {
  //track whether the quiz is open.
  const [started, setStarted] = useState(false);
  const [topics, setTopics] = useState([]);
  const [exercises, setExercises] = useState([]);
  const [managing, setManaging] = useState(false);

  //Store the question received from python and the conection status.

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    async function loadTopics() {
      try {
        const receivedTopics = await getTopics();
        setTopics(receivedTopics);
      } catch (error) {
        setError(`Could not load topics: ${error.message}`);
      }
    }

    loadTopics();
  }, []);

  // Select questions for the chosen topic and open the quiz.
  async function startQuiz(topic) {
    setLoading(true);
    setError("");

    try {
      const receivedQuestions = await getQuestions(topic);

      if (receivedQuestions.length === 0) {
        throw new Error("No questions found for this topic.");
      }

      setExercises(receivedQuestions);
      setStarted(true);
    } catch (error) {
      setError(`Could not load questions: ${error.message}`);
    } finally {
      setLoading(false);
    }
  }
  // Return to the home screen.

  function goHome() {
    setStarted(false);
  }

  return (
    <View style={styles.container}>
      {managing ? (
        <ManageQuizScreen
          topics={topics}
          onTopicsChange={setTopics}
          onClose={() => setManaging(false)}
        />
      ) : started ? (
        <QuizScreen
          goHome={goHome}
          questions={exercises}
          submitAnswer={submitAnswer}
        />
      ) : (
        <>
          <Button
            title="Manage Quiz"
            disabled={loading}
            onPress={() => setManaging(true)}
          />
          <HomeScreen onStart={startQuiz} exercisesTopic={topics} />
          {error !== "" && <Text style={styles.feedback}>{error}</Text>}
        </>
      )}
    </View>
  );
}
