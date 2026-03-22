# voice/beep.py
import os
import platform


def beep():
    """Издаёт звуковой сигнал"""
    system = platform.system()
    
    if system == "Windows":
        import winsound
        winsound.Beep(1000, 200)
    elif system == "Darwin":  # macOS
        os.system("afplay /System/Library/Sounds/Pop.aiff")
    else:  # Linux
        os.system("beep -f 1000 -l 200 2>/dev/null || echo '\a'")