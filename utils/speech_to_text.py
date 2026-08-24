from streamlit_mic_recorder import speech_to_text


def get_voice_input():
    text = speech_to_text(
        language="en",
        start_prompt="🎤 Start Speaking",
        stop_prompt="⏹️ Stop",
        just_once=True,
        use_container_width=True
    )

    return text