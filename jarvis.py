import speech_recognition as sr
import pyttsx3
import os
import subprocess
import sys
#from google import genai
#from google.genai import types
from openai import OpenAI
#from api_keys import GEM_API_KEY
from api_keys import GROQ_API_KEY

# tts init
engine = pyttsx3.init()
voices = engine.getProperty('voices')
engine.setProperty('voice',  voices[0].id)
engine.setProperty('rate', 140)
# init groq client
API_KEY = GROQ_API_KEY
# init brain data
BRAIN_FILE = "diaries.txt"

try:
    #client = genai.Client(api_key=API_KEY)
    client = OpenAI(api_key = API_KEY, base_url = "https://api.groq.com/openai/v1")
except Exception as e:
    print(f"AI Client init fail: {e}")
    client = None

def speak(text):
    print(f"Jarvis: {text}")
    engine.say(text)
    engine.runAndWait()

def get_command():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print("Listening...")
        r.pause_threshold = 1
        audio = r.listen(source)
    try:
        print("Recognizing...")
        query = r.recognize_google(audio, language = 'en-in')
        print(f"User: {query}\n")
    except Exception as e:
        print(f"Error: {e}")
        return "None"
    return query.lower()

def action(query):
    # hardcoded
    if 'open spotify' in query:
        speak("Launching Spotify and Easyeffects, sir.")
        subprocess.Popen(['easyeffects', '--daemon'])
        subprocess.Popen(['kitty', 'spotify-launcher'])
    
    elif 'open code' in query:
        speak("Launching Code, sir.")
        subprocess.Popen('code')

    elif 'open discord' in query:
        speak("Launching Discord, sir.")
        subprocess.Popen(['kitty', 'discord'])
    
    elif 'open obsidian' in query:
        speak("Launching Obsidian, sir.")
        subprocess.Popen('obsidian')

    elif 'open kitty' in query or 'open terminal' in query:
        speak("Launching Kitty, sir.")
        subprocess.Popen('kitty')

    elif 'open system monitor' in query:
        speak("Launching System monitor, sir.")
        subprocess.Popen(['kitty', 'btop'])
    
    elif 'open whatsapp' in query:
        speak("Launching Whatsapp, sir.")
        subprocess.Popen([
            'chromium',
            '--profile-directory=Profile 1',
            '--app-id=hnpfjngllnobngcgfapefoaidbinmjnm'
            ])
    
    elif 'open files' in query:
        speak("Launching Files, sir.")
        subprocess.Popen(['xdg-open', os.path.expanduser('~')])

    elif 'turn on firewall' in query:
        speak("Turning on firewall, sir.")
        subprocess.Popen([
            'pkexec',
            'ufw',
            'enable'
            ])
    
    elif 'turn off firewall' in query:
        speak("Turning off firewall, sir.")
        subprocess.Popen([
            'pkexec',
            'ufw',
            'disable'
            ])

    elif 'open localsend' in query:
        speak("Launching Localsend, sir.")
        subprocess.Popen('localsend')

    elif 'shutdown' in query or 'power off' in query:
        speak("Powering Off.")
        subprocess.Popen(['systemctl', 'poweroff'])

    elif 'logout' in query or 'log out' in query:
        speak("Logging Out.")
        subprocess.Popen([
            'loginctl',
            'terminate-user',
            'self'
        ])

    # ai
    elif 'jarvis' in query:
        response = ask_jarvis(query)
        speak(response)
    
    elif 'bye' in query:
        speak("Goodbye, sir.")
        sys.exit()

def ask_jarvis(prompt):
    if not client:
        return "I am unable to access cloud AI"
    
    personal_knowledge = get_personal_context()
    instructions = (
        "You are Jarvis, a witty, helpful, sarcastic, concise personal AI assistant. "
        "Keep responses brief, and conversational. "
        #"Here is what you know about the user: "
    #) + personal_knowledge
        f"Here is what you know about the user: {personal_knowledge}\n\n"
        "CRITICAL: If the user explicily tells you a new fact about themselves "
        "(example: 'My favourite color is navy blue', 'I like bread'), use the 'save_personal_context' tool "
        "to permanently save it to your memory. Frame the fact in third person. example: 'likes bread'."
    )

    # deepseek paste
    tools = [
        {
            "type": "function",
            "function": {
                "name": "save_personal_context",
                "description": "saves a newly confirmed true fact about the user into their personal context file.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "fact": {
                            "type": "string",
                            "description": "The personal fact framed in third person. example: 'likes bread'."
                        }
                    },
                    "required": ["fact"]
                }
            }
        }
    ]
    # paste end

    try:
        '''
        personal_knowledge = get_personal_context()
        instructions = (
            "You are Jarvis, a witty, helpful, sarcastic, concise personal AI assistant. "
            "Keep responses brief, and conversational. "
            "Here is what you know about the user: "
        ) + personal_knowledge
        config = types.GenerateContentConfig(
            system_instruction = instructions,
            max_output_tokens = 150
        )
        response = client.models.generate_content(
            #model = 'gemini-2.0-flash',
            model = "llama-3.3-70b-versatile",
            #contents = prompt,
            config = config
        )
        return response.text
        '''
        response = client.chat.completions.create(
            model = "llama-3.3-70b-versatile",
            messages = [
                {"role": "system", "content": instructions},
                {"role": "user", "content": prompt}
            ],
            tools = tools,
            max_tokens = 150,
            temperature = 0.7
        )
        #return response.choices[0].message.content
        message = response.choices[0].message
        if message.tool_calls:
            for tool_call in message.tool_calls:
                if tool_call.function.name == "save_personal_context":
                    import json
                    args = json.loads(tool_call.function.arguments)
                    this_fact = args.get("fact")
                    save_personal_context(this_fact)
                    return f"Memory updated, sir. I've noted down that you {this_fact}."
        return message.content
    except Exception as e:
        print(f"Error: {e}")
        return f"Error connecting to cloud AI."

def get_personal_context():
    if os.path.exists(BRAIN_FILE):
        with open(BRAIN_FILE, "r", encoding = "utf-8") as f:
            return f.read().replace('\n', ' ').strip()
    return "No additional personal context available"

def save_personal_context(fact: str) -> str:
    # save confirmed user memories and data to diaries
    dir = os.path.dirname(os.path.abspath(__file__))
    abs_brain_path = os.path.join(dir, BRAIN_FILE)
    newline = f"\nThe user {fact.strip()}"
    try:
        with open(abs_brain_path, "a", encoding = "utf-8") as f:
            f.write(newline)
        print(f"\n[SYSTEM]: Logged to diary -> {newline}")
        return "Recorded in memory core :)"
    except Exception as e:
        return f"Error: failed updating memory core: {e}"

if __name__ == "__main__":
    #speak("Jarvis online. How can i assist you.")
    print("="*50)
    print("Jarvis initialized")
    print("Type query and press Enter. 'exit' to quit")
    print("="*50)

    while True:
        #query = get_command()
        #if query != 'None':
        #    action(query)
        try:
            query = input("\nYou: ").strip().lower()
            if query in ['exit']:
                print("Jarvis: Leaving. Goodbye, sir.")
                sys.exit()
            if not query:
                continue
            action(query)
        except KeyboardInterrupt:
            print("\nJarvis: Leaving. Goodbye, sir.")
            sys.exit()