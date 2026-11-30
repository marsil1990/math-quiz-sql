const BASE_URL = "http://192.168.1.7:8000";

async function request(path, options = {}) {
  //Allow us to cancel a request that takes too long.
  const controller = new AbortController();

  const timer = setTimeout(() => {
    controller.abort();
  }, 10000);

  try {
    const response = await fetch(`${BASE_URL}${path}`, {
      ...options,
      signal: controller.signal,
    });

    //Convert the server's JSON response into a JavaScript object.
    const data = await response.json();

    //A request can reach the serer but return an HTTP error.
    if (!response.ok) {
      throw new Error(data.error || "Server request failed.");
    }

    return data;
  } catch (error) {
    if (error.name === "AbortError") {
      throw new Error("The server took too long. Please retry.");
    }

    // Let the calling component handle other errors.
    throw error;
  } finally {
    // Remove the timer after success or failure.
    clearTimeout(timer);
  }
}

// Request all topic names.
export async function getTopics() {
  const data = await request("/topics");
  return data.topics;
}

// Request all questions for the selected topic.
//ecodeURLComponent makes the topic safe include in a URL
export async function getQuestions(topic) {
  const data = await request(`/questions?topic=${encodeURIComponent(topic)}`);
  console.log(data);
  return data.questions;
}

// Send an answer to python for checking.
export function submitAnswer(questionId, answer) {
  return request("/answer", {
    method: "POST",

    headers: {
      "Content-Type": "application/json",
    },

    body: JSON.stringify({
      question_id: questionId,
      answer: answer,
    }),
  });
}

// Only the requests that add content include the key.
function adminPost(path, key, body) {
  return request(path, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${key}`,
    },
    body: JSON.stringify(body),
  });
}

export function verifyKey(key) {
  return adminPost("/admin/verify", key, { key });
}

export function addTopic(key, name) {
  return adminPost("/topics", key, { name });
}

export function addQuestion(key, topic, question, answer) {
  return adminPost("/questions", key, { topic, question, answer });
}

export function deleteQuestionById(key, questionId) {
  return request("/delete", {
    method: "DELETE",
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${key}`,
    },
    body: JSON.stringify({ questionId }),
  });
}

export function editQuestionById(key, questionid, question, topic, answer) {
  console.log(questionid, question, answer, topic);
  return request(`/edit/question?id=${encodeURIComponent(questionid)}`, {
    method: "PUT",
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${key}`,
    },
    body: JSON.stringify({ questionid, question, topic, answer }),
  });
}
