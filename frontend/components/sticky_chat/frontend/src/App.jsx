import React, { useState, useRef, useEffect } from "react";
import {
  Streamlit,
  withStreamlitConnection,
} from "streamlit-component-lib";

function App({ args = {} }) {
  const [text, setText] = useState("");
  const [isVoiceInput, setIsVoiceInput] = useState(false);
  const [isRecording, setIsRecording] = useState(false);
  const mediaRecorderRef = useRef(null);
  const chunksRef = useRef([]);
  const streamRef = useRef(null);
  const recognitionRef = useRef(null);
  const transcriptRef = useRef("");
  const recognitionHadErrorRef = useRef(false);

  useEffect(() => {
    Streamlit.setFrameHeight(82);
  }, []);

  // Display the transcript returned by Python
  useEffect(() => {
    if (typeof args.initial_text === "string" && args.initial_text) {
      setText(args.initial_text);
      setIsVoiceInput(true);
    }
  }, [args.initial_text]);

  const sendText = () => {
    if (!text.trim()) return;

    Streamlit.setComponentValue({
      type: isVoiceInput || transcriptRef.current.trim() ? "voice" : "text",
      data: text.trim(),
    });

    setText("");
    setIsVoiceInput(false);
    transcriptRef.current = "";
  };

  const handleKeyPress = (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      sendText();
    }
  };

  const startRecording = async () => {
    try {
      const SpeechRecognition =
        window.SpeechRecognition || window.webkitSpeechRecognition;

      if (SpeechRecognition) {
        const recognition = new SpeechRecognition();
        recognition.lang = "en-US";
        recognition.continuous = true;
        recognition.interimResults = true;
        transcriptRef.current = "";
        recognitionHadErrorRef.current = false;

        recognition.onresult = (event) => {
          const transcript = Array.from(event.results)
            .map((result) => result[0].transcript)
            .join("")
            .trim();

          if (transcript) {
            transcriptRef.current = transcript;
            setText(transcript);
            setIsVoiceInput(true);
          }
        };

        recognition.onerror = (event) => {
          console.error("Speech recognition error:", event.error);
          recognitionHadErrorRef.current = event.error !== "no-speech";
          if (event.error !== "no-speech") {
            alert("Speech recognition failed. Please try recording again.");
          }
        };

        recognition.onend = () => {
          recognitionRef.current = null;
          setIsRecording(false);
          if (!transcriptRef.current && !recognitionHadErrorRef.current) {
            alert("No speech was recognized. Please try again.");
          }
        };

        recognitionRef.current = recognition;
        recognition.start();
        setIsRecording(true);
        return;
      }

      if (!navigator.mediaDevices?.getUserMedia || !window.MediaRecorder) {
        alert("Audio recording is not supported by this browser.");
        return;
      }

      const stream = await navigator.mediaDevices.getUserMedia({
        audio: true,
      });

      streamRef.current = stream;
      chunksRef.current = [];

      const mimeType = MediaRecorder.isTypeSupported("audio/webm;codecs=opus")
        ? "audio/webm;codecs=opus"
        : "audio/webm";

      const recorder = new MediaRecorder(stream, { mimeType });
      mediaRecorderRef.current = recorder;

      recorder.ondataavailable = (event) => {
        if (event.data && event.data.size > 0) {
          chunksRef.current.push(event.data);
        }
      };

      recorder.onstop = async () => {
        try {
          const blob = new Blob(chunksRef.current, {
            type: recorder.mimeType || "audio/webm",
          });

          if (blob.size === 0) {
            alert("No audio was recorded. Please try again.");
            return;
          }

          const buffer = await blob.arrayBuffer();
          const audioBytes = Array.from(new Uint8Array(buffer));

          Streamlit.setComponentValue({
            type: "audio",
            data: audioBytes,
          });
        } catch (error) {
          console.error("Audio processing error:", error);
          alert("Could not process the recording. Please try again.");
        } finally {
          stream.getTracks().forEach((track) => track.stop());
          streamRef.current = null;
          setIsRecording(false);
        }
      };

      recorder.onerror = (event) => {
        console.error("Recorder error:", event);
        alert("Recording failed. Please try again.");
        stream.getTracks().forEach((track) => track.stop());
        setIsRecording(false);
      };

      recorder.start();
      setIsRecording(true);

    } catch (error) {
      console.error("Microphone error:", error);
      alert("Microphone access failed. Please allow microphone permission.");
      setIsRecording(false);
    }
  };

  const stopRecording = () => {
    if (recognitionRef.current) {
      recognitionRef.current.stop();
      return;
    }

    const recorder = mediaRecorderRef.current;

    if (recorder && recorder.state === "recording") {
      recorder.stop();
    }
  };

  return (
    <div className="sticky-bar">
      <input
        type="text"
        value={text}
        onChange={(e) => setText(e.target.value)}
        onKeyDown={handleKeyPress}
        placeholder="Share what is on your mind..."
        aria-label="Message MindCare AI"
      />

      <button
        className={`mic-btn ${isRecording ? "recording" : ""}`}
        onClick={isRecording ? stopRecording : startRecording}
        title={isRecording ? "Stop Recording" : "Start Recording"}
        type="button"
      >
        {isRecording ? (
          <svg viewBox="0 0 24 24" aria-hidden="true">
            <rect x="8" y="8" width="8" height="8" rx="1.5" />
          </svg>
        ) : (
          <svg viewBox="0 0 24 24" aria-hidden="true">
            <path d="M12 14.5a3.5 3.5 0 0 0 3.5-3.5V7a3.5 3.5 0 0 0-7 0v4a3.5 3.5 0 0 0 3.5 3.5Z" />
            <path d="M5 11a7 7 0 0 0 14 0M12 18v3M9 21h6" />
          </svg>
        )}
      </button>

      <button
        className="send-btn"
        onClick={sendText}
        title="Send Message"
        type="button"
      >
        <svg viewBox="0 0 24 24" aria-hidden="true">
          <path d="m21 3-7.4 18-3.8-7.8L2 9.4 21 3Z" />
          <path d="M10 13 21 3" />
        </svg>
      </button>
    </div>
  );
}

export default withStreamlitConnection(App);
