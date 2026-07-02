# Jarvis
Jarvis is a personal AI assistant that combines voice interaction as well as text input, while maintaining a personal knowledge base of the user.

## Why Jarvis?
- Voice and Text interface
- System controls
- Low CPU load due to API integration
- Persistent memory
- Capable offline, as app opening is hardcoded
- Text to Speech responses

## Commands
- open <app> : 'open spotify', 'open code', 'open terminal'
- turnon <pkg> | turnoff <pkg> : 'turnon firewall', 'turnoff firewall'
- jarvis <text> : 'Hello jarvis'
- For memory : 'my favourite color is blue'(saves user details and explicitly told details)

## Installation
Clone repo
```bash
git clone https://github.com/imramen07/jarvis-bot.git
cd jarvis-bot
```
Setup python environment
```bash
python -m venv jarvis_env
source jarvis_env/bin/activate
```
Init api_key.py and diaries.txt
```bash
mv -i your_api_keys.py api_keys.py
mv -i your_diaries.py diaries.py
```
Paste your *GROQ api key* in *api_keys.py*
Install required dependencies
```bash
pip install -r requirements.txt
```

## Run jarvis-bot
```bash
python jarvis.py
```

## List of commands (These work offline)
open spotify
open code
open discord
open obsidian
open kitty
open terminal
open system monitor
open whatsapp
open files
open localsend
turnon firewall
turnoff firewall
shutdown
poweroff
logout

## AI commands
- any sentence with 'jarvis' in it is recognized by AI
- any user preference or explicitly stated task is saved in diaries.txt

## Architecture
- Speech Recognition: Google Speech Recognition API
- Text to Speech: pyttsx3
- LLM API: Groq Cloud(LLaMa 3.3-70B)
- App launch: subprocess with Popen

### Author
    ~Ramen