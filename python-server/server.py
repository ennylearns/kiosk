import asyncio
import websockets
import json
import vosk
import sys
import os

# Initialize Vosk Model
if not os.path.exists("model"):
    print("Please download the model from https://alphacephei.com/vosk/models and unpack as 'model' in the current folder.")
    sys.exit(1)

vosk.SetLogLevel(-1) # Hide verbose Vosk logs
model = vosk.Model("model")

# Build Vocabulary from locations.json
vocab = set(["[unk]", "navigate", "to", "take", "me", "where", "is", "please", "find", "show", "go"])
try:
    with open(os.path.join(os.path.dirname(__file__), "../src/data/locations.json"), "r", encoding="utf-8") as f:
        locations = json.load(f)
        for loc in locations:
            # Extract words from name, remove non-alphanumeric chars if needed but split is usually enough
            import re
            for word in re.findall(r"[\w']+", loc.get("name", "").lower()):
                vocab.add(word)
            for kw in loc.get("keywords", []):
                for word in re.findall(r"[\w']+", kw.lower()):
                    vocab.add(word)
except Exception as e:
    print(f"Warning: Could not load locations.json for vocabulary building: {e}")

vocab_json = json.dumps(list(vocab))

async def handle_audio(websocket):
    print("Client connected")
    recognizer = vosk.KaldiRecognizer(model, 16000, vocab_json)
    
    try:
        async for message in websocket:
            if isinstance(message, bytes):
                if recognizer.AcceptWaveform(message):
                    result = recognizer.Result()
                    result_json = json.loads(result)
                    text = result_json.get("text", "")
                    if text:
                        print(f"Final transcription: {text}")
                        response = {
                            "type": "transcript",
                            "text": text
                        }
                        await websocket.send(json.dumps(response))
                else:
                    # Optional: send partial results if desired
                    # partial_result = recognizer.PartialResult()
                    pass
            else:
                print(f"Received text message: {message}")
    except websockets.exceptions.ConnectionClosed:
        print("Client disconnected")
    except Exception as e:
        print(f"Error: {e}")

async def main():
    print("Starting WebSocket server on ws://localhost:8080")
    try:
        async with websockets.serve(handle_audio, "0.0.0.0", 8080):
            await asyncio.Future()  # run forever
    except OSError as e:
        print(f"Failed to start server: {e}")
        print("Is port 8080 already in use by the Node.js server?")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nServer stopped.")
    except RuntimeError as e:
        # Ignore Windows Proactor event loop closed error on exit
        if str(e) == "Event loop is closed":
            pass
        else:
            raise
