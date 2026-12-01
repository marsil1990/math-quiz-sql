import { use, useState, Fragment } from "react";
import { Button, ScrollView, StyleSheet, Text, TextInput } from "react-native";
import EditQuestion from "./EditQuestion";
import {
  addQuestion,
  addTopic,
  verifyKey,
  getQuestions,
  deleteQuestionById,
  editQuestionById,
} from "../services/api";

export default function ManageQuizScreen({ topics, onTopicsChange, onClose }) {
  // The key stays in memory while this screen is open
  const [key, setKey] = useState("");
  const [verify, setVerify] = useState(false);
  const [topicName, setTopicName] = useState("");
  const [selectedTopic, setSelectedTopic] = useState("");
  const [selectedTopicDeleteOrEdit, setselectedTopicDeleteOrEdit] =
    useState("");
  const [selectedQuestionEdit, setselectedQuestionEdit] = useState({});
  const [selectedQuestions, setSelectedQuestions] = useState([]);
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");
  const [status, setStatus] = useState("");
  const [saving, setSaving] = useState(false);
  async function save(action) {
    if (!key.trim()) {
      setStatus("Enter your admin key.");
      return;
    }
    setStatus("");
    setSaving(true);

    try {
      await action(key.trim());
    } catch (error) {
      setStatus(error.message);
    } finally {
      setSaving(false);
    }
  }

  function saveTopic() {
    save(async (adminKey) => {
      const topic = await addTopic(adminKey, topicName.trim());

      //Update the list so the new topic also appears on the home screen.
      onTopicsChange([...new Set([...topics, topic.name])].sort());
      setSelectedTopic(topic.name);
      setTopicName("");
      setStatus("Topic added");
    });
  }

  function saveQuestion() {
    const number = Number(answer);
    if (
      !selectedTopic ||
      !question.trim() ||
      !answer.trim() ||
      !Number.isFinite(number)
    ) {
      setStatus("Select a topic and center a question a numeric answer.");
      return;
    }
    save(async (adminKey) => {
      await addQuestion(adminKey, selectedTopic, question.trim(), number);
      setQuestion("");
      setAnswer("");
      setStatus("Question added");
    });
  }
  async function login() {
    await save(async (adminKey) => {
      const result = await verifyKey(adminKey);
      setVerify(result.verify === true);
    });
  }

  async function getQuestionsBytopic(topic) {
    setselectedQuestionEdit({});
    setselectedTopicDeleteOrEdit(topic);
    setSelectedQuestions([]);

    await save(async () => {
      const questions = await getQuestions(topic);
      setSelectedQuestions(questions);
    });
  }

  async function deleteQuestion(questionId) {
    save(async (adminKey) => {
      const result = await deleteQuestionById(adminKey, questionId);

      // Remove the question from the displayed list after success.
      setSelectedQuestions((currentQuestions) =>
        currentQuestions.filter((question) => question.id !== questionId),
      );

      setStatus(result.message);
    });
  }

  async function chosetheQuestion(questionid, question, answer) {
    setSelectedQuestions([]);
    const updatedQuestion = {
      question: question,
      questionid: questionid,
      answer: answer,
    };

    setselectedQuestionEdit(updatedQuestion);
  }

  async function editQuestion(question, topic, answer) {
    const number = Number(answer);

    if (
      !question.trim() ||
      !topic.trim() ||
      !answer.trim() ||
      !Number.isFinite(number)
    ) {
      setStatus("Enter a topic, a question, and a numeric answer.");
      return;
    }
    save(async (adminKey) => {
      const result = await editQuestionById(
        adminKey,
        selectedQuestionEdit.questionid,
        question.trim(),
        topic.trim(),
        number,
      );
      setStatus(result.message);
    });
  }

  return (
    <ScrollView
      style={styles.screen}
      contentContainerStyle={styles.content}
      keyboardShouldPersistTaps="handled"
    >
      <Button title="Back to quiz" onPress={onClose} disabled={saving} />
      <Text style={styles.heading}>Manage Quiz</Text>

      <TextInput
        accessibilityLabel="Admin key"
        placeholder="Admin key"
        secureTextEntry
        autoCapitalize="none"
        autoCorrect={false}
        style={styles.input}
        value={key}
        onChangeText={setKey}
      />

      {verify ? (
        <>
          <Text style={styles.heading}>Add a topic</Text>

          <TextInput
            accessibilityLabel="Topic name"
            placeholder="Topic name"
            style={styles.input}
            value={topicName}
            onChangeText={setTopicName}
          />

          <Button title="Add topic" onPress={saveTopic} disabled={saving} />
          <Text style={styles.heading}>Add a question</Text>
          <Text>
            {selectedTopic
              ? `Selected topic: ${selectedTopic}`
              : "Select a topic"}
          </Text>

          {topics.map((topic) => (
            <Button
              key={topic}
              title={topic}
              onPress={() => setSelectedTopic(topic)}
              disabled={saving}
            />
          ))}
          <TextInput
            accessibilityLabel="Question"
            placeholder="Question"
            style={styles.input}
            value={question}
            onChangeText={setQuestion}
          />

          <TextInput
            accessibilityLabel="Numeric answer"
            placeholder="Numeric answer"
            style={styles.input}
            value={answer}
            onChangeText={setAnswer}
          />

          <Button
            title="Add question"
            onPress={saveQuestion}
            disabled={saving}
          />

          <Text style={styles.heading}>Edit o delete a question</Text>
          <Text>
            {selectedTopicDeleteOrEdit
              ? `Selected topic: ${selectedTopicDeleteOrEdit}`
              : "Select a topic"}
          </Text>

          {topics.map((topic) => (
            <Button
              key={topic}
              title={topic}
              onPress={() => getQuestionsBytopic(topic)}
              disabled={saving}
            />
          ))}
          {selectedTopicDeleteOrEdit &&
            selectedQuestions.map((question) => (
              <Fragment key={question.id}>
                <Text>{question.question}</Text>
                <Button
                  title="Edit"
                  value={question.id}
                  onPress={() =>
                    chosetheQuestion(
                      question.id,
                      question.question,
                      question.answer,
                    )
                  }
                  disabled={saving}
                />
                <Button
                  title="Delete"
                  onPress={() => deleteQuestion(question.id)}
                  disabled={saving}
                />
              </Fragment>
            ))}
          {selectedQuestionEdit.question && (
            <EditQuestion
              key={selectedQuestionEdit.questionid}
              questionid={selectedQuestionEdit.questionid}
              question={selectedQuestionEdit.question}
              topic={selectedTopicDeleteOrEdit}
              answer={selectedQuestionEdit.answer}
              editQuestion={editQuestion}
            />
          )}
        </>
      ) : (
        <Button title="verify key" onPress={login} disabled={saving} />
      )}
      <Text accessibilityLiveRegion="polite">{status}</Text>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  screen: { alignSelf: "stretch" },
  content: { padding: 16, gap: 10 },
  heading: { fontSize: 20, fontWeight: "600" },
  input: { borderWidth: 1, borderColor: "#777", borderRadius: 6, padding: 10 },
});
