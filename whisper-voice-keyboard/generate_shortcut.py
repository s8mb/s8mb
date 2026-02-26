#!/usr/bin/env python3
"""
Generate an iOS Shortcut (.shortcut file) for Whisper voice-to-text keyboard.

Usage:
    python generate_shortcut.py YOUR_OPENAI_API_KEY

This generates a "Whisper Voice Keyboard.shortcut" file you can transfer
to your iPhone via AirDrop, iCloud Drive, or email.

Requirements:
    - Python 3.6+
    - No external dependencies (uses only stdlib)

Get an OpenAI API key at: https://platform.openai.com/api-keys
"""

import argparse
import plistlib
import uuid


def make_uuid():
    """Generate an uppercase UUID string for shortcut action references."""
    return str(uuid.uuid4()).upper()


def text_token(text):
    """Create a plain text token (no variable references)."""
    return {
        "WFSerializationType": "WFTextTokenString",
        "Value": {
            "string": text,
            "attachmentsByRange": {},
        },
    }


def variable_token(output_uuid, output_name):
    """Create a token referencing the output of another action."""
    return {
        "WFSerializationType": "WFTextTokenString",
        "Value": {
            "string": "\uFFFC",
            "attachmentsByRange": {
                "{0, 1}": {
                    "Type": "ActionOutput",
                    "OutputName": output_name,
                    "OutputUUID": output_uuid,
                }
            },
        },
    }


def prefixed_variable_token(prefix, output_uuid, output_name):
    """Create a token like 'Bearer <variable>' with literal prefix + variable."""
    pos = len(prefix)
    return {
        "WFSerializationType": "WFTextTokenString",
        "Value": {
            "string": f"{prefix}\uFFFC",
            "attachmentsByRange": {
                f"{{{pos}, 1}}": {
                    "Type": "ActionOutput",
                    "OutputName": output_name,
                    "OutputUUID": output_uuid,
                }
            },
        },
    }


def build_shortcut(api_key, model="whisper-1", language=None):
    """
    Build the shortcut plist structure.

    Args:
        api_key: OpenAI API key
        model: Whisper model name (default: whisper-1)
        language: Optional ISO-639-1 language code (e.g. "en", "es", "ja")
                  None means auto-detect.
    """
    # UUIDs for actions whose outputs we reference
    uuid_api_key = make_uuid()
    uuid_record = make_uuid()
    uuid_api_call = make_uuid()
    uuid_get_text = make_uuid()

    actions = []

    # --- Action 1: Comment with instructions ---
    actions.append(
        {
            "WFWorkflowActionIdentifier": "is.workflow.actions.comment",
            "WFWorkflowActionParameters": {
                "WFCommentActionText": (
                    "Whisper Voice Keyboard\n"
                    "─────────────────────\n"
                    "Tap record, speak, and the transcribed text\n"
                    "is copied to your clipboard.\n\n"
                    "To change your API key, edit the Text block below.\n"
                    "Get a key at: https://platform.openai.com/api-keys"
                ),
            },
        }
    )

    # --- Action 2: API key text block ---
    actions.append(
        {
            "WFWorkflowActionIdentifier": "is.workflow.actions.gettext",
            "WFWorkflowActionParameters": {
                "WFTextActionText": text_token(api_key),
                "UUID": uuid_api_key,
            },
        }
    )

    # --- Action 3: Record audio from microphone ---
    actions.append(
        {
            "WFWorkflowActionIdentifier": "is.workflow.actions.recordaudio",
            "WFWorkflowActionParameters": {
                "WFAudioQuality": "Normal",
                "WFRecordingStart": "On Tap",
                "UUID": uuid_record,
            },
        }
    )

    # --- Action 4: POST audio to OpenAI Whisper API ---
    form_fields = [
        {
            "WFItemType": 4,  # File
            "WFKey": text_token("file"),
            "WFValue": variable_token(uuid_record, "Recorded Audio"),
        },
        {
            "WFItemType": 0,  # Text
            "WFKey": text_token("model"),
            "WFValue": text_token(model),
        },
    ]

    # Optional language hint for better accuracy
    if language:
        form_fields.append(
            {
                "WFItemType": 0,
                "WFKey": text_token("language"),
                "WFValue": text_token(language),
            }
        )

    actions.append(
        {
            "WFWorkflowActionIdentifier": "is.workflow.actions.downloadurl",
            "WFWorkflowActionParameters": {
                "WFURL": text_token(
                    "https://api.openai.com/v1/audio/transcriptions"
                ),
                "WFHTTPMethod": "POST",
                "WFHTTPHeaders": {
                    "Value": {
                        "WFDictionaryFieldValueItems": [
                            {
                                "WFItemType": 0,
                                "WFKey": text_token("Authorization"),
                                "WFValue": prefixed_variable_token(
                                    "Bearer ", uuid_api_key, "Text"
                                ),
                            },
                        ]
                    },
                    "WFSerializationType": "WFDictionaryFieldValue",
                },
                "WFHTTPBodyType": "Form",
                "WFHTTPBody": {
                    "Value": {"WFDictionaryFieldValueItems": form_fields},
                    "WFSerializationType": "WFDictionaryFieldValue",
                },
                "UUID": uuid_api_call,
            },
        }
    )

    # --- Action 5: Extract "text" field from JSON response ---
    actions.append(
        {
            "WFWorkflowActionIdentifier": "is.workflow.actions.getvalueforkey",
            "WFWorkflowActionParameters": {
                "WFInput": variable_token(uuid_api_call, "Contents of URL"),
                "WFDictionaryKey": "text",
                "UUID": uuid_get_text,
            },
        }
    )

    # --- Action 6: Copy transcription to clipboard ---
    actions.append(
        {
            "WFWorkflowActionIdentifier": "is.workflow.actions.setclipboard",
            "WFWorkflowActionParameters": {
                "WFInput": variable_token(uuid_get_text, "Dictionary Value"),
            },
        }
    )

    # --- Action 7: Show the result so user can verify ---
    actions.append(
        {
            "WFWorkflowActionIdentifier": "is.workflow.actions.showresult",
            "WFWorkflowActionParameters": {
                "Text": prefixed_variable_token(
                    "Copied to clipboard:\n\n",
                    uuid_get_text,
                    "Dictionary Value",
                ),
            },
        }
    )

    # Assemble full shortcut
    return {
        "WFWorkflowMinimumClientVersionString": "900",
        "WFWorkflowMinimumClientVersion": 900,
        "WFWorkflowIcon": {
            "WFWorkflowIconStartColor": 463140863,  # Purple
            "WFWorkflowIconGlyphNumber": 59746,  # Microphone glyph
        },
        "WFWorkflowActions": actions,
        "WFWorkflowInputContentItemClasses": [],
        "WFWorkflowImportQuestions": [],
        "WFWorkflowTypes": ["NCWidget", "WatchKit"],
        "WFWorkflowHasShortcutInputVariables": False,
    }


def main():
    parser = argparse.ArgumentParser(
        description="Generate an iOS Shortcut for Whisper voice-to-text keyboard.",
        epilog="Get an OpenAI API key at: https://platform.openai.com/api-keys",
    )
    parser.add_argument(
        "api_key",
        help="Your OpenAI API key (starts with sk-)",
    )
    parser.add_argument(
        "-m",
        "--model",
        default="whisper-1",
        help="Whisper model to use (default: whisper-1)",
    )
    parser.add_argument(
        "-l",
        "--language",
        default=None,
        help="ISO-639-1 language code for better accuracy (e.g. en, es, ja). "
        "Omit to auto-detect.",
    )
    parser.add_argument(
        "-o",
        "--output",
        default="Whisper Voice Keyboard.shortcut",
        help="Output filename (default: 'Whisper Voice Keyboard.shortcut')",
    )

    args = parser.parse_args()

    shortcut = build_shortcut(
        api_key=args.api_key,
        model=args.model,
        language=args.language,
    )

    with open(args.output, "wb") as f:
        plistlib.dump(shortcut, f, fmt=plistlib.FMT_BINARY)

    print(f"Created: {args.output}")
    print()
    print("Transfer to your iPhone via:")
    print("  - AirDrop")
    print("  - iCloud Drive (open from Files app)")
    print("  - Email attachment")
    print()
    print("For instant access, assign the shortcut to:")
    print("  - Back Tap:      Settings > Accessibility > Touch > Back Tap")
    print("  - Action Button: Settings > Action Button (iPhone 15 Pro+)")
    print("  - Lock Screen:   Add a Shortcuts widget")
    print("  - Control Center: Settings > Control Center > Shortcuts")


if __name__ == "__main__":
    main()
