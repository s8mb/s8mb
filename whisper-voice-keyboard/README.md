# Whisper Voice Keyboard for iOS

An iOS Shortcut that turns your phone into a Whisper-powered voice-to-text keyboard. Tap to record, speak, and get accurate transcriptions copied straight to your clipboard — ready to paste anywhere.

Uses [OpenAI's Whisper API](https://platform.openai.com/docs/guides/speech-to-text) for transcription, which supports 50+ languages with significantly better accuracy than the built-in iOS dictation for many languages and accents.

## Prerequisites

- iPhone running iOS 16 or later
- An [OpenAI API key](https://platform.openai.com/api-keys) with access to the Whisper API
- ~$0.006/minute of audio (extremely cheap — a typical voice note costs a fraction of a cent)

## Quick Start (Python Script)

The fastest way to generate the shortcut with your API key baked in:

```bash
python3 generate_shortcut.py sk-proj-YOUR_KEY_HERE
```

This creates `Whisper Voice Keyboard.shortcut`. Transfer it to your iPhone:

1. **AirDrop** the file to your phone, or
2. Save to **iCloud Drive** and open from the Files app, or
3. **Email** it to yourself and tap the attachment

The shortcut will open in the Shortcuts app and prompt you to add it.

### Script options

```bash
# Specify a language for better accuracy (ISO-639-1 code)
python3 generate_shortcut.py sk-proj-YOUR_KEY -l en

# Use a different output filename
python3 generate_shortcut.py sk-proj-YOUR_KEY -o "My Whisper.shortcut"

# See all options
python3 generate_shortcut.py --help
```

## Manual Setup (No Computer Needed)

If you prefer to create the shortcut directly on your iPhone:

### Step 1: Open the Shortcuts App

Open **Shortcuts** and tap **+** in the top right to create a new shortcut.

### Step 2: Add a Text Action (API Key)

1. Tap **Add Action**
2. Search for **Text** and add it
3. Tap the text field and paste your OpenAI API key (e.g., `sk-proj-abc123...`)

### Step 3: Add Record Audio

1. Tap **+** (or the search bar at the bottom) to add another action
2. Search for **Record Audio** and add it

### Step 4: Add Get Contents of URL (API Call)

1. Add a **Get Contents of URL** action
2. Tap the URL field and enter:
   ```
   https://api.openai.com/v1/audio/transcriptions
   ```
3. Tap **Show More** to expand options
4. Set **Method** to **POST**
5. Add a **Header**:
   - Key: `Authorization`
   - Value: `Bearer ` followed by the Text variable from Step 2
     (tap the variable button and select the **Text** output, then type `Bearer ` before it)
6. Set **Request Body** to **Form**
7. Add form fields:
   - Field 1: Key = `file`, Value = **Recorded Audio** variable (tap variable button and select it), Type = **File**
   - Field 2: Key = `model`, Value = `whisper-1`

### Step 5: Extract the Transcription

1. Add a **Get Dictionary Value** action
2. Set it to get the value for key `text`

### Step 6: Copy to Clipboard

1. Add a **Copy to Clipboard** action
2. It should automatically use the Dictionary Value from the previous step

### Step 7: Show Result

1. Add a **Show Result** action so you can see what was transcribed
2. The input should be the Dictionary Value

### Step 8: Name and Save

1. Tap the dropdown at the top and name it **Whisper Voice Keyboard**
2. Optionally tap the icon to change it to a microphone
3. Tap **Done**

## Setting Up Quick Access

The shortcut is most useful when you can trigger it instantly. Here are your options:

### Back Tap (recommended for most iPhones)

1. Go to **Settings > Accessibility > Touch > Back Tap**
2. Choose **Double Tap** or **Triple Tap**
3. Scroll down to **Shortcuts** and select **Whisper Voice Keyboard**

Now double/triple-tap the back of your phone to start recording.

### Action Button (iPhone 15 Pro and later)

1. Go to **Settings > Action Button**
2. Swipe to **Shortcut**
3. Select **Whisper Voice Keyboard**

### Lock Screen Widget

1. Long-press your Lock Screen and tap **Customize**
2. Add a **Shortcuts** widget
3. Tap it and select **Whisper Voice Keyboard**

### Home Screen Icon

1. Open the **Shortcuts** app
2. Long-press the **Whisper Voice Keyboard** shortcut
3. Tap **Share > Add to Home Screen**

### Control Center

1. Go to **Settings > Control Center**
2. Add a **Shortcuts** control
3. Configure it to run **Whisper Voice Keyboard**

## How It Works

```
┌─────────────────────────────────────────┐
│  1. Trigger shortcut (back tap, etc.)   │
│                  ↓                      │
│  2. iOS opens the audio recorder        │
│                  ↓                      │
│  3. You speak, then tap Stop            │
│                  ↓                      │
│  4. Audio is sent to OpenAI Whisper API │
│                  ↓                      │
│  5. Transcribed text is returned        │
│                  ↓                      │
│  6. Text is copied to your clipboard    │
│                  ↓                      │
│  7. You see the result and paste it     │
│     anywhere (Cmd+V / long-press paste) │
└─────────────────────────────────────────┘
```

## Tips

- **Keep recordings short** — Whisper works best with clips under 2 minutes. For longer dictation, record in chunks.
- **Specify a language** — If you always dictate in one language, specifying it with the `-l` flag (script) or adding a `language` form field (manual) improves accuracy and speed.
- **Quiet environment** — Whisper handles noise well, but a quieter environment still yields better results.
- **Punctuation** — Whisper automatically adds punctuation and capitalization. No need to say "period" or "comma."
- **Cost** — At $0.006/minute, even heavy daily use costs pennies. A 30-second clip costs $0.003.

## Troubleshooting

| Problem | Solution |
|---------|----------|
| "Couldn't communicate with a helper application" | Go to **Settings > Shortcuts** and enable **Allow Sharing Large Shortcuts** |
| Shortcut fails silently | Double-check your API key is correct and has Whisper access |
| "The file couldn't be opened" when importing | Ensure you're running iOS 16+. Try transferring via iCloud Drive instead of AirDrop |
| Poor transcription accuracy | Try specifying a language code. Ensure recording quality is set to Normal or better |
| Shortcut runs but clipboard is empty | The API call may have failed. Add a **Show Result** action after "Get Contents of URL" to see the raw API response |

## Privacy

- Audio is sent to OpenAI's Whisper API for processing. Review [OpenAI's privacy policy](https://openai.com/policies/privacy-policy).
- Your API key is stored locally within the shortcut on your device.
- No audio or text is stored by this shortcut — it's processed and discarded.
