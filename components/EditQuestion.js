import { use, useState, Fragment } from "react";
import { Text, TextInput, StyleSheet, Button } from "react-native";

//Display the welcome message and let the user start the quiz.

export default function EditQuestion({
  questionid,
  question,
  topic,
  editQuestion,
  answer,
}) {
  const [updateQuestion, setUpdateQuestion] = useState(question ?? "");
  const [editTopic, setEditTopic] = useState(topic ?? "");
  const [editAnswer, setEditAnswer] = useState(
    answer == null ? "" : String(answer),
  );

  return (
    <>
      <Text style={styles.heading}>Edit the Topic</Text>
      <TextInput
        accessibilityLabel="Edit"
        style={styles.input}
        value={editTopic}
        onChangeText={setEditTopic}
      />
      <Text style={styles.heading}>Edit the question</Text>
      <TextInput
        accessibilityLabel="Edit"
        style={styles.input}
        value={updateQuestion}
        onChangeText={setUpdateQuestion}
      />
      <Text style={styles.heading}>Edit the answer</Text>
      <TextInput
        accessibilityLabel="Edit"
        style={styles.input}
        value={editAnswer}
        onChangeText={setEditAnswer}
      />
      <Button
        title="Edit"
        onPress={() => editQuestion(updateQuestion, editTopic, editAnswer)}
      />
    </>
  );
}

const styles = StyleSheet.create({
  screen: { alignSelf: "stretch" },
  content: { padding: 16, gap: 10 },
  heading: { fontSize: 20, fontWeight: "600" },
  input: { borderWidth: 1, borderColor: "#777", borderRadius: 6, padding: 10 },
});
